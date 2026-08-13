"""
Tests for scoring engine.
"""

import pytest
from unittest.mock import Mock
from app.services.scoring import ScoringEngine
from app.models.schemas import (
    JobRequirements,
    CandidateProfile,
    SkillMatch,
    SkillMatchLevel,
    Evidence,
    ComponentScores,
    ExperienceEntry,
    ProjectEntry,
    EducationEntry
)
from app.config import Settings


@pytest.fixture
def mock_embedding_service():
    """Mock embedding service"""
    service = Mock()
    service.encode.return_value = [0.5] * 384  # Mock embedding
    service.compute_similarity.return_value = 0.85
    return service


@pytest.fixture
def settings():
    """Test settings"""
    return Settings()


@pytest.fixture
def scoring_engine(mock_embedding_service, settings):
    """Create scoring engine"""
    return ScoringEngine(mock_embedding_service, settings)


def test_required_skill_score(scoring_engine):
    """Test required skill scoring"""
    required_skills = ["Python", "SQL", "Docker"]
    
    skill_matches = [
        SkillMatch(skill="Python", match_level=SkillMatchLevel.MATCHED, evidence=[], similarity_score=1.0),
        SkillMatch(skill="SQL", match_level=SkillMatchLevel.MATCHED, evidence=[], similarity_score=1.0),
        SkillMatch(skill="Docker", match_level=SkillMatchLevel.MISSING, evidence=[], similarity_score=0.2),
    ]
    
    score = scoring_engine._compute_required_skill_score(required_skills, skill_matches)
    
    # 2 matched + 0 for missing = 2/3 = 66.67%
    assert 60 < score < 70


def test_experience_score():
    """Test experience scoring"""
    engine = ScoringEngine(Mock(), Settings())
    
    requirements = JobRequirements(
        job_title="Senior Engineer",
        required_skills=[],
        minimum_experience_years=5.0,
        technologies=["Python", "SQL"]
    )
    
    # Candidate with sufficient experience
    profile = CandidateProfile(
        candidate_id="test",
        filename="test.pdf",
        resume_text="",
        total_experience_years=7.0,
        experience=[
            ExperienceEntry(
                title="Engineer",
                description="Worked with Python and SQL",
                technologies=["Python", "SQL"],
                years=7.0
            )
        ]
    )
    
    score = engine._compute_experience_score(requirements, profile)
    
    # Should score high (meets requirement + tech overlap)
    assert score > 70


def test_skill_matching(scoring_engine):
    """Test skill matching logic"""
    required_skills = ["Python", "Django"]
    candidate_skills = ["Python", "Flask", "JavaScript"]
    evidence_map = {
        "Python": [Evidence(text="Developed with Python", source="experience", confidence=0.9)]
    }
    
    matches = scoring_engine.match_skills(required_skills, candidate_skills, evidence_map)
    
    assert len(matches) == 2
    
    # Python should be matched
    python_match = next(m for m in matches if m.skill == "Python")
    assert python_match.match_level == SkillMatchLevel.MATCHED
    
    # Django might be partial or missing
    django_match = next(m for m in matches if m.skill == "Django")
    assert django_match.match_level in [SkillMatchLevel.PARTIAL, SkillMatchLevel.MISSING]


def test_overall_score_calculation(scoring_engine):
    """Test overall score calculation"""
    component_scores = ComponentScores(
        required_skill_score=90.0,
        semantic_score=85.0,
        experience_score=80.0,
        project_score=75.0,
        education_score=100.0,
        preferred_skill_score=60.0,
        llm_score=88.0,
        confidence_score=90.0
    )
    
    overall = scoring_engine.compute_overall_score(component_scores)
    
    # Should be weighted average
    assert 0 <= overall <= 100
    assert 75 < overall < 95  # Expected range
