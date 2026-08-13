"""
Pydantic models for request/response validation and data structures.
All models use Pydantic v2 syntax.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Literal, Union
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict


# ============================================================================
# ENUMS
# ============================================================================

class SkillMatchLevel(str, Enum):
    """Skill matching levels"""
    MATCHED = "MATCHED"
    PARTIAL = "PARTIAL"
    MISSING = "MISSING"
    UNKNOWN = "UNKNOWN"


class RecommendationType(str, Enum):
    """Candidate recommendation types"""
    STRONG_SHORTLIST = "STRONG_SHORTLIST"
    SHORTLIST = "SHORTLIST"
    MAYBE = "MAYBE"
    REJECT = "REJECT"


class ScreeningStatus(str, Enum):
    """Screening job status"""
    CREATED = "CREATED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# ============================================================================
# JOB DESCRIPTION MODELS
# ============================================================================

class JobRequirements(BaseModel):
    """Structured job requirements extracted from job description"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    job_title: str = Field(..., description="Job title")
    required_skills: List[str] = Field(default_factory=list, description="Must-have skills")
    preferred_skills: List[str] = Field(default_factory=list, description="Nice-to-have skills")
    soft_skills: List[str] = Field(default_factory=list, description="Soft skills required")
    minimum_experience_years: float = Field(default=0.0, ge=0, description="Minimum years of experience")
    education_requirements: List[str] = Field(default_factory=list, description="Education requirements")
    responsibilities: List[str] = Field(default_factory=list, description="Job responsibilities")
    technologies: List[str] = Field(default_factory=list, description="Technologies/tools mentioned")
    domain: Optional[str] = Field(None, description="Domain/industry")
    must_have_requirements: List[str] = Field(default_factory=list, description="Critical requirements")
    nice_to_have_requirements: List[str] = Field(default_factory=list, description="Optional requirements")


class JobDescriptionInput(BaseModel):
    """Input for job description"""
    text: str = Field(..., min_length=50, description="Job description text")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


# ============================================================================
# CANDIDATE/RESUME MODELS
# ============================================================================

class Evidence(BaseModel):
    """Evidence for a skill or requirement"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    text: str = Field(..., description="Evidence text from resume")
    source: str = Field(..., description="Source section (e.g., 'experience', 'projects')")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence in evidence")
    page: Optional[int] = Field(None, description="Page number if available")


class SkillMatch(BaseModel):
    """Skill matching result"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    skill: str = Field(..., description="Skill name")
    match_level: SkillMatchLevel = Field(..., description="Match level")
    evidence: List[Evidence] = Field(default_factory=list, description="Supporting evidence")
    similarity_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Semantic similarity")


class ExperienceEntry(BaseModel):
    """Work experience entry"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    title: Optional[str] = Field(None, description="Job title")
    company: Optional[str] = Field(None, description="Company name")
    duration: Optional[str] = Field(None, description="Duration (e.g., '2 years')")
    years: Optional[float] = Field(None, ge=0, description="Years in numeric form")
    description: str = Field(..., description="Experience description")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")


class ProjectEntry(BaseModel):
    """Project entry"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    name: str = Field(..., description="Project name")
    description: str = Field(..., description="Project description")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    role: Optional[str] = Field(None, description="Role in project")


class EducationEntry(BaseModel):
    """Education entry"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    degree: str = Field(..., description="Degree name")
    institution: Optional[str] = Field(None, description="Institution name")
    year: Optional[Union[str, int]] = Field(None, description="Graduation year")
    field: Optional[str] = Field(None, description="Field of study")


class CandidateProfile(BaseModel):
    """Structured candidate profile extracted from resume"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    candidate_id: str = Field(..., description="Unique candidate ID")
    name: Optional[str] = Field(None, description="Candidate name (optional for fairness)")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    
    skills: List[str] = Field(default_factory=list, description="Extracted skills")
    experience: List[ExperienceEntry] = Field(default_factory=list, description="Work experience")
    total_experience_years: float = Field(default=0.0, ge=0, description="Total years of experience")
    projects: List[ProjectEntry] = Field(default_factory=list, description="Projects")
    education: List[EducationEntry] = Field(default_factory=list, description="Education")
    certifications: List[str] = Field(default_factory=list, description="Certifications")
    
    summary: Optional[str] = Field(None, description="Professional summary")
    technologies: List[str] = Field(default_factory=list, description="All technologies mentioned")
    
    # Metadata
    resume_text: str = Field(..., description="Full resume text")
    filename: str = Field(..., description="Original filename")


class ResumeChunk(BaseModel):
    """Resume chunk for vector storage"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    candidate_id: str = Field(..., description="Candidate ID")
    section: str = Field(..., description="Section name")
    text: str = Field(..., description="Chunk text")
    page: Optional[int] = Field(None, description="Page number")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


# ============================================================================
# SCORING MODELS
# ============================================================================

class ComponentScores(BaseModel):
    """Individual component scores"""
    model_config = ConfigDict(use_enum_values=True)
    
    required_skill_score: float = Field(..., ge=0.0, le=100.0, description="Required skill match score")
    semantic_score: float = Field(..., ge=0.0, le=100.0, description="Semantic similarity score")
    experience_score: float = Field(..., ge=0.0, le=100.0, description="Experience relevance score")
    project_score: float = Field(..., ge=0.0, le=100.0, description="Project relevance score")
    education_score: float = Field(..., ge=0.0, le=100.0, description="Education score")
    preferred_skill_score: float = Field(..., ge=0.0, le=100.0, description="Preferred skill score")
    llm_score: float = Field(..., ge=0.0, le=100.0, description="LLM evaluation score")
    confidence_score: float = Field(..., ge=0.0, le=100.0, description="Confidence score")


class LLMEvaluation(BaseModel):
    """LLM evaluation result"""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    technical_fit: float = Field(..., ge=0, le=100, description="Technical fit score")
    experience_fit: float = Field(..., ge=0, le=100, description="Experience fit score")
    project_fit: float = Field(..., ge=0, le=100, description="Project fit score")
    
    strengths: List[str] = Field(default_factory=list, description="Key strengths")
    gaps: List[str] = Field(default_factory=list, description="Skill/experience gaps")
    
    recommendation: RecommendationType = Field(..., description="Recommendation type")
    reasoning: str = Field(..., min_length=10, description="Reasoning for evaluation")


class CandidateScore(BaseModel):
    """Complete candidate scoring result"""
    model_config = ConfigDict(use_enum_values=True)
    
    candidate_id: str = Field(..., description="Candidate ID")
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall weighted score")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in scoring")
    
    component_scores: ComponentScores = Field(..., description="Individual component scores")
    skill_matches: List[SkillMatch] = Field(default_factory=list, description="Skill matching results")
    
    llm_evaluation: Optional[LLMEvaluation] = Field(None, description="LLM evaluation")
    
    rank: Optional[int] = Field(None, ge=1, description="Rank among candidates")
    recommendation: RecommendationType = Field(..., description="Final recommendation")
    
    strengths: List[str] = Field(default_factory=list, description="Top strengths")
    gaps: List[str] = Field(default_factory=list, description="Missing requirements")
    partial_matches: List[str] = Field(default_factory=list, description="Partial matches")
    
    explanation: str = Field(..., description="Human-readable explanation")
    evidence_map: Dict[str, List[Evidence]] = Field(default_factory=dict, description="Evidence per requirement")


# ============================================================================
# SCREENING MODELS
# ============================================================================

class ScreeningRequest(BaseModel):
    """Request to create a new screening"""
    job_description: str = Field(..., min_length=50, description="Job description text")
    screening_name: Optional[str] = Field(None, description="Optional screening name")
    weights: Optional[Dict[str, float]] = Field(None, description="Custom scoring weights")


class ScreeningResponse(BaseModel):
    """Response for created screening"""
    screening_id: str = Field(..., description="Unique screening ID")
    status: ScreeningStatus = Field(..., description="Screening status")
    job_requirements: JobRequirements = Field(..., description="Extracted job requirements")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class CandidateResult(BaseModel):
    """Candidate result in ranking"""
    model_config = ConfigDict(use_enum_values=True)
    
    rank: int = Field(..., ge=1, description="Rank position")
    candidate_id: str = Field(..., description="Candidate ID")
    name: Optional[str] = Field(None, description="Candidate name")
    filename: str = Field(..., description="Resume filename")
    
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall score")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence")
    recommendation: RecommendationType = Field(..., description="Recommendation")
    
    strengths: List[str] = Field(default_factory=list, description="Key strengths")
    gaps: List[str] = Field(default_factory=list, description="Missing requirements")
    
    component_scores: ComponentScores = Field(..., description="Component scores")


class ScreeningResults(BaseModel):
    """Complete screening results"""
    screening_id: str = Field(..., description="Screening ID")
    job_title: str = Field(..., description="Job title")
    
    total_candidates: int = Field(..., ge=0, description="Total candidates analyzed")
    shortlisted_count: int = Field(..., ge=0, description="Number shortlisted")
    
    candidates_ranked: List[CandidateResult] = Field(..., description="Ranked candidate list")
    
    processing_time_seconds: float = Field(..., ge=0, description="Processing time")
    created_at: datetime = Field(..., description="Creation timestamp")
    completed_at: datetime = Field(..., description="Completion timestamp")


class DetailedCandidateResult(BaseModel):
    """Detailed candidate result with full evidence"""
    model_config = ConfigDict(use_enum_values=True)
    
    candidate_id: str = Field(..., description="Candidate ID")
    name: Optional[str] = Field(None, description="Candidate name")
    filename: str = Field(..., description="Resume filename")
    
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall score")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence")
    rank: int = Field(..., ge=1, description="Rank")
    recommendation: RecommendationType = Field(..., description="Recommendation")
    
    component_scores: ComponentScores = Field(..., description="Component scores")
    skill_matches: List[SkillMatch] = Field(..., description="Detailed skill matches")
    
    profile: CandidateProfile = Field(..., description="Full candidate profile")
    
    strengths: List[str] = Field(..., description="Strengths")
    gaps: List[str] = Field(..., description="Gaps")
    partial_matches: List[str] = Field(..., description="Partial matches")
    
    explanation: str = Field(..., description="Detailed explanation")
    evidence_map: Dict[str, List[Evidence]] = Field(..., description="Evidence mapping")
    
    llm_evaluation: Optional[LLMEvaluation] = Field(None, description="LLM evaluation")


# ============================================================================
# COMPARISON MODELS
# ============================================================================

class ComparisonRequest(BaseModel):
    """Request to compare candidates"""
    screening_id: str = Field(..., description="Screening ID")
    candidate_ids: List[str] = Field(..., min_length=2, max_length=4, description="2-4 candidate IDs")


class ComparisonResult(BaseModel):
    """Comparison result for multiple candidates"""
    screening_id: str = Field(..., description="Screening ID")
    candidates: List[DetailedCandidateResult] = Field(..., description="Candidates being compared")
    
    comparison_matrix: Dict[str, List[float]] = Field(..., description="Score comparison matrix")
    winner_analysis: str = Field(..., description="Analysis of why top candidate ranks higher")


# ============================================================================
# API RESPONSE MODELS
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class UploadResponse(BaseModel):
    """Resume upload response"""
    screening_id: str = Field(..., description="Screening ID")
    uploaded_count: int = Field(..., ge=0, description="Number of resumes uploaded")
    candidate_ids: List[str] = Field(..., description="Created candidate IDs")


class AnalysisStatusResponse(BaseModel):
    """Analysis status response"""
    screening_id: str = Field(..., description="Screening ID")
    status: ScreeningStatus = Field(..., description="Current status")
    progress: float = Field(..., ge=0.0, le=100.0, description="Progress percentage")
    message: str = Field(..., description="Status message")
    candidates_processed: int = Field(default=0, description="Candidates processed")
    total_candidates: int = Field(default=0, description="Total candidates")


# ============================================================================
# CONFIGURATION MODELS
# ============================================================================

class ScoringWeights(BaseModel):
    """Configurable scoring weights"""
    required_skill_match: float = Field(0.25, ge=0.0, le=1.0)
    semantic_similarity: float = Field(0.25, ge=0.0, le=1.0)
    experience_relevance: float = Field(0.15, ge=0.0, le=1.0)
    project_relevance: float = Field(0.10, ge=0.0, le=1.0)
    education: float = Field(0.05, ge=0.0, le=1.0)
    preferred_skills: float = Field(0.05, ge=0.0, le=1.0)
    llm_evaluation: float = Field(0.10, ge=0.0, le=1.0)
    confidence_factor: float = Field(0.05, ge=0.0, le=1.0)
    
    def validate_sum(self) -> bool:
        """Validate weights sum to 1.0"""
        total = sum([
            self.required_skill_match,
            self.semantic_similarity,
            self.experience_relevance,
            self.project_relevance,
            self.education,
            self.preferred_skills,
            self.llm_evaluation,
            self.confidence_factor
        ])
        return abs(total - 1.0) < 0.001


# ============================================================================
# AUTHENTICATION MODELS
# ============================================================================

class UserRole(str, Enum):
    """User role enum"""
    RECRUITER = "RECRUITER"
    SUPER_ADMIN = "SUPER_ADMIN"


class UserStatus(str, Enum):
    """User account status enum"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"


class UserRegisterRequest(BaseModel):
    """Recruiter registration request"""
    email: str = Field(..., description="Work email address")
    password: str = Field(..., min_length=8, description="Password")
    full_name: str = Field(..., min_length=2, description="Full name")
    phone: Optional[str] = Field(None, description="Phone number")
    company: Optional[str] = Field(None, description="Company name")
    designation: Optional[str] = Field(None, description="Designation/Title")
    experience_years: Optional[float] = Field(None, ge=0, description="Years of experience")


class UserLoginRequest(BaseModel):
    """User login request"""
    email: str = Field(..., description="Email address")
    password: str = Field(..., description="Password")


class UserResponse(BaseModel):
    """User response (without password)"""
    id: str
    email: str
    full_name: str
    phone: Optional[str]
    company: Optional[str]
    designation: Optional[str]
    experience_years: Optional[float]
    role: UserRole
    status: UserStatus
    created_at: datetime
    last_login: Optional[datetime]


class LoginResponse(BaseModel):
    """Login response with token"""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")


class TokenData(BaseModel):
    """Token payload data"""
    user_id: str
    email: str
    role: UserRole


class UserApprovalRequest(BaseModel):
    """Request to approve/reject a user"""
    user_id: str = Field(..., description="User ID to approve/reject")
    action: Literal["approve", "reject", "suspend", "reactivate"] = Field(..., description="Action to perform")
    rejection_reason: Optional[str] = Field(None, description="Reason for rejection (required for reject action)")


class UserListResponse(BaseModel):
    """List of users with pagination"""
    users: List[UserResponse]
    total: int
    page: int
    page_size: int
