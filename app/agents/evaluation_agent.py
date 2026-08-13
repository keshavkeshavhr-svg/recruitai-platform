"""
LLM Evaluation Agent - Qualitative candidate evaluation using LLM.
"""

import logging
from typing import Dict, List

from app.models.schemas import (
    JobRequirements,
    CandidateProfile,
    Evidence,
    SkillMatch,
    LLMEvaluation,
    ComponentScores,
    RecommendationType
)
from app.services.llm import LLMService
from app.prompts.evaluation_prompts import (
    LLM_EVALUATION_SYSTEM_PROMPT,
    get_evaluation_prompt
)

logger = logging.getLogger(__name__)


class LLMEvaluationAgent:
    """
    Agent for qualitative candidate evaluation using LLM.
    
    This agent provides nuanced evaluation considering:
    - Technical skill depth and relevance
    - Experience quality and relevance
    - Project relevance and complexity
    - Overall fit assessment
    
    The LLM evaluation is combined with deterministic scores for final ranking.
    """
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        logger.info("Initialized LLMEvaluationAgent")
    
    def evaluate(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile,
        skill_matches: List[SkillMatch],
        evidence_map: Dict[str, List[Evidence]],
        component_scores: ComponentScores
    ) -> LLMEvaluation:
        """
        Evaluate candidate using LLM.
        
        Args:
            requirements: Job requirements
            profile: Candidate profile
            skill_matches: Skill matching results
            evidence_map: Evidence mapping
            component_scores: Deterministic component scores
        
        Returns:
            LLMEvaluation object
        """
        logger.info(f"LLM evaluation for candidate {profile.candidate_id}")
        
        # Generate evidence summary
        evidence_summary = self._generate_evidence_summary(evidence_map, max_items=15)
        
        # Prepare data for LLM
        job_dict = requirements.model_dump()
        profile_dict = {
            'total_experience_years': profile.total_experience_years,
            'skills': profile.skills,
            'technologies': profile.technologies,
            'experience_count': len(profile.experience),
            'project_count': len(profile.projects),
            'education_count': len(profile.education)
        }
        
        skill_matches_dict = [
            {
                'skill': sm.skill,
                'match_level': sm.match_level.value,
                'similarity': sm.similarity_score
            }
            for sm in skill_matches[:20]  # Top 20 skills
        ]
        
        # Generate prompts
        system_prompt = LLM_EVALUATION_SYSTEM_PROMPT
        user_prompt = get_evaluation_prompt(
            job_requirements=job_dict,
            candidate_profile=profile_dict,
            evidence_summary=evidence_summary,
            skill_matches=skill_matches_dict
        )
        
        try:
            # Create fallback evaluation
            fallback_eval = self._create_fallback_evaluation(
                component_scores,
                skill_matches
            )
            
            # Call LLM with structured output and fallback
            evaluation = self.llm_service.generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                response_model=LLMEvaluation,
                temperature=0.1,
                fallback_value=fallback_eval
            )
            
            # Validate and adjust if needed
            evaluation = self._validate_evaluation(evaluation, component_scores)
            
            logger.info(f"LLM evaluation complete: {evaluation.recommendation.value}, "
                       f"technical_fit={evaluation.technical_fit:.1f}")
            
            return evaluation
            
        except Exception as e:
            logger.error(f"LLM evaluation failed: {e}")
            logger.warning("Using fallback evaluation")
            return fallback_eval
    
    def _generate_evidence_summary(
        self,
        evidence_map: Dict[str, List[Evidence]],
        max_items: int = 15
    ) -> str:
        """Generate concise evidence summary for LLM"""
        if not evidence_map:
            return "No specific evidence found in resume."
        
        summary_parts = []
        
        # Sort by confidence
        sorted_items = sorted(
            evidence_map.items(),
            key=lambda x: max(e.confidence for e in x[1]) if x[1] else 0,
            reverse=True
        )[:max_items]
        
        for req, evidence_list in sorted_items:
            if evidence_list:
                best = max(evidence_list, key=lambda e: e.confidence)
                # Truncate text
                text = best.text[:150] + "..." if len(best.text) > 150 else best.text
                summary_parts.append(
                    f"{req}: \"{text}\" (from {best.source}, confidence: {best.confidence:.2f})"
                )
        
        return "\n".join(summary_parts)
    
    def _create_fallback_evaluation(
        self,
        component_scores: ComponentScores,
        skill_matches: List[SkillMatch]
    ) -> LLMEvaluation:
        """
        Create fallback evaluation based on deterministic scores.
        Used when LLM call fails.
        """
        # Average of related component scores
        technical_fit = (
            component_scores.required_skill_score * 0.6 +
            component_scores.preferred_skill_score * 0.4
        )
        
        experience_fit = component_scores.experience_score
        project_fit = component_scores.project_score
        
        # Determine recommendation based on scores
        avg_score = (technical_fit + experience_fit + project_fit) / 3
        
        if avg_score >= 80:
            recommendation = RecommendationType.STRONG_SHORTLIST
        elif avg_score >= 65:
            recommendation = RecommendationType.SHORTLIST
        elif avg_score >= 50:
            recommendation = RecommendationType.MAYBE
        else:
            recommendation = RecommendationType.REJECT
        
        # Generate strengths and gaps
        strengths = []
        gaps = []
        
        for sm in skill_matches[:10]:
            if sm.match_level.value == "MATCHED":
                strengths.append(sm.skill)
            elif sm.match_level.value == "MISSING":
                gaps.append(sm.skill)
        
        return LLMEvaluation(
            technical_fit=technical_fit,
            experience_fit=experience_fit,
            project_fit=project_fit,
            strengths=strengths[:5],
            gaps=gaps[:5],
            recommendation=recommendation,
            reasoning="Evaluation based on deterministic scoring due to LLM unavailability."
        )
    
    def _validate_evaluation(
        self,
        evaluation: LLMEvaluation,
        component_scores: ComponentScores
    ) -> LLMEvaluation:
        """
        Validate LLM evaluation and adjust if unreasonable.
        
        Ensures LLM scores are within reasonable range of deterministic scores.
        """
        # Check if LLM scores are wildly different from component scores
        technical_ref = component_scores.required_skill_score
        experience_ref = component_scores.experience_score
        project_ref = component_scores.project_score
        
        # Allow ±30 points deviation
        tolerance = 30.0
        
        if abs(evaluation.technical_fit - technical_ref) > tolerance:
            logger.warning(
                f"LLM technical_fit ({evaluation.technical_fit:.1f}) differs significantly "
                f"from deterministic ({technical_ref:.1f}). Adjusting."
            )
            # Blend: 70% LLM, 30% deterministic
            evaluation.technical_fit = evaluation.technical_fit * 0.7 + technical_ref * 0.3
        
        if abs(evaluation.experience_fit - experience_ref) > tolerance:
            evaluation.experience_fit = evaluation.experience_fit * 0.7 + experience_ref * 0.3
        
        if abs(evaluation.project_fit - project_ref) > tolerance:
            evaluation.project_fit = evaluation.project_fit * 0.7 + project_ref * 0.3
        
        # Ensure scores are in valid range
        evaluation.technical_fit = max(0.0, min(100.0, evaluation.technical_fit))
        evaluation.experience_fit = max(0.0, min(100.0, evaluation.experience_fit))
        evaluation.project_fit = max(0.0, min(100.0, evaluation.project_fit))
        
        return evaluation
    
    def compute_llm_composite_score(self, evaluation: LLMEvaluation) -> float:
        """
        Compute composite LLM score (0-100) from evaluation components.
        
        Args:
            evaluation: LLM evaluation
        
        Returns:
            Composite score
        """
        # Weighted average
        score = (
            evaluation.technical_fit * 0.5 +
            evaluation.experience_fit * 0.3 +
            evaluation.project_fit * 0.2
        )
        
        return max(0.0, min(100.0, score))
