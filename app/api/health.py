"""
Health check endpoint.
"""

from fastapi import APIRouter
from datetime import datetime

from app.config import get_settings
from app.models.schemas import HealthResponse

router = APIRouter()
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns service status and version information.
    """
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        timestamp=datetime.utcnow()
    )


@router.get("/api/health", response_model=HealthResponse)
async def api_health_check():
    """Alternative health check at /api/health"""
    return await health_check()
