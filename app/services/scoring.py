"""
Hybrid Scoring Engine - Combines deterministic and semantic scoring.
"""

import logging
from typing import List, Dict, Tuple
import numpy as np

from app.models.schemas import (
    JobRequirements,
    CandidateProfile,
    Evidence,
    SkillMatch,
    SkillMatchLevel,
    ComponentScores,
    ScoringWeights
)
from app.services.embeddings import EmbeddingService
from app.config import Settings

logger = logging.getLogger(__name__)


class ScoringEngine:
    """
    Hybrid scoring engine combining multiple scoring methods:
    1. Required skill matching (deterministic)
    2. Semantic similarity (embedding-based)
    3. Experience relevance (rule-based + semantic)
    4. Project relevance (semantic)
    5. Education matching (rule-based)
    6. Preferred skill matching (deterministic)
    7. Confidence scoring (metadata-based)
    
    LLM evaluation is handled separately and combined later.
    """
    
    def __init__(self, embedding_service: EmbeddingService, settings: Settings):
        self.embedding_service = embedding_service
        self.settings = settings
        
        # Default weights from settings
        self.weights = ScoringWeights(
            required_skill_match=settings.WEIGHT_REQUIRED_SKILLS,
            semantic_similarity=settings.WEIGHT_SEMANTIC,
            experience_relevance=settings.WEIGHT_EXPERIENCE,
            project_relevance=settings.WEIGHT_PROJECTS,
            education=settings.WEIGHT_EDUCATION,
            preferred_skills=settings.WEIGHT_PREFERRED_SKILLS,
            llm_evaluation=settings.WEIGHT_LLM,
            confidence_factor=settings.WEIGHT_CONFIDENCE
        )
        
        logger.info("Initialized ScoringEngine")
    
    def compute_component_scores(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile,
        skill_matches: List[SkillMatch],
        evidence_map: Dict[str, List[Evidence]]
    ) -> ComponentScores:
        """
        Compute all component scores.
        
        Args:
            requirements: Job requirements
            profile: Candidate profile
            skill_matches: Skill matching results
            evidence_map: Evidence mapping
        
        Returns:
            ComponentScores object
        """
        logger.info(f"Computing component scores for candidate {profile.candidate_id}")
        
        # 1. Required skill match score
        required_score = self._compute_required_skill_score(
            requirements.required_skills,
            skill_matches
        )
        
        # 2. Semantic similarity score
        semantic_score = self._compute_semantic_score(
            requirements,
            profile
        )
        
        # 3. Experience relevance score
        experience_score = self._compute_experience_score(
            requirements,
            profile
        )
        
        # 4. Project relevance score
        project_score = self._compute_project_score(
            requirements,
            profile
        )
        
        # 5. Education score
        education_score = self._compute_education_score(
            requirements,
            profile
        )
        
        # 6. Preferred skill score
        preferred_score = self._compute_preferred_skill_score(
            requirements.preferred_skills,
            skill_matches
        )
        
        # 7. Confidence score
        confidence_score = self._compute_confidence_score(
            evidence_map,
            requirements,
            profile
        )
        
        # LLM score will be added later (set to 0 for now)
        llm_score = 0.0
        
        scores = ComponentScores(
            required_skill_score=required_score,
            semantic_score=semantic_score,
            experience_score=experience_score,
            project_score=project_score,
            education_score=education_score,
            preferred_skill_score=preferred_score,
            llm_score=llm_score,
            confidence_score=confidence_score
        )
        
        logger.info(f"Component scores computed: required={required_score:.1f}, "
                   f"semantic={semantic_score:.1f}, experience={experience_score:.1f}")
        
        return scores
    
    def compute_overall_score(
        self,
        component_scores: ComponentScores,
        weights: ScoringWeights = None
    ) -> float:
        """
        Compute weighted overall score.
        
        Args:
            component_scores: Component scores
            weights: Optional custom weights (defaults to engine weights)
        
        Returns:
            Overall score (0-100)
        """
        if weights is None:
            weights = self.weights
        
        overall = (
            component_scores.required_skill_score * weights.required_skill_match +
            component_scores.semantic_score * weights.semantic_similarity +
            component_scores.experience_score * weights.experience_relevance +
            component_scores.project_score * weights.project_relevance +
            component_scores.education_score * weights.education +
            component_scores.preferred_skill_score * weights.preferred_skills +
            component_scores.llm_score * weights.llm_evaluation +
            component_scores.confidence_score * weights.confidence_factor
        )
        
        # Ensure in range [0, 100]
        overall = max(0.0, min(100.0, overall))
        
        return overall
    
    def match_skills(
        self,
        required_skills: List[str],
        candidate_skills: List[str],
        evidence_map: Dict[str, List[Evidence]]
    ) -> List[SkillMatch]:
        """
        Match required skills against candidate skills.
        
        Args:
            required_skills: Required skills from job
            candidate_skills: Candidate's skills
            evidence_map: Evidence for skills
        
        Returns:
            List of SkillMatch objects
        """
        logger.info(f"Matching {len(required_skills)} required skills")
        
        matches = []
        
        # Normalize for comparison
        candidate_skills_lower = {s.lower(): s for s in candidate_skills}
        
        for req_skill in required_skills:
            req_skill_lower = req_skill.lower()
            
            # Direct match
            if req_skill_lower in candidate_skills_lower:
                match_level = SkillMatchLevel.MATCHED
                similarity = 1.0
                evidence = evidence_map.get(req_skill, [])
            
            # Partial match using similarity
            else:
                # Compute similarity with all candidate skills
                best_similarity = 0.0
                best_match = None
                
                if candidate_skills:
                    req_embedding = self.embedding_service.encode(req_skill)
                    cand_embeddings = self.embedding_service.encode(candidate_skills)
                    
                    similarities = np.dot(cand_embeddings, req_embedding)
                    best_idx = np.argmax(similarities)
                    best_similarity = float(similarities[best_idx])
                    best_match = candidate_skills[best_idx]
                
                # Check evidence
                evidence = evidence_map.get(req_skill, [])
                evidence_score = max([e.confidence for e in evidence], default=0.0)
                
                # Combine similarity and evidence
                combined_score = max(best_similarity, evidence_score)
                
                if combined_score >= 0.7:
                    match_level = SkillMatchLevel.MATCHED
                    similarity = combined_score
                elif combined_score >= 0.4:
                    match_level = SkillMatchLevel.PARTIAL
                    similarity = combined_score
                else:
                    match_level = SkillMatchLevel.MISSING
                    similarity = combined_score
                    evidence = []
            
            match = SkillMatch(
                skill=req_skill,
                match_level=match_level,
                evidence=evidence[:3],  # Top 3 evidence
                similarity_score=similarity
            )
            matches.append(match)
        
        # Log summary
        matched = sum(1 for m in matches if m.match_level == SkillMatchLevel.MATCHED)
        partial = sum(1 for m in matches if m.match_level == SkillMatchLevel.PARTIAL)
        missing = sum(1 for m in matches if m.match_level == SkillMatchLevel.MISSING)
        
        logger.info(f"Skill matching: {matched} matched, {partial} partial, {missing} missing")
        
        return matches
    
    def _compute_required_skill_score(
        self,
        required_skills: List[str],
        skill_matches: List[SkillMatch]
    ) -> float:
        """Compute required skill match score (0-100)"""
        if not required_skills:
            return 100.0
        
        # Weight: MATCHED=1.0, PARTIAL=0.5, MISSING=0.0
        score = 0.0
        for match in skill_matches:
            if match.skill in required_skills:
                if match.match_level == SkillMatchLevel.MATCHED:
                    score += 1.0
                elif match.match_level == SkillMatchLevel.PARTIAL:
                    score += 0.5
        
        return (score / len(required_skills)) * 100.0
    
    def _compute_semantic_score(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile
    ) -> float:
        """Compute semantic similarity score (0-100)"""
        # Create job text
        job_text = f"{requirements.job_title}. "
        job_text += "Required skills: " + ", ".join(requirements.required_skills) + ". "
        job_text += "Technologies: " + ", ".join(requirements.technologies) + ". "
        job_text += " ".join(requirements.responsibilities[:3])
        
        # Create candidate text
        cand_text = ""
        if profile.summary:
            cand_text += profile.summary + " "
        cand_text += "Skills: " + ", ".join(profile.skills) + ". "
        cand_text += "Technologies: " + ", ".join(profile.technologies)
        
        # Compute embeddings
        job_emb = self.embedding_service.encode(job_text)
        cand_emb = self.embedding_service.encode(cand_text)
        
        # Cosine similarity
        similarity = self.embedding_service.compute_similarity(job_emb, cand_emb)
        
        return similarity * 100.0
    
    def _compute_experience_score(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile
    ) -> float:
        """Compute experience relevance score (0-100)"""
        score = 0.0
        
        # Years of experience match
        min_years = requirements.minimum_experience_years
        candidate_years = profile.total_experience_years
        
        if min_years == 0:
            years_score = 100.0
        elif candidate_years >= min_years:
            # Full score if meets requirement, bonus for extra experience
            years_score = min(100.0, 100.0 + (candidate_years - min_years) * 2)
        else:
            # Partial score if below requirement
            years_score = (candidate_years / min_years) * 70.0
        
        score += years_score * 0.5  # 50% weight
        
        # Technology overlap in experience
        req_tech = set(t.lower() for t in requirements.technologies)
        exp_tech = set()
        for exp in profile.experience:
            exp_tech.update(t.lower() for t in exp.technologies)
        
        if req_tech:
            tech_overlap = len(req_tech & exp_tech) / len(req_tech)
            score += tech_overlap * 100.0 * 0.5  # 50% weight
        else:
            score += 50.0  # No specific tech required
        
        return min(100.0, score)
    
    def _compute_project_score(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile
    ) -> float:
        """Compute project relevance score (0-100)"""
        if not profile.projects:
            return 50.0  # Neutral if no projects
        
        req_tech = set(t.lower() for t in requirements.technologies)
        req_skills = set(s.lower() for s in requirements.required_skills)
        req_all = req_tech | req_skills
        
        if not req_all:
            return 80.0  # No specific requirements
        
        # Check technology overlap in projects
        max_overlap = 0.0
        for project in profile.projects:
            proj_tech = set(t.lower() for t in project.technologies)
            if proj_tech:
                overlap = len(req_all & proj_tech) / len(req_all)
                max_overlap = max(max_overlap, overlap)
        
        return max_overlap * 100.0
    
    def _compute_education_score(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile
    ) -> float:
        """Compute education match score (0-100)"""
        if not requirements.education_requirements:
            return 100.0  # No specific requirement
        
        if not profile.education:
            return 30.0  # Penalty if no education info
        
        # Check for degree matches (fuzzy)
        req_edu_lower = [e.lower() for e in requirements.education_requirements]
        
        for edu in profile.education:
            edu_str = f"{edu.degree} {edu.field or ''}".lower()
            
            for req_edu in req_edu_lower:
                # Check if requirement is in education
                if any(word in edu_str for word in req_edu.split() if len(word) > 3):
                    return 100.0
        
        # Partial score if has any degree
        return 60.0
    
    def _compute_preferred_skill_score(
        self,
        preferred_skills: List[str],
        skill_matches: List[SkillMatch]
    ) -> float:
        """Compute preferred skill match score (0-100)"""
        if not preferred_skills:
            return 100.0
        
        score = 0.0
        for match in skill_matches:
            if match.skill in preferred_skills:
                if match.match_level == SkillMatchLevel.MATCHED:
                    score += 1.0
                elif match.match_level == SkillMatchLevel.PARTIAL:
                    score += 0.3
        
        return min(100.0, (score / len(preferred_skills)) * 100.0)
    
    def _compute_confidence_score(
        self,
        evidence_map: Dict[str, List[Evidence]],
        requirements: JobRequirements,
        profile: CandidateProfile
    ) -> float:
        """Compute confidence in scoring (0-100)"""
        confidence = 100.0
        
        # Penalty for missing evidence
        if requirements.required_skills:
            evidence_coverage = sum(
                1 for skill in requirements.required_skills
                if skill in evidence_map and evidence_map[skill]
            ) / len(requirements.required_skills)
            
            confidence *= evidence_coverage
        
        # Penalty for missing profile sections
        penalties = 0
        if not profile.skills:
            penalties += 10
        if not profile.experience:
            penalties += 15
        if profile.total_experience_years == 0:
            penalties += 10
        
        confidence -= penalties
        
        # Average evidence quality
        if evidence_map:
            all_confidences = [
                e.confidence
                for evidence_list in evidence_map.values()
                for e in evidence_list
            ]
            if all_confidences:
                avg_evidence_quality = sum(all_confidences) / len(all_confidences)
                confidence *= avg_evidence_quality
        
        return max(30.0, min(100.0, confidence))


def get_scoring_engine(embedding_service: EmbeddingService, settings: Settings) -> ScoringEngine:
    """Create scoring engine instance"""
    return ScoringEngine(embedding_service, settings)
