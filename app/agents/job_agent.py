"""
Job Requirement Agent - Extracts structured requirements from job descriptions.
"""

import logging
from typing import Optional

from app.models.schemas import JobRequirements
from app.services.llm import LLMService
from app.prompts.job_prompts import (
    JOB_REQUIREMENT_SYSTEM_PROMPT,
    get_job_requirement_prompt
)

logger = logging.getLogger(__name__)


class JobRequirementAgent:
    """
    Agent for analyzing job descriptions and extracting structured requirements.
    
    This agent uses LLM to parse job descriptions and identify:
    - Required vs preferred skills
    - Experience requirements
    - Technologies
    - Education requirements
    - Domain/industry
    """
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        logger.info("Initialized JobRequirementAgent")
    
    def analyze(self, job_description: str) -> JobRequirements:
        """
        Analyze job description and extract structured requirements.
        
        Args:
            job_description: Raw job description text
        
        Returns:
            JobRequirements object with structured data
        
        Raises:
            ValueError: If extraction fails
        """
        logger.info("Analyzing job description")
        
        # Validate input
        if not job_description or len(job_description.strip()) < 50:
            raise ValueError("Job description too short or empty")
        
        # Generate prompts
        system_prompt = JOB_REQUIREMENT_SYSTEM_PROMPT
        user_prompt = get_job_requirement_prompt(job_description)
        
        try:
            # Call LLM with structured output
            requirements = self.llm_service.generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                response_model=JobRequirements,
                temperature=0.1
            )
            
            # Post-process and validate
            requirements = self._post_process(requirements)
            
            logger.info(f"Extracted requirements for job: {requirements.job_title}")
            logger.info(f"Required skills: {len(requirements.required_skills)}, "
                       f"Preferred skills: {len(requirements.preferred_skills)}")
            
            return requirements
            
        except Exception as e:
            logger.error(f"Failed to analyze job description: {e}")
            raise ValueError(f"Job description analysis failed: {e}")
    
    def _post_process(self, requirements: JobRequirements) -> JobRequirements:
        """
        Post-process and validate extracted requirements.
        
        Args:
            requirements: Raw extracted requirements
        
        Returns:
            Cleaned and validated requirements
        """
        # Deduplicate skills (case-insensitive)
        requirements.required_skills = self._deduplicate_list(requirements.required_skills)
        requirements.preferred_skills = self._deduplicate_list(requirements.preferred_skills)
        requirements.soft_skills = self._deduplicate_list(requirements.soft_skills)
        requirements.technologies = self._deduplicate_list(requirements.technologies)
        
        # Remove required skills from preferred skills (no overlap)
        required_lower = {s.lower() for s in requirements.required_skills}
        requirements.preferred_skills = [
            s for s in requirements.preferred_skills
            if s.lower() not in required_lower
        ]
        
        # Ensure minimum_experience_years is non-negative
        if requirements.minimum_experience_years < 0:
            requirements.minimum_experience_years = 0.0
        
        # If must_have not specified, use required_skills
        if not requirements.must_have_requirements and requirements.required_skills:
            requirements.must_have_requirements = requirements.required_skills[:5]  # Top 5
        
        # If nice_to_have not specified, use preferred_skills
        if not requirements.nice_to_have_requirements and requirements.preferred_skills:
            requirements.nice_to_have_requirements = requirements.preferred_skills[:5]
        
        return requirements
    
    def _deduplicate_list(self, items: list) -> list:
        """Deduplicate list while preserving order (case-insensitive)"""
        seen = set()
        result = []
        
        for item in items:
            item_lower = item.lower().strip()
            if item_lower and item_lower not in seen:
                seen.add(item_lower)
                result.append(item.strip())
        
        return result
    
    def extract_key_requirements(self, requirements: JobRequirements) -> list[str]:
        """
        Extract key searchable requirements for RAG.
        
        Args:
            requirements: Job requirements
        
        Returns:
            List of key requirement strings
        """
        key_reqs = []
        
        # Add required skills
        key_reqs.extend(requirements.required_skills)
        
        # Add technologies
        key_reqs.extend(requirements.technologies[:10])  # Top 10
        
        # Add experience requirement
        if requirements.minimum_experience_years > 0:
            key_reqs.append(f"{requirements.minimum_experience_years} years experience")
        
        # Add domain
        if requirements.domain:
            key_reqs.append(f"{requirements.domain} domain")
        
        # Add education if specific
        if requirements.education_requirements:
            key_reqs.extend(requirements.education_requirements[:2])
        
        return key_reqs
