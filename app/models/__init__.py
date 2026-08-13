"""
Models package - exports all schemas and database models
"""

from app.models.schemas import (
    # Enums
    SkillMatchLevel,
    RecommendationType,
    ScreeningStatus,
    
    # Job models
    JobRequirements,
    JobDescriptionInput,
    
    # Candidate models
    Evidence,
    SkillMatch,
    ExperienceEntry,
    ProjectEntry,
    EducationEntry,
    CandidateProfile,
    ResumeChunk,
    
    # Scoring models
    ComponentScores,
    LLMEvaluation,
    CandidateScore,
    
    # Screening models
    ScreeningRequest,
    ScreeningResponse,
    CandidateResult,
    ScreeningResults,
    DetailedCandidateResult,
    
    # Comparison models
    ComparisonRequest,
    ComparisonResult,
    
    # API models
    HealthResponse,
    ErrorResponse,
    UploadResponse,
    AnalysisStatusResponse,
    
    # Config models
    ScoringWeights,
)

from app.models.database import (
    Base,
    Screening,
    Candidate,
    Score,
    Evidence as EvidenceDB,
    ScreeningStatusDB,
    RecommendationTypeDB,
    Database,
    db,
    init_db,
    get_db,
)

__all__ = [
    # Enums
    "SkillMatchLevel",
    "RecommendationType",
    "ScreeningStatus",
    
    # Job models
    "JobRequirements",
    "JobDescriptionInput",
    
    # Candidate models
    "Evidence",
    "SkillMatch",
    "ExperienceEntry",
    "ProjectEntry",
    "EducationEntry",
    "CandidateProfile",
    "ResumeChunk",
    
    # Scoring models
    "ComponentScores",
    "LLMEvaluation",
    "CandidateScore",
    
    # Screening models
    "ScreeningRequest",
    "ScreeningResponse",
    "CandidateResult",
    "ScreeningResults",
    "DetailedCandidateResult",
    
    # Comparison models
    "ComparisonRequest",
    "ComparisonResult",
    
    # API models
    "HealthResponse",
    "ErrorResponse",
    "UploadResponse",
    "AnalysisStatusResponse",
    
    # Config models
    "ScoringWeights",
    
    # Database models
    "Base",
    "Screening",
    "Candidate",
    "Score",
    "EvidenceDB",
    "ScreeningStatusDB",
    "RecommendationTypeDB",
    "Database",
    "db",
    "init_db",
    "get_db",
]
