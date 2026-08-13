"""
Explanation Agent - Generates human-readable explanations for rankings.
"""

import logging
from typing import List, Dict

from app.models.schemas import (
    CandidateScore,
    ComponentScores,
    SkillMatch,
    SkillMatchLevel,
    RecommendationType,
    Evidence
)

logger = logging.getLogger(__name__)


class ExplanationAgent:
    """
    Agent for generating explainable AI outputs.
    
    Generates human-readable explanations for:
    - Why a candidate was ranked at their position
    - Strengths and weaknesses
    - Evidence supporting the evaluation
    """
    
    def __init__(self):
        logger.info("Initialized ExplanationAgent")
    
    def generate_explanation(
        self,
        candidate_score: CandidateScore,
        candidate_name: str = "Candidate"
    ) -> str:
        """
        Generate comprehensive explanation for candidate score.
        
        Args:
            candidate_score: CandidateScore object
            candidate_name: Candidate name (optional)
        
        Returns:
            Human-readable explanation
        """
        parts = []
        
        # Header
        parts.append(f"=== {candidate_name} - Rank #{candidate_score.rank} ===\n")
        
        # Overall assessment
        parts.append(self._generate_overall_assessment(candidate_score))
        
        # Score breakdown
        parts.append(self._generate_score_breakdown(candidate_score.component_scores))
        
        # Strengths
        if candidate_score.strengths:
            parts.append(self._generate_strengths_section(candidate_score.strengths))
        
        # Gaps
        if candidate_score.gaps:
            parts.append(self._generate_gaps_section(candidate_score.gaps))
        
        # Skill matching details
        parts.append(self._generate_skill_details(candidate_score.skill_matches))
        
        # Recommendation
        parts.append(self._generate_recommendation_section(
            candidate_score.recommendation,
            candidate_score.overall_score,
            candidate_score.confidence
        ))
        
        return "\n".join(parts)
    
    def generate_comparison_explanation(
        self,
        candidate_a: CandidateScore,
        candidate_b: CandidateScore,
        name_a: str = "Candidate A",
        name_b: str = "Candidate B"
    ) -> str:
        """
        Generate explanation comparing two candidates.
        
        Args:
            candidate_a: First candidate
            candidate_b: Second candidate
            name_a: First candidate name
            name_b: Second candidate name
        
        Returns:
            Comparison explanation
        """
        parts = []
        
        parts.append(f"=== Comparison: {name_a} vs {name_b} ===\n")
        
        # Score comparison
        parts.append(f"Overall Scores:")
        parts.append(f"  {name_a}: {candidate_a.overall_score:.1f}/100 (Rank #{candidate_a.rank})")
        parts.append(f"  {name_b}: {candidate_b.overall_score:.1f}/100 (Rank #{candidate_b.rank})")
        
        score_diff = candidate_a.overall_score - candidate_b.overall_score
        if abs(score_diff) < 5:
            parts.append(f"  → Very close scores (difference: {abs(score_diff):.1f} points)\n")
        else:
            winner = name_a if score_diff > 0 else name_b
            parts.append(f"  → {winner} scores {abs(score_diff):.1f} points higher\n")
        
        # Component comparison
        parts.append("Component Score Comparison:")
        components = [
            ("Required Skills", "required_skill_score"),
            ("Semantic Fit", "semantic_score"),
            ("Experience", "experience_score"),
            ("Projects", "project_score"),
            ("Education", "education_score")
        ]
        
        for label, attr in components:
            score_a = getattr(candidate_a.component_scores, attr)
            score_b = getattr(candidate_b.component_scores, attr)
            diff = score_a - score_b
            
            if abs(diff) > 10:
                winner = name_a if diff > 0 else name_b
                parts.append(f"  {label}: {winner} stronger ({abs(diff):.1f} points)")
        
        parts.append("")
        
        # Skill comparison
        matched_a = sum(1 for sm in candidate_a.skill_matches if sm.match_level == SkillMatchLevel.MATCHED)
        matched_b = sum(1 for sm in candidate_b.skill_matches if sm.match_level == SkillMatchLevel.MATCHED)
        
        parts.append("Skill Match Summary:")
        parts.append(f"  {name_a}: {matched_a} matched skills")
        parts.append(f"  {name_b}: {matched_b} matched skills")
        
        if matched_a > matched_b:
            parts.append(f"  → {name_a} matches {matched_a - matched_b} more required skills\n")
        elif matched_b > matched_a:
            parts.append(f"  → {name_b} matches {matched_b - matched_a} more required skills\n")
        else:
            parts.append(f"  → Equal skill match coverage\n")
        
        # Key differentiators
        parts.append("Key Differentiators:")
        
        # Find unique strengths
        strengths_a_only = set(candidate_a.strengths) - set(candidate_b.strengths)
        strengths_b_only = set(candidate_b.strengths) - set(candidate_a.strengths)
        
        if strengths_a_only:
            parts.append(f"  {name_a} unique strengths: {', '.join(list(strengths_a_only)[:2])}")
        if strengths_b_only:
            parts.append(f"  {name_b} unique strengths: {', '.join(list(strengths_b_only)[:2])}")
        
        return "\n".join(parts)
    
    def _generate_overall_assessment(self, candidate_score: CandidateScore) -> str:
        """Generate overall assessment summary"""
        lines = []
        
        lines.append(f"Overall Score: {candidate_score.overall_score:.1f}/100")
        lines.append(f"Confidence: {candidate_score.confidence * 100:.0f}%")
        lines.append(f"Recommendation: {candidate_score.recommendation}\n")
        
        # Quick summary
        matched = sum(1 for sm in candidate_score.skill_matches if sm.match_level == SkillMatchLevel.MATCHED)
        missing = sum(1 for sm in candidate_score.skill_matches if sm.match_level == SkillMatchLevel.MISSING)
        
        lines.append(f"Quick Summary: Matches {matched} required skills, missing {missing}.\n")
        
        return "\n".join(lines)
    
    def _generate_score_breakdown(self, scores: ComponentScores) -> str:
        """Generate score breakdown"""
        lines = ["Score Breakdown:"]
        
        components = [
            ("Required Skills", scores.required_skill_score, 25),
            ("Semantic Fit", scores.semantic_score, 25),
            ("Experience", scores.experience_score, 15),
            ("Projects", scores.project_score, 10),
            ("Education", scores.education_score, 5),
            ("Preferred Skills", scores.preferred_skill_score, 5),
            ("LLM Evaluation", scores.llm_score, 10),
            ("Confidence", scores.confidence_score, 5)
        ]
        
        for name, score, weight in components:
            # Visual bar
            bar_length = int(score / 10)
            bar = "█" * bar_length + "░" * (10 - bar_length)
            lines.append(f"  {name:.<20} {score:>5.1f}/100 {bar} (weight: {weight}%)")
        
        lines.append("")
        return "\n".join(lines)
    
    def _generate_strengths_section(self, strengths: List[str]) -> str:
        """Generate strengths section"""
        lines = ["Key Strengths:"]
        for i, strength in enumerate(strengths, 1):
            lines.append(f"  ✓ {strength}")
        lines.append("")
        return "\n".join(lines)
    
    def _generate_gaps_section(self, gaps: List[str]) -> str:
        """Generate gaps section"""
        lines = ["Areas of Concern:"]
        for i, gap in enumerate(gaps, 1):
            lines.append(f"  ✗ {gap}")
        lines.append("")
        return "\n".join(lines)
    
    def _generate_skill_details(self, skill_matches: List[SkillMatch]) -> str:
        """Generate detailed skill matching"""
        lines = ["Skill Matching Details:"]
        
        # Group by match level
        matched = [sm for sm in skill_matches if sm.match_level == SkillMatchLevel.MATCHED]
        partial = [sm for sm in skill_matches if sm.match_level == SkillMatchLevel.PARTIAL]
        missing = [sm for sm in skill_matches if sm.match_level == SkillMatchLevel.MISSING]
        
        if matched:
            lines.append(f"  Matched ({len(matched)}): " + ", ".join([sm.skill for sm in matched[:8]]))
        
        if partial:
            lines.append(f"  Partial ({len(partial)}): " + ", ".join([sm.skill for sm in partial[:5]]))
        
        if missing:
            lines.append(f"  Missing ({len(missing)}): " + ", ".join([sm.skill for sm in missing[:5]]))
        
        lines.append("")
        return "\n".join(lines)
    
    def _generate_recommendation_section(
        self,
        recommendation: RecommendationType,
        overall_score: float,
        confidence: float
    ) -> str:
        """Generate recommendation section"""
        lines = ["Final Recommendation:"]
        
        if recommendation == RecommendationType.STRONG_SHORTLIST:
            lines.append("  🌟 STRONG SHORTLIST - Excellent candidate, proceed to interview")
            lines.append(f"     High score ({overall_score:.1f}) with strong confidence ({confidence*100:.0f}%)")
        
        elif recommendation == RecommendationType.SHORTLIST:
            lines.append("  ✓ SHORTLIST - Good candidate, worth considering")
            lines.append(f"     Solid score ({overall_score:.1f}) meets most requirements")
        
        elif recommendation == RecommendationType.MAYBE:
            lines.append("  ? MAYBE - Borderline candidate, review carefully")
            lines.append(f"     Moderate score ({overall_score:.1f}) with some gaps")
        
        else:
            lines.append("  ✗ REJECT - Does not meet requirements")
            lines.append(f"     Low score ({overall_score:.1f}) with significant gaps")
        
        return "\n".join(lines)
    
    def generate_evidence_report(
        self,
        evidence_map: Dict[str, List[Evidence]],
        max_items: int = 10
    ) -> str:
        """
        Generate evidence report showing supporting evidence for claims.
        
        Args:
            evidence_map: Evidence mapping
            max_items: Maximum items to include
        
        Returns:
            Evidence report
        """
        if not evidence_map:
            return "No evidence available."
        
        lines = ["Evidence Supporting Evaluation:\n"]
        
        # Sort by evidence quality
        sorted_items = sorted(
            evidence_map.items(),
            key=lambda x: max(e.confidence for e in x[1]) if x[1] else 0,
            reverse=True
        )[:max_items]
        
        for requirement, evidence_list in sorted_items:
            if evidence_list:
                best = max(evidence_list, key=lambda e: e.confidence)
                lines.append(f"Requirement: {requirement}")
                lines.append(f"  Evidence: \"{best.text[:200]}...\"")
                lines.append(f"  Source: {best.source} | Confidence: {best.confidence:.2f}")
                lines.append("")
        
        return "\n".join(lines)
