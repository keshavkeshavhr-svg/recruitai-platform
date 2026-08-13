"""
Resume Analysis Agent - Extracts structured information from resumes.
"""

import logging
import uuid
from typing import Optional

from app.models.schemas import CandidateProfile
from app.services.llm import LLMService
from app.prompts.resume_prompts import (
    RESUME_ANALYSIS_SYSTEM_PROMPT,
    get_resume_analysis_prompt
)

logger = logging.getLogger(__name__)


class ResumeAnalysisAgent:
    """
    Agent for analyzing resumes and extracting structured candidate profiles.
    
    This agent uses LLM to parse resumes and extract:
    - Skills and technologies
    - Work experience
    - Projects
    - Education
    - Certifications
    - Contact information
    """
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        logger.info("Initialized ResumeAnalysisAgent")
    
    def analyze(
        self,
        resume_text: str,
        filename: str,
        candidate_id: Optional[str] = None
    ) -> CandidateProfile:
        """
        Analyze resume and extract structured profile.
        
        Args:
            resume_text: Full resume text
            filename: Original filename
            candidate_id: Optional candidate ID (generated if not provided)
        
        Returns:
            CandidateProfile object with structured data
        
        Raises:
            ValueError: If extraction fails
        """
        logger.info(f"Analyzing resume: {filename}")
        
        # Validate input
        if not resume_text or len(resume_text.strip()) < 100:
            raise ValueError("Resume text too short or empty")
        
        # Generate candidate ID if not provided
        if not candidate_id:
            candidate_id = str(uuid.uuid4())
        
        # Generate prompts
        system_prompt = RESUME_ANALYSIS_SYSTEM_PROMPT
        user_prompt = get_resume_analysis_prompt(resume_text, filename)
        
        try:
            # Call LLM with structured output
            # Note: We build the profile manually since LLM won't have candidate_id
            profile_dict = self._extract_with_llm(system_prompt, user_prompt)
            
            # Build complete profile
            profile = CandidateProfile(
                candidate_id=candidate_id,
                filename=filename,
                resume_text=resume_text,
                **profile_dict
            )
            
            # Post-process and validate
            profile = self._post_process(profile)
            
            logger.info(f"Extracted profile for candidate: {candidate_id}")
            logger.info(f"Skills: {len(profile.skills)}, "
                       f"Experience: {profile.total_experience_years} years, "
                       f"Projects: {len(profile.projects)}")
            
            return profile
            
        except Exception as e:
            logger.error(f"Failed to analyze resume {filename}: {e}")
            raise ValueError(f"Resume analysis failed: {e}")
    
    def _extract_with_llm(self, system_prompt: str, user_prompt: str) -> dict:
        """Extract profile data using LLM"""
        
        # We can't use CandidateProfile directly because it requires candidate_id and resume_text
        # So we define a temporary model or use dict extraction
        
        response = self.llm_service.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_mode=True,
            temperature=0.1
        )
        
        import json
        profile_data = json.loads(response)
        
        return profile_data
    
    def _post_process(self, profile: CandidateProfile) -> CandidateProfile:
        """
        Post-process and validate extracted profile.
        
        Args:
            profile: Raw extracted profile
        
        Returns:
            Cleaned and validated profile
        """
        # Deduplicate skills
        profile.skills = self._deduplicate_list(profile.skills)
        profile.technologies = self._deduplicate_list(profile.technologies)
        profile.certifications = self._deduplicate_list(profile.certifications)
        
        # Validate total experience
        if profile.total_experience_years < 0:
            profile.total_experience_years = 0.0
        
        # If total experience not calculated, estimate from experience entries
        if profile.total_experience_years == 0 and profile.experience:
            total = sum(exp.years or 0 for exp in profile.experience if exp.years)
            profile.total_experience_years = total
        
        # Extract technologies from experience and projects if not already present
        exp_technologies = set()
        for exp in profile.experience:
            exp_technologies.update(exp.technologies)
        
        for proj in profile.projects:
            exp_technologies.update(proj.technologies)
        
        # Merge with existing technologies
        all_technologies = set(profile.technologies) | exp_technologies
        profile.technologies = list(all_technologies)
        
        # Deduplicate again
        profile.technologies = self._deduplicate_list(profile.technologies)
        
        return profile
    
    def _deduplicate_list(self, items: list) -> list:
        """Deduplicate list while preserving order (case-insensitive)"""
        seen = set()
        result = []
        
        for item in items:
            if not isinstance(item, str):
                continue
            
            item_lower = item.lower().strip()
            if item_lower and item_lower not in seen:
                seen.add(item_lower)
                result.append(item.strip())
        
        return result
    
    def extract_searchable_content(self, profile: CandidateProfile) -> dict:
        """
        Extract searchable content sections for embedding.
        
        Returns:
            Dictionary with section names and content
        """
        sections = {}
        
        # Summary
        if profile.summary:
            sections['summary'] = profile.summary
        
        # Skills
        if profile.skills:
            sections['skills'] = "Skills: " + ", ".join(profile.skills)
        
        # Experience
        if profile.experience:
            exp_texts = []
            for exp in profile.experience:
                exp_text = f"{exp.title or 'Role'} at {exp.company or 'Company'}"
                if exp.technologies:
                    exp_text += f" - Technologies: {', '.join(exp.technologies)}"
                exp_text += f" - {exp.description}"
                exp_texts.append(exp_text)
            sections['experience'] = "\n\n".join(exp_texts)
        
        # Projects
        if profile.projects:
            proj_texts = []
            for proj in profile.projects:
                proj_text = f"Project: {proj.name}"
                if proj.technologies:
                    proj_text += f" - Technologies: {', '.join(proj.technologies)}"
                proj_text += f" - {proj.description}"
                proj_texts.append(proj_text)
            sections['projects'] = "\n\n".join(proj_texts)
        
        # Education
        if profile.education:
            edu_texts = []
            for edu in profile.education:
                edu_text = f"{edu.degree}"
                if edu.institution:
                    edu_text += f" from {edu.institution}"
                if edu.field:
                    edu_text += f" in {edu.field}"
                edu_texts.append(edu_text)
            sections['education'] = "\n".join(edu_texts)
        
        # Certifications
        if profile.certifications:
            sections['certifications'] = "Certifications: " + ", ".join(profile.certifications)
        
        return sections
