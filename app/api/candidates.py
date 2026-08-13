"""
Candidates API endpoints.
"""

import logging
from typing import List
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    DetailedCandidateResult,
    ComparisonRequest,
    ComparisonResult,
    CandidateProfile,
    ComponentScores,
    SkillMatch,
    Evidence,
    LLMEvaluation,
    RecommendationType,
    SkillMatchLevel
)
from app.models.database import Candidate, Score, get_db

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/{candidate_id}", response_model=DetailedCandidateResult)
async def get_candidate_details(candidate_id: str):
    """
    Get detailed information about a specific candidate.
    
    Returns complete profile, scores, skill matches, and evidence.
    """
    try:
        db = get_db()
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        if not candidate.score:
            raise HTTPException(status_code=400, detail="Candidate not yet scored")
        
        # Reconstruct profile
        profile = CandidateProfile(**candidate.profile_data)
        
        # Reconstruct component scores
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
        
        # Reconstruct skill matches
        skill_matches = [
            SkillMatch(**sm) for sm in candidate.score.skill_matches
        ]
        
        # Reconstruct LLM evaluation if present
        llm_evaluation = None
        if candidate.score.llm_evaluation:
            llm_evaluation = LLMEvaluation(**candidate.score.llm_evaluation)
        
        # Get evidence
        from app.models.database import Evidence as EvidenceDB
        evidences = db.query(EvidenceDB).filter(
            EvidenceDB.candidate_id == candidate_id
        ).all()
        
        evidence_map = {}
        for ev in evidences:
            if ev.requirement not in evidence_map:
                evidence_map[ev.requirement] = []
            
            evidence_map[ev.requirement].append(
                Evidence(
                    text=ev.evidence_text,
                    source=ev.source,
                    confidence=ev.confidence,
                    page=ev.page
                )
            )
        
        # Build result
        result = DetailedCandidateResult(
            candidate_id=candidate.id,
            name=candidate.name,
            filename=candidate.filename,
            overall_score=candidate.score.overall_score,
            confidence=candidate.score.confidence,
            rank=candidate.score.rank,
            recommendation=RecommendationType(candidate.score.recommendation.value),
            component_scores=component_scores,
            skill_matches=skill_matches,
            profile=profile,
            strengths=candidate.score.strengths,
            gaps=candidate.score.gaps,
            partial_matches=candidate.score.partial_matches,
            explanation=candidate.score.explanation,
            evidence_map=evidence_map,
            llm_evaluation=llm_evaluation
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get candidate details {candidate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare", response_model=ComparisonResult)
async def compare_candidates(request: ComparisonRequest):
    """
    Compare multiple candidates side-by-side.
    
    Accepts 2-4 candidate IDs and returns comparison analysis.
    """
    try:
        if len(request.candidate_ids) < 2 or len(request.candidate_ids) > 4:
            raise HTTPException(
                status_code=400,
                detail="Must provide 2-4 candidate IDs for comparison"
            )
        
        # Get details for all candidates
        candidates = []
        for candidate_id in request.candidate_ids:
            # Reuse get_candidate_details logic
            db = get_db()
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            
            if not candidate or not candidate.score:
                continue
            
            # Build detailed result (simplified version)
            profile = CandidateProfile(**candidate.profile_data)
            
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
            
            skill_matches = [SkillMatch(**sm) for sm in candidate.score.skill_matches]
            
            llm_evaluation = None
            if candidate.score.llm_evaluation:
                llm_evaluation = LLMEvaluation(**candidate.score.llm_evaluation)
            
            detailed = DetailedCandidateResult(
                candidate_id=candidate.id,
                name=candidate.name,
                filename=candidate.filename,
                overall_score=candidate.score.overall_score,
                confidence=candidate.score.confidence,
                rank=candidate.score.rank,
                recommendation=RecommendationType(candidate.score.recommendation.value),
                component_scores=component_scores,
                skill_matches=skill_matches,
                profile=profile,
                strengths=candidate.score.strengths,
                gaps=candidate.score.gaps,
                partial_matches=candidate.score.partial_matches,
                explanation=candidate.score.explanation,
                evidence_map={},
                llm_evaluation=llm_evaluation
            )
            
            candidates.append(detailed)
        
        if len(candidates) < 2:
            raise HTTPException(
                status_code=404,
                detail="Not enough valid candidates found for comparison"
            )
        
        # Build comparison matrix
        comparison_matrix = {}
        metrics = [
            "overall_score",
            "required_skill_score",
            "semantic_score",
            "experience_score",
            "project_score",
            "confidence"
        ]
        
        for metric in metrics:
            comparison_matrix[metric] = []
            for candidate in candidates:
                if metric == "overall_score":
                    comparison_matrix[metric].append(candidate.overall_score)
                elif metric == "confidence":
                    comparison_matrix[metric].append(candidate.confidence * 100)
                else:
                    score = getattr(candidate.component_scores, metric, 0.0)
                    comparison_matrix[metric].append(score)
        
        # Generate winner analysis
        from app.agents.explanation_agent import ExplanationAgent
        explanation_agent = ExplanationAgent()
        
        # Convert first two candidates to CandidateScore for comparison
        # (Simplified - in production, store full CandidateScore objects)
        winner_analysis = f"Top candidate: {candidates[0].name or candidates[0].filename} " \
                         f"with score {candidates[0].overall_score:.1f}. " \
                         f"Key differentiators: {', '.join(candidates[0].strengths[:2])}"
        
        result = ComparisonResult(
            screening_id=request.screening_id,
            candidates=candidates,
            comparison_matrix=comparison_matrix,
            winner_analysis=winner_analysis
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to compare candidates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{candidate_id}/evidence")
async def get_candidate_evidence(candidate_id: str):
    """
    Get evidence supporting candidate evaluation.
    
    Returns all evidence retrieved during screening.
    """
    try:
        db = get_db()
        
        from app.models.database import Evidence as EvidenceDB
        evidences = db.query(EvidenceDB).filter(
            EvidenceDB.candidate_id == candidate_id
        ).all()
        
        if not evidences:
            raise HTTPException(status_code=404, detail="No evidence found for candidate")
        
        evidence_map = {}
        for ev in evidences:
            if ev.requirement not in evidence_map:
                evidence_map[ev.requirement] = []
            
            evidence_map[ev.requirement].append({
                "text": ev.evidence_text,
                "source": ev.source,
                "confidence": ev.confidence,
                "page": ev.page,
                "created_at": ev.created_at
            })
        
        return {
            "candidate_id": candidate_id,
            "evidence_count": len(evidences),
            "evidence_map": evidence_map
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get evidence for {candidate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
