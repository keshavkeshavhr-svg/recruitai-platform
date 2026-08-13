"""
Screenings API endpoints.
"""

import logging
import uuid
import json
from typing import List
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.models.schemas import (
    ScreeningRequest,
    ScreeningResponse,
    ScreeningResults,
    UploadResponse,
    AnalysisStatusResponse,
    ScreeningStatus,
    ErrorResponse,
    ScoringWeights
)
from app.models.database import (
    Screening,
    Candidate,
    Score,
    ScreeningStatusDB,
    RecommendationTypeDB,
    get_db,
    db
)
from app.services.llm import get_llm_service
from app.services.embeddings import get_embedding_service
from app.services.vector_store import get_vector_store_manager
from app.services.parser import get_parser
from app.services.security import get_security_service
from app.agents.orchestrator import create_orchestrator

router = APIRouter()
settings = get_settings()
logger = logging.getLogger(__name__)


@router.post("", response_model=ScreeningResponse, status_code=201)
async def create_screening(request: ScreeningRequest):
    """
    Create a new screening session.
    
    Analyzes the job description and creates a screening record.
    """
    db_session = db.SessionLocal()
    try:
        # Generate screening ID
        screening_id = str(uuid.uuid4())
        
        logger.info(f"Creating screening {screening_id}")
        
        # Get orchestrator
        orchestrator = create_orchestrator(
            llm_service=get_llm_service(),
            embedding_service=get_embedding_service(),
            vector_store_manager=get_vector_store_manager(),
            parser=get_parser(),
            security_service=get_security_service(),
            settings=settings
        )
        
        # Analyze job description
        job_requirements = orchestrator._analyze_job_description(request.job_description)
        
        # Save to database
        screening = Screening(
            id=screening_id,
            screening_name=request.screening_name,
            job_description=request.job_description,
            job_requirements=job_requirements.model_dump(),
            status=ScreeningStatusDB.CREATED,
            scoring_weights=request.weights.model_dump() if request.weights else None,
            created_at=datetime.utcnow()
        )
        
        db_session.add(screening)
        db_session.commit()
        
        logger.info(f"Screening {screening_id} created successfully")
        
        return ScreeningResponse(
            screening_id=screening_id,
            status=ScreeningStatus.CREATED,
            job_requirements=job_requirements,
            created_at=screening.created_at
        )
        
    except Exception as e:
        db_session.rollback()
        logger.error(f"Failed to create screening: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db_session.close()


@router.post("/{screening_id}/resumes", response_model=UploadResponse)
async def upload_resumes(
    screening_id: str,
    files: List[UploadFile] = File(...)
):
    """
    Upload resumes for a screening.
    
    Accepts PDF and DOCX files.
    """
    try:
        logger.info(f"Uploading {len(files)} resumes for screening {screening_id}")
        
        # Validate screening exists
        db = get_db()
        screening = db.query(Screening).filter(Screening.id == screening_id).first()
        
        if not screening:
            raise HTTPException(status_code=404, detail="Screening not found")
        
        # Validate file types and sizes
        parser = get_parser()
        uploaded_count = 0
        candidate_ids = []
        
        for file in files:
            # Check file extension
            if not parser.is_supported(file.filename):
                logger.warning(f"Unsupported file type: {file.filename}")
                continue
            
            # Check file size
            content = await file.read()
            file_size_mb = len(content) / (1024 * 1024)
            
            if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
                logger.warning(f"File too large: {file.filename} ({file_size_mb:.2f}MB)")
                continue
            
            # Create candidate record (not yet analyzed)
            candidate_id = str(uuid.uuid4())
            
            candidate = Candidate(
                id=candidate_id,
                screening_id=screening_id,
                filename=file.filename,
                resume_text="",  # Will be filled during analysis
                profile_data={},  # Will be filled during analysis
                created_at=datetime.utcnow()
            )
            
            db.add(candidate)
            uploaded_count += 1
            candidate_ids.append(candidate_id)
        
        db.commit()
        
        logger.info(f"Uploaded {uploaded_count} resumes for screening {screening_id}")
        
        return UploadResponse(
            screening_id=screening_id,
            uploaded_count=uploaded_count,
            candidate_ids=candidate_ids
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload resumes: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{screening_id}/analyze")
async def analyze_screening(
    screening_id: str,
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    Analyze screening with uploaded resumes.
    
    This is a combined endpoint that uploads and analyzes in one call.
    For production, consider splitting into upload + async analysis.
    """
    try:
        logger.info(f"Starting analysis for screening {screening_id} with {len(files)} resumes")
        
        # Validate screening exists
        db = get_db()
        screening = db.query(Screening).filter(Screening.id == screening_id).first()
        
        if not screening:
            raise HTTPException(status_code=404, detail="Screening not found")
        
        # Update status to processing
        screening.status = ScreeningStatusDB.PROCESSING
        db.commit()
        
        # Prepare resume files
        resume_files = []
        for file in files:
            content = await file.read()
            resume_files.append((content, file.filename))
        
        # Get orchestrator
        orchestrator = create_orchestrator(
            llm_service=get_llm_service(),
            embedding_service=get_embedding_service(),
            vector_store_manager=get_vector_store_manager(),
            parser=get_parser(),
            security_service=get_security_service(),
            settings=settings
        )
        
        # Load job requirements
        from app.models.schemas import JobRequirements
        job_requirements = JobRequirements(**screening.job_requirements)
        
        # Load custom weights if provided
        custom_weights = None
        if screening.scoring_weights:
            custom_weights = ScoringWeights(**screening.scoring_weights)
        
        # Run screening
        results = orchestrator.run_screening(
            screening_id=screening_id,
            job_description=screening.job_description,
            resume_files=resume_files,
            custom_weights=custom_weights
        )
        
        # Save candidates and scores to database
        for candidate_result in results.candidates_ranked:
            # Get full profile from orchestrator cache
            profile = orchestrator.get_candidate_profile(candidate_result.candidate_id)
            
            if not profile:
                logger.warning(f"Profile not found for candidate {candidate_result.candidate_id}, skipping")
                continue
            
            # Create or update candidate
            candidate = db.query(Candidate).filter(
                Candidate.id == candidate_result.candidate_id
            ).first()
            
            if not candidate:
                candidate = Candidate(
                    id=candidate_result.candidate_id,
                    screening_id=screening_id,
                    name=profile.name,
                    email=profile.email,
                    phone=profile.phone,
                    filename=profile.filename,
                    resume_text=profile.resume_text,
                    profile_data=profile.model_dump()
                )
                db.add(candidate)
            
            # Create or update score
            if candidate.score:
                score = candidate.score
            else:
                score = Score(candidate_id=candidate_result.candidate_id)
                db.add(score)
            
            # Update score fields
            score.overall_score = candidate_result.overall_score
            score.confidence = candidate_result.confidence
            score.rank = candidate_result.rank
            score.recommendation = RecommendationTypeDB[candidate_result.recommendation]
            score.strengths = candidate_result.strengths
            score.gaps = candidate_result.gaps
            score.partial_matches = []  # Not provided in CandidateResult
            score.skill_matches = []  # Not provided in CandidateResult
            score.explanation = f"Score: {candidate_result.overall_score:.2f}/100"  # Placeholder
            
            # Component scores
            score.required_skill_score = candidate_result.component_scores.required_skill_score
            score.semantic_score = candidate_result.component_scores.semantic_score
            score.experience_score = candidate_result.component_scores.experience_score
            score.project_score = candidate_result.component_scores.project_score
            score.education_score = candidate_result.component_scores.education_score
            score.preferred_skill_score = candidate_result.component_scores.preferred_skill_score
            score.llm_score = candidate_result.component_scores.llm_score
            score.confidence_score = candidate_result.component_scores.confidence_score
        
        # Update screening status
        screening.status = ScreeningStatusDB.COMPLETED
        screening.total_candidates = results.total_candidates
        screening.shortlisted_count = results.shortlisted_count
        screening.processing_time_seconds = results.processing_time_seconds
        screening.completed_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Analysis complete for screening {screening_id}")
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis failed for screening {screening_id}: {e}")
        
        # Update status to failed
        db = get_db()
        screening = db.query(Screening).filter(Screening.id == screening_id).first()
        if screening:
            screening.status = ScreeningStatusDB.FAILED
            db.commit()
        
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{screening_id}", response_model=ScreeningResults)
async def get_screening(screening_id: str):
    """
    Get screening results.
    
    Returns ranked candidates and their scores.
    """
    try:
        db = get_db()
        screening = db.query(Screening).filter(Screening.id == screening_id).first()
        
        if not screening:
            raise HTTPException(status_code=404, detail="Screening not found")
        
        if screening.status != ScreeningStatusDB.COMPLETED:
            raise HTTPException(
                status_code=400,
                detail=f"Screening not completed. Status: {screening.status.value}"
            )
        
        # Load job requirements
        from app.models.schemas import JobRequirements, CandidateResult, RecommendationType
        job_requirements = JobRequirements(**screening.job_requirements)
        
        # Load candidates and scores
        candidates = db.query(Candidate).filter(
            Candidate.screening_id == screening_id
        ).all()
        
        candidate_results = []
        
        for candidate in candidates:
            if candidate.score:
                # Load score data
                from app.models.schemas import ComponentScores
                
                component_scores = ComponentScores(
                    required_skill_score=candidate.score.required_skill_score,
                    semantic_score=candidate.score.semantic_score,
                    experience_score=candidate.score.experience_score,
                    project_score=candidate.score.project_score,
                    education_score=candidate.score.education_score,
                    preferred_skill_score=candidate.score.preferred_skill_score,
                    llm_score=candidate.score.llm_score,
                    confidence_score=candidate.score.confidence_score
                )
                
                result = CandidateResult(
                    rank=candidate.score.rank,
                    candidate_id=candidate.id,
                    name=candidate.name,
                    filename=candidate.filename,
                    overall_score=candidate.score.overall_score,
                    confidence=candidate.score.confidence,
                    recommendation=RecommendationType(candidate.score.recommendation.value),
                    strengths=candidate.score.strengths,
                    gaps=candidate.score.gaps,
                    component_scores=component_scores
                )
                
                candidate_results.append(result)
        
        # Sort by rank
        candidate_results.sort(key=lambda x: x.rank)
        
        results = ScreeningResults(
            screening_id=screening_id,
            job_title=job_requirements.job_title,
            total_candidates=screening.total_candidates,
            shortlisted_count=screening.shortlisted_count,
            candidates_ranked=candidate_results,
            processing_time_seconds=screening.processing_time_seconds,
            created_at=screening.created_at,
            completed_at=screening.completed_at
        )
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get screening {screening_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[dict])
async def list_screenings():
    """
    List all screenings.
    
    Returns summary of all screening sessions.
    """
    try:
        db_session = db.SessionLocal()
        try:
            screenings = db_session.query(Screening).order_by(Screening.created_at.desc()).all()
            
            results = []
            for screening in screenings:
                from app.models.schemas import JobRequirements
                job_req = JobRequirements(**screening.job_requirements)
                
                results.append({
                    "screening_id": screening.id,
                    "screening_name": screening.screening_name,
                    "job_title": job_req.job_title,
                    "status": screening.status.value,
                    "total_candidates": screening.total_candidates or 0,
                    "shortlisted_count": screening.shortlisted_count or 0,
                    "created_at": screening.created_at.isoformat() if screening.created_at else None,
                    "completed_at": screening.completed_at.isoformat() if screening.completed_at else None
                })
            
            return JSONResponse(content=results)
        finally:
            db_session.close()
        
    except Exception as e:
        logger.error(f"Failed to list screenings: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{screening_id}")
async def delete_screening(screening_id: str):
    """
    Delete a screening and all associated data.
    
    Useful for cleaning up failed or test screenings.
    """
    try:
        db_session = db.SessionLocal()
        try:
            screening = db_session.query(Screening).filter(Screening.id == screening_id).first()
            
            if not screening:
                raise HTTPException(status_code=404, detail="Screening not found")
            
            # Delete screening (cascade will handle candidates, scores, evidences)
            db_session.delete(screening)
            db_session.commit()
            
            logger.info(f"Deleted screening {screening_id}")
            
            return {"message": f"Screening {screening_id} deleted successfully"}
            
        finally:
            db_session.close()
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete screening {screening_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
