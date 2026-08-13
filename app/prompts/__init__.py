"""
Prompts package - LLM prompts for agents
"""

from app.prompts.job_prompts import (
    JOB_REQUIREMENT_SYSTEM_PROMPT,
    get_job_requirement_prompt
)

from app.prompts.resume_prompts import (
    RESUME_ANALYSIS_SYSTEM_PROMPT,
    get_resume_analysis_prompt
)

from app.prompts.evaluation_prompts import (
    LLM_EVALUATION_SYSTEM_PROMPT,
    get_evaluation_prompt
)

__all__ = [
    "JOB_REQUIREMENT_SYSTEM_PROMPT",
    "get_job_requirement_prompt",
    "RESUME_ANALYSIS_SYSTEM_PROMPT",
    "get_resume_analysis_prompt",
    "LLM_EVALUATION_SYSTEM_PROMPT",
    "get_evaluation_prompt",
]
