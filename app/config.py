"""
Application configuration management.
Loads settings from environment variables with sensible defaults.
"""

import os
from typing import Optional, Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "RecruitAI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, description="Debug mode")
    
    # API
    API_HOST: str = Field(default="0.0.0.0", description="API host")
    API_PORT: int = Field(default=8000, description="API port")
    CORS_ORIGINS: list[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:3000",
        ],
        description="CORS allowed origins"
    )
    
    # LLM Configuration
    LLM_PROVIDER: Literal["openai", "groq"] = Field(
        default="openai",
        description="LLM provider: 'openai' or 'groq'"
    )
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API key")
    OPENAI_API_BASE: Optional[str] = Field(default=None, description="OpenAI API base URL (for custom endpoints like Nara Router)")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", description="OpenAI model name")
    OPENAI_TEMPERATURE: float = Field(default=0.1, ge=0.0, le=2.0, description="Temperature")
    OPENAI_MAX_TOKENS: int = Field(default=2000, description="Max tokens")
    
    # Groq
    GROQ_API_KEY: Optional[str] = Field(default=None, description="Groq API key")
    GROQ_MODEL: str = Field(
        default="openai/gpt-oss-20b",
        description="Groq model name"
    )
    GROQ_TEMPERATURE: float = Field(default=0.1, ge=0.0, le=2.0, description="Temperature")
    GROQ_MAX_TOKENS: int = Field(default=2000, description="Max tokens")
    
    # Embedding Configuration
    EMBEDDING_MODEL: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Sentence transformer model"
    )
    EMBEDDING_DIMENSION: int = Field(default=384, description="Embedding dimension")
    
    # Vector Store
    VECTOR_STORE_TYPE: Literal["faiss"] = Field(default="faiss", description="Vector store type")
    VECTOR_TOP_K: int = Field(default=5, ge=1, description="Top K results for retrieval")
    
    # Database
    DATABASE_URL: str = Field(
        default="sqlite:///./recruitai.db",
        description="Database URL"
    )
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = Field(default=10, description="Max file size in MB")
    ALLOWED_EXTENSIONS: list[str] = Field(
        default=[".pdf", ".docx"],
        description="Allowed file extensions"
    )
    UPLOAD_DIR: str = Field(default="temp_uploads", description="Upload directory")
    
    # Scoring Weights (default values, can be overridden per screening)
    WEIGHT_REQUIRED_SKILLS: float = Field(default=0.25, ge=0.0, le=1.0)
    WEIGHT_SEMANTIC: float = Field(default=0.25, ge=0.0, le=1.0)
    WEIGHT_EXPERIENCE: float = Field(default=0.15, ge=0.0, le=1.0)
    WEIGHT_PROJECTS: float = Field(default=0.10, ge=0.0, le=1.0)
    WEIGHT_EDUCATION: float = Field(default=0.05, ge=0.0, le=1.0)
    WEIGHT_PREFERRED_SKILLS: float = Field(default=0.05, ge=0.0, le=1.0)
    WEIGHT_LLM: float = Field(default=0.10, ge=0.0, le=1.0)
    WEIGHT_CONFIDENCE: float = Field(default=0.05, ge=0.0, le=1.0)
    
    # Confidence Thresholds
    CONFIDENCE_HIGH_THRESHOLD: float = Field(default=0.85, ge=0.0, le=1.0)
    CONFIDENCE_MEDIUM_THRESHOLD: float = Field(default=0.65, ge=0.0, le=1.0)
    
    # Recommendation Thresholds
    SCORE_STRONG_SHORTLIST: float = Field(default=80.0, ge=0.0, le=100.0)
    SCORE_SHORTLIST: float = Field(default=65.0, ge=0.0, le=100.0)
    SCORE_MAYBE: float = Field(default=50.0, ge=0.0, le=100.0)
    
    # Processing
    BATCH_SIZE: int = Field(default=10, description="Batch size for embedding generation")
    LLM_RETRY_ATTEMPTS: int = Field(default=3, description="LLM retry attempts")
    LLM_TIMEOUT_SECONDS: int = Field(default=30, description="LLM timeout")
    
    # Security
    ENABLE_FAIRNESS_FILTER: bool = Field(default=True, description="Enable fairness filtering")
    ENABLE_PROMPT_INJECTION_DEFENSE: bool = Field(default=True, description="Enable prompt injection defense")
    JWT_SECRET_KEY: str = Field(
        default="change-this-secret-key-in-production-min-32-chars",
        description="JWT secret key for token generation"
    )
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=1440, description="JWT token expiry in minutes (default 24 hours)")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    LOG_FILE: Optional[str] = Field(default="recruitai.log", description="Log file path")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    def get_api_key(self) -> str:
        """Get API key based on provider"""
        if self.LLM_PROVIDER == "openai":
            if not self.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not set in environment")
            return self.OPENAI_API_KEY
        elif self.LLM_PROVIDER == "groq":
            if not self.GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY not set in environment")
            return self.GROQ_API_KEY
        else:
            raise ValueError(f"Unknown LLM provider: {self.LLM_PROVIDER}")
    
    def get_model_name(self) -> str:
        """Get model name based on provider"""
        if self.LLM_PROVIDER == "openai":
            return self.OPENAI_MODEL
        elif self.LLM_PROVIDER == "groq":
            return self.GROQ_MODEL
        else:
            raise ValueError(f"Unknown LLM provider: {self.LLM_PROVIDER}")
    
    def get_temperature(self) -> float:
        """Get temperature based on provider"""
        if self.LLM_PROVIDER == "openai":
            return self.OPENAI_TEMPERATURE
        elif self.LLM_PROVIDER == "groq":
            return self.GROQ_TEMPERATURE
        else:
            return 0.1
    
    def get_max_tokens(self) -> int:
        """Get max tokens based on provider"""
        if self.LLM_PROVIDER == "openai":
            return self.OPENAI_MAX_TOKENS
        elif self.LLM_PROVIDER == "groq":
            return self.GROQ_MAX_TOKENS
        else:
            return 2000
    
    def validate_weights(self) -> bool:
        """Validate scoring weights sum to 1.0"""
        total = (
            self.WEIGHT_REQUIRED_SKILLS +
            self.WEIGHT_SEMANTIC +
            self.WEIGHT_EXPERIENCE +
            self.WEIGHT_PROJECTS +
            self.WEIGHT_EDUCATION +
            self.WEIGHT_PREFERRED_SKILLS +
            self.WEIGHT_LLM +
            self.WEIGHT_CONFIDENCE
        )
        return abs(total - 1.0) < 0.001


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings
