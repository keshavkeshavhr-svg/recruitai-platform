"""
SQLite database models using SQLAlchemy.
Stores screenings, candidates, scores, and evidence for persistence.
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, Text, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import enum

Base = declarative_base()


class ScreeningStatusDB(str, enum.Enum):
    """Screening status enum"""
    CREATED = "CREATED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class RecommendationTypeDB(str, enum.Enum):
    """Recommendation type enum"""
    STRONG_SHORTLIST = "STRONG_SHORTLIST"
    SHORTLIST = "SHORTLIST"
    MAYBE = "MAYBE"
    REJECT = "REJECT"


class UserRole(str, enum.Enum):
    """User role enum"""
    RECRUITER = "RECRUITER"
    SUPER_ADMIN = "SUPER_ADMIN"


class UserStatus(str, enum.Enum):
    """User account status enum"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"


class User(Base):
    """User account for authentication and authorization"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    company = Column(String, nullable=True)
    designation = Column(String, nullable=True)
    experience_years = Column(Float, nullable=True)
    
    role = Column(SQLEnum(UserRole), default=UserRole.RECRUITER, nullable=False, index=True)
    status = Column(SQLEnum(UserStatus), default=UserStatus.PENDING, nullable=False, index=True)
    
    rejection_reason = Column(Text, nullable=True)
    approved_by = Column(String, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    
    is_active = Column(Integer, default=1, nullable=False)  # SQLite uses integer for boolean
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    approved_users = relationship("User", foreign_keys=[approved_by])


class Screening(Base):
    """Screening session"""
    __tablename__ = "screenings"
    
    id = Column(String, primary_key=True)
    screening_name = Column(String, nullable=True)
    
    job_description = Column(Text, nullable=False)
    job_requirements = Column(JSON, nullable=False)  # Serialized JobRequirements
    
    status = Column(SQLEnum(ScreeningStatusDB), default=ScreeningStatusDB.CREATED, nullable=False)
    
    total_candidates = Column(Integer, default=0)
    shortlisted_count = Column(Integer, default=0)
    
    scoring_weights = Column(JSON, nullable=True)  # Custom weights if provided
    
    processing_time_seconds = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    candidates = relationship("Candidate", back_populates="screening", cascade="all, delete-orphan")


class Candidate(Base):
    """Candidate and their resume"""
    __tablename__ = "candidates"
    
    id = Column(String, primary_key=True)
    screening_id = Column(String, ForeignKey("screenings.id"), nullable=False)
    
    filename = Column(String, nullable=False)
    name = Column(String, nullable=True)  # Optional for fairness
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    
    resume_text = Column(Text, nullable=False)
    profile_data = Column(JSON, nullable=False)  # Serialized CandidateProfile
    
    # Embeddings stored separately in vector store, not in DB
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    screening = relationship("Screening", back_populates="candidates")
    score = relationship("Score", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    evidences = relationship("Evidence", back_populates="candidate", cascade="all, delete-orphan")


class Score(Base):
    """Candidate scoring result"""
    __tablename__ = "scores"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    candidate_id = Column(String, ForeignKey("candidates.id"), unique=True, nullable=False)
    
    overall_score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    rank = Column(Integer, nullable=True)
    
    # Component scores
    required_skill_score = Column(Float, nullable=False)
    semantic_score = Column(Float, nullable=False)
    experience_score = Column(Float, nullable=False)
    project_score = Column(Float, nullable=False)
    education_score = Column(Float, nullable=False)
    preferred_skill_score = Column(Float, nullable=False)
    llm_score = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    
    recommendation = Column(SQLEnum(RecommendationTypeDB), nullable=False)
    
    # Serialized data
    skill_matches = Column(JSON, nullable=False)  # List of SkillMatch
    llm_evaluation = Column(JSON, nullable=True)  # LLMEvaluation
    
    strengths = Column(JSON, nullable=False)  # List of strings
    gaps = Column(JSON, nullable=False)  # List of strings
    partial_matches = Column(JSON, nullable=False)  # List of strings
    
    explanation = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    candidate = relationship("Candidate", back_populates="score")


class Evidence(Base):
    """Evidence for requirements"""
    __tablename__ = "evidences"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    candidate_id = Column(String, ForeignKey("candidates.id"), nullable=False)
    
    requirement = Column(String, nullable=False)  # Requirement or skill name
    evidence_text = Column(Text, nullable=False)
    source = Column(String, nullable=False)  # Section source
    confidence = Column(Float, default=1.0)
    page = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    candidate = relationship("Candidate", back_populates="evidences")


# ============================================================================
# DATABASE UTILITIES
# ============================================================================

class Database:
    """Database connection manager"""
    
    def __init__(self, db_url: str = "sqlite:///./recruitai.db"):
        # For SQLite, use NullPool to avoid connection pooling issues
        if "sqlite" in db_url:
            from sqlalchemy.pool import NullPool
            self.engine = create_engine(
                db_url,
                connect_args={"check_same_thread": False},
                poolclass=NullPool
            )
        else:
            self.engine = create_engine(
                db_url,
                pool_size=20,
                max_overflow=40,
                pool_pre_ping=True
            )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
    def create_tables(self):
        """Create all tables"""
        Base.metadata.create_all(bind=self.engine)
        
    def drop_tables(self):
        """Drop all tables (use with caution)"""
        Base.metadata.drop_all(bind=self.engine)
        
    def get_session(self):
        """Get database session"""
        session = self.SessionLocal()
        try:
            yield session
        finally:
            session.close()


# Global database instance
db = Database()


def init_db():
    """Initialize database"""
    db.create_tables()


def get_db():
    """Dependency for FastAPI"""
    return next(db.get_session())
