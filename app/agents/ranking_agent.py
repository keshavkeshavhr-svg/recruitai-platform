"""
Ranking Agent - Ranks candidates and generates final recommendations.
"""

import logging
from typing import List
from collections import defaultdict

from app.models.schemas import (
    CandidateScore,
    ComponentScores,
    RecommendationType,
    SkillMatch,
    SkillMatchLevel
)
from app.config import Settings

logger = logging.getLogger(__name__)


class RankingAgent:
    """
    Agent for ranking candidates and determining recommendations.
    
    Ranks candidates based on overall scores and applies recommendation logic.
    """
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.strong_threshold = settings.SCORE_STRONG_SHORTLIST
        self.shortlist_threshold = settings.SCORE_SHORTLIST
        self.maybe_threshold = settings.SCORE_MAYBE
        
        logger.info("Initialized RankingAgent")
    
    def rank_candidates(
        self,
        candidate_scores: List[CandidateScore]
    ) -> List[CandidateScore]:
        """
        Rank candidates by overall score.
        
        Args:
            candidate_scores: List of CandidateScore objects
        
        Returns:
            Sorted list with ranks assigned
        """
        logger.info(f"Ranking {len(candidate_scores)} candidates")
        
        # Sort by overall score (descending)
        sorted_candidates = sorted(
            candidate_scores,
            key=lambda x: (x.overall_score, x.confidence),  # Tie-breaker: confidence
            reverse=True
        )
        
        # Assign ranks
        for rank, candidate in enumerate(sorted_candidates, start=1):
            candidate.rank = rank
        
        logger.info(f"Ranking complete. Top score: {sorted_candidates[0].overall_score:.2f}")
        
        return sorted_candidates
    
    def determine_recommendation(
        self,
        overall_score: float,
        confidence: float,
        skill_matches: List[SkillMatch]
    ) -> RecommendationType:
        """
        Determine recommendation based on score and other factors.
        
        Args:
            overall_score: Overall weighted score
            confidence: Confidence score
            skill_matches: Skill matching results
        
        Returns:
            RecommendationType
        """
        # Count critical skill matches
        matched_count = sum(
            1 for sm in skill_matches 
            if sm.match_level == SkillMatchLevel.MATCHED
        )
        missing_count = sum(
            1 for sm in skill_matches 
            if sm.match_level == SkillMatchLevel.MISSING
        )
        
        # Base recommendation on score
        if overall_score >= self.strong_threshold:
            # High score - but check if confidence is too low
            if confidence < 0.6:
                recommendation = RecommendationType.SHORTLIST  # Downgrade
            else:
                recommendation = RecommendationType.STRONG_SHORTLIST
        
        elif overall_score >= self.shortlist_threshold:
            recommendation = RecommendationType.SHORTLIST
        
        elif overall_score >= self.maybe_threshold:
            recommendation = RecommendationType.MAYBE
        
        else:
            recommendation = RecommendationType.REJECT
        
        # Apply adjustments based on critical skills
        if missing_count > len(skill_matches) * 0.5:  # More than 50% missing
            if recommendation == RecommendationType.STRONG_SHORTLIST:
                recommendation = RecommendationType.SHORTLIST
            elif recommendation == RecommendationType.SHORTLIST:
                recommendation = RecommendationType.MAYBE
        
        return recommendation
    
    def identify_strengths(
        self,
        skill_matches: List[SkillMatch],
        component_scores: ComponentScores
    ) -> List[str]:
        """
        Identify candidate's key strengths.
        
        Args:
            skill_matches: Skill matching results
            component_scores: Component scores
        
        Returns:
            List of strength descriptions
        """
        strengths = []
        
        # Strong skill matches
        matched_skills = [
            sm.skill for sm in skill_matches 
            if sm.match_level == SkillMatchLevel.MATCHED
        ]
        
        if matched_skills:
            if len(matched_skills) >= 5:
                strengths.append(f"Strong match on {len(matched_skills)} required skills: " + 
                               ", ".join(matched_skills[:5]))
            else:
                strengths.append("Matches required skills: " + ", ".join(matched_skills))
        
        # High component scores
        if component_scores.experience_score >= 80:
            strengths.append("Relevant and sufficient experience")
        
        if component_scores.project_score >= 80:
            strengths.append("Relevant project experience")
        
        if component_scores.semantic_score >= 85:
            strengths.append("Excellent overall fit based on profile analysis")
        
        if component_scores.education_score >= 90:
            strengths.append("Meets education requirements")
        
        return strengths[:5]  # Top 5 strengths
    
    def identify_gaps(
        self,
        skill_matches: List[SkillMatch],
        component_scores: ComponentScores
    ) -> List[str]:
        """
        Identify candidate's gaps or weaknesses.
        
        Args:
            skill_matches: Skill matching results
            component_scores: Component scores
        
        Returns:
            List of gap descriptions
        """
        gaps = []
        
        # Missing skills
        missing_skills = [
            sm.skill for sm in skill_matches 
            if sm.match_level == SkillMatchLevel.MISSING
        ]
        
        if missing_skills:
            if len(missing_skills) >= 3:
                gaps.append(f"Missing {len(missing_skills)} required skills including: " + 
                          ", ".join(missing_skills[:3]))
            else:
                gaps.append("Missing skills: " + ", ".join(missing_skills))
        
        # Partial matches
        partial_skills = [
            sm.skill for sm in skill_matches 
            if sm.match_level == SkillMatchLevel.PARTIAL
        ]
        
        if partial_skills and len(partial_skills) >= 2:
            gaps.append("Partial match on: " + ", ".join(partial_skills[:3]))
        
        # Low component scores
        if component_scores.experience_score < 60:
            gaps.append("Limited relevant experience")
        
        if component_scores.project_score < 50:
            gaps.append("Limited relevant project work")
        
        if component_scores.required_skill_score < 60:
            gaps.append("Below threshold on required skills")
        
        return gaps[:5]  # Top 5 gaps
    
    def identify_partial_matches(
        self,
        skill_matches: List[SkillMatch]
    ) -> List[str]:
        """
        Identify partial skill matches.
        
        Args:
            skill_matches: Skill matching results
        
        Returns:
            List of partially matched skills
        """
        partial = [
            sm.skill for sm in skill_matches 
            if sm.match_level == SkillMatchLevel.PARTIAL
        ]
        return partial[:5]  # Top 5
    
    def compute_confidence(
        self,
        component_scores: ComponentScores,
        evidence_coverage: float,
        evidence_quality: float
    ) -> float:
        """
        Compute overall confidence in the candidate evaluation.
        
        Args:
            component_scores: Component scores
            evidence_coverage: Evidence coverage (0-1)
            evidence_quality: Average evidence quality (0-1)
        
        Returns:
            Confidence score (0-1)
        """
        # Base confidence from confidence score component
        base_confidence = component_scores.confidence_score / 100.0
        
        # Adjust based on evidence
        confidence = (
            base_confidence * 0.5 +
            evidence_coverage * 0.3 +
            evidence_quality * 0.2
        )
        
        # Penalty for low required skill score (indicates uncertainty)
        if component_scores.required_skill_score < 50:
            confidence *= 0.8
        
        return max(0.3, min(1.0, confidence))
