"""
Agent Orchestrator - Coordinates the complete screening workflow.

This is the main controller that orchestrates all agents to perform
end-to-end resume screening and candidate ranking.
"""

import logging
import time
from typing import List, Dict, Tuple
from datetime import datetime
import uuid

from app.models.schemas import (
    JobRequirements,
    CandidateProfile,
    CandidateScore,
    ComponentScores,
    SkillMatch,
    Evidence,
    ResumeChunk,
    ScreeningResults,
    CandidateResult,
    ScoringWeights
)
from app.services.llm import LLMService
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStore, VectorStoreManager
from app.services.parser import DocumentParser
from app.services.scoring import ScoringEngine
from app.services.security import SecurityService
from app.agents.job_agent import JobRequirementAgent
from app.agents.resume_agent import ResumeAnalysisAgent
from app.agents.evidence_agent import EvidenceRetrievalAgent
from app.agents.evaluation_agent import LLMEvaluationAgent
from app.agents.ranking_agent import RankingAgent
from app.agents.explanation_agent import ExplanationAgent
from app.config import Settings

logger = logging.getLogger(__name__)


class ScreeningOrchestrator:
    """
    Orchestrates the complete candidate screening workflow.
    
    Workflow:
    1. Parse and analyze job description
    2. Parse and analyze resumes
    3. Generate embeddings and build vector store
    4. Retrieve evidence for each candidate
    5. Score candidates (deterministic + LLM)
    6. Rank candidates
    7. Generate explanations
    """
    
    def __init__(
        self,
        llm_service: LLMService,
        embedding_service: EmbeddingService,
        vector_store_manager: VectorStoreManager,
        parser: DocumentParser,
        security_service: SecurityService,
        settings: Settings
    ):
        self.llm_service = llm_service
        self.embedding_service = embedding_service
        self.vector_store_manager = vector_store_manager
        self.parser = parser
        self.security_service = security_service
        self.settings = settings
        
        # Initialize agents
        self.job_agent = JobRequirementAgent(llm_service)
        self.resume_agent = ResumeAnalysisAgent(llm_service)
        self.evidence_agent = EvidenceRetrievalAgent(embedding_service)
        self.scoring_engine = ScoringEngine(embedding_service, settings)
        self.evaluation_agent = LLMEvaluationAgent(llm_service)
        self.ranking_agent = RankingAgent(settings)
        self.explanation_agent = ExplanationAgent()
        
        # Store candidate profiles for database persistence
        self.candidate_profiles_cache: Dict[str, CandidateProfile] = {}
        
        logger.info("Initialized ScreeningOrchestrator")
    
    def run_screening(
        self,
        screening_id: str,
        job_description: str,
        resume_files: List[Tuple[bytes, str]],  # [(file_bytes, filename), ...]
        custom_weights: ScoringWeights = None
    ) -> ScreeningResults:
        """
        Run complete screening workflow.
        
        Args:
            screening_id: Unique screening ID
            job_description: Job description text
            resume_files: List of (file_bytes, filename) tuples
            custom_weights: Optional custom scoring weights
        
        Returns:
            ScreeningResults with ranked candidates
        """
        start_time = time.time()
        logger.info(f"Starting screening {screening_id} with {len(resume_files)} resumes")
        
        # Clear cache for this screening
        self.candidate_profiles_cache.clear()
        
        try:
            # Step 1: Analyze job description
            logger.info("Step 1: Analyzing job description")
            job_requirements = self._analyze_job_description(job_description)
            
            # Step 2: Parse and analyze resumes
            logger.info(f"Step 2: Parsing {len(resume_files)} resumes")
            candidate_profiles = self._parse_resumes(resume_files)
            
            if not candidate_profiles:
                raise ValueError("No valid resumes parsed")
            
            # Step 3: Generate embeddings and build vector store
            logger.info("Step 3: Building vector store")
            vector_store = self._build_vector_store(screening_id, candidate_profiles)
            
            # Step 4-7: Score and rank candidates
            logger.info("Step 4: Scoring candidates")
            candidate_scores = self._score_all_candidates(
                job_requirements,
                candidate_profiles,
                vector_store,
                custom_weights
            )
            
            # Step 5: Rank candidates
            logger.info("Step 5: Ranking candidates")
            ranked_scores = self.ranking_agent.rank_candidates(candidate_scores)
            
            # Step 6: Generate results
            logger.info("Step 6: Generating results")
            results = self._generate_results(
                screening_id,
                job_requirements,
                ranked_scores,
                start_time
            )
            
            logger.info(f"Screening {screening_id} completed successfully in {results.processing_time_seconds:.2f}s")
            
            return results
            
        except Exception as e:
            logger.error(f"Screening {screening_id} failed: {e}")
            raise
    
    def get_candidate_profile(self, candidate_id: str) -> CandidateProfile:
        """Retrieve cached candidate profile by ID"""
        return self.candidate_profiles_cache.get(candidate_id)
    
    def _analyze_job_description(self, job_description: str) -> JobRequirements:
        """Step 1: Analyze job description"""
        # Security check
        sanitized_job, warnings = self.security_service.process_job_description(job_description)
        
        if warnings:
            logger.warning(f"Job description security warnings: {warnings}")
        
        # Extract requirements
        requirements = self.job_agent.analyze(sanitized_job)
        
        logger.info(f"Job analysis complete: {requirements.job_title}, "
                   f"{len(requirements.required_skills)} required skills")
        
        return requirements
    
    def _parse_resumes(
        self,
        resume_files: List[Tuple[bytes, str]]
    ) -> List[CandidateProfile]:
        """Step 2: Parse and analyze resumes"""
        profiles = []
        
        for file_bytes, filename in resume_files:
            try:
                logger.info(f"Parsing resume: {filename}")
                
                # Parse document
                resume_text, metadata = self.parser.parse_bytes(file_bytes, filename)
                
                # Analyze resume
                profile = self.resume_agent.analyze(
                    resume_text=resume_text,
                    filename=filename
                )
                
                # Security check
                filtered_profile, warnings = self.security_service.process_candidate_profile(profile)
                
                if warnings:
                    logger.warning(f"Profile {profile.candidate_id} security warnings: {warnings}")
                
                # Cache profile for later database persistence
                self.candidate_profiles_cache[filtered_profile.candidate_id] = filtered_profile
                
                profiles.append(filtered_profile)
                logger.info(f"Successfully parsed {filename} -> {profile.candidate_id}")
                
            except Exception as e:
                logger.error(f"Failed to parse {filename}: {e}")
                # Continue with other resumes
        
        return profiles
    
    def _build_vector_store(
        self,
        screening_id: str,
        profiles: List[CandidateProfile]
    ) -> VectorStore:
        """Step 3: Build vector store from resume chunks"""
        vector_store = self.vector_store_manager.get_or_create(screening_id)
        
        all_chunks = []
        all_texts = []
        
        for profile in profiles:
            # Extract searchable sections
            sections = self.resume_agent.extract_searchable_content(profile)
            
            # Create chunks
            for section_name, section_text in sections.items():
                if section_text:
                    chunk = ResumeChunk(
                        candidate_id=profile.candidate_id,
                        section=section_name,
                        text=section_text,
                        metadata={'filename': profile.filename}
                    )
                    all_chunks.append(chunk)
                    all_texts.append(section_text)
        
        if all_chunks:
            # Generate embeddings in batch
            logger.info(f"Generating embeddings for {len(all_chunks)} chunks")
            embeddings = self.embedding_service.encode_documents(all_texts)
            
            # Add to vector store
            vector_store.add(embeddings, all_chunks)
            logger.info(f"Vector store built with {len(all_chunks)} chunks")
        
        return vector_store
    
    def _score_all_candidates(
        self,
        requirements: JobRequirements,
        profiles: List[CandidateProfile],
        vector_store: VectorStore,
        custom_weights: ScoringWeights = None
    ) -> List[CandidateScore]:
        """Steps 4-6: Score all candidates"""
        candidate_scores = []
        
        for profile in profiles:
            try:
                score = self._score_single_candidate(
                    requirements,
                    profile,
                    vector_store,
                    custom_weights
                )
                candidate_scores.append(score)
                
            except Exception as e:
                logger.error(f"Failed to score candidate {profile.candidate_id}: {e}")
                # Continue with other candidates
        
        return candidate_scores
    
    def _score_single_candidate(
        self,
        requirements: JobRequirements,
        profile: CandidateProfile,
        vector_store: VectorStore,
        custom_weights: ScoringWeights = None
    ) -> CandidateScore:
        """Score a single candidate through complete pipeline"""
        logger.info(f"Scoring candidate {profile.candidate_id}")
        
        # Step 4a: Retrieve evidence (RAG)
        evidence_map = self.evidence_agent.retrieve_evidence(
            requirements=requirements,
            candidate_id=profile.candidate_id,
            vector_store=vector_store,
            top_k=self.settings.VECTOR_TOP_K
        )
        
        # Step 4b: Match skills
        skill_matches = self.scoring_engine.match_skills(
            required_skills=requirements.required_skills,
            candidate_skills=profile.skills,
            evidence_map=evidence_map
        )
        
        # Step 4c: Compute component scores (deterministic)
        component_scores = self.scoring_engine.compute_component_scores(
            requirements=requirements,
            profile=profile,
            skill_matches=skill_matches,
            evidence_map=evidence_map
        )
        
        # Step 4d: LLM evaluation (qualitative)
        try:
            llm_evaluation = self.evaluation_agent.evaluate(
                requirements=requirements,
                profile=profile,
                skill_matches=skill_matches,
                evidence_map=evidence_map,
                component_scores=component_scores
            )
            
            # Compute LLM composite score
            llm_score = self.evaluation_agent.compute_llm_composite_score(llm_evaluation)
            
            # Update component scores with LLM score
            component_scores.llm_score = llm_score
            
        except Exception as e:
            logger.error(f"LLM evaluation failed for {profile.candidate_id}: {e}")
            # Use fallback
            llm_evaluation = None
            component_scores.llm_score = component_scores.required_skill_score  # Fallback
        
        # Step 5: Compute overall score
        overall_score = self.scoring_engine.compute_overall_score(
            component_scores,
            weights=custom_weights
        )
        
        # Step 6: Compute confidence
        evidence_coverage = self.evidence_agent.compute_evidence_coverage(
            evidence_map,
            requirements.required_skills
        )
        evidence_quality = self.evidence_agent.compute_evidence_quality(evidence_map)
        
        confidence = self.ranking_agent.compute_confidence(
            component_scores,
            evidence_coverage,
            evidence_quality
        )
        
        # Step 7: Determine recommendation
        recommendation = self.ranking_agent.determine_recommendation(
            overall_score,
            confidence,
            skill_matches
        )
        
        # Step 8: Identify strengths and gaps
        strengths = self.ranking_agent.identify_strengths(skill_matches, component_scores)
        gaps = self.ranking_agent.identify_gaps(skill_matches, component_scores)
        partial_matches = self.ranking_agent.identify_partial_matches(skill_matches)
        
        # Step 9: Generate explanation
        candidate_score = CandidateScore(
            candidate_id=profile.candidate_id,
            overall_score=overall_score,
            confidence=confidence,
            component_scores=component_scores,
            skill_matches=skill_matches,
            llm_evaluation=llm_evaluation,
            recommendation=recommendation,
            strengths=strengths,
            gaps=gaps,
            partial_matches=partial_matches,
            explanation="",  # Will be set below
            evidence_map=evidence_map
        )
        
        # Generate explanation
        explanation = self.explanation_agent.generate_explanation(
            candidate_score,
            candidate_name=profile.name or profile.filename
        )
        candidate_score.explanation = explanation
        
        logger.info(f"Scored {profile.candidate_id}: {overall_score:.2f}/100, "
                   f"recommendation={recommendation}")
        
        return candidate_score
    
    def _generate_results(
        self,
        screening_id: str,
        requirements: JobRequirements,
        ranked_scores: List[CandidateScore],
        start_time: float
    ) -> ScreeningResults:
        """Generate final screening results"""
        processing_time = time.time() - start_time
        
        # Convert to CandidateResult format
        candidates_ranked = []
        shortlisted_count = 0
        
        for score in ranked_scores:
            # Count shortlisted (STRONG_SHORTLIST or SHORTLIST)
            if score.recommendation in ["STRONG_SHORTLIST", "SHORTLIST"]:
                shortlisted_count += 1
            
            result = CandidateResult(
                rank=score.rank,
                candidate_id=score.candidate_id,
                name=None,  # Privacy - not included in summary
                filename=f"candidate_{score.rank}.pdf",  # Anonymized
                overall_score=score.overall_score,
                confidence=score.confidence,
                recommendation=score.recommendation,
                strengths=score.strengths,
                gaps=score.gaps,
                component_scores=score.component_scores
            )
            candidates_ranked.append(result)
        
        results = ScreeningResults(
            screening_id=screening_id,
            job_title=requirements.job_title,
            total_candidates=len(ranked_scores),
            shortlisted_count=shortlisted_count,
            candidates_ranked=candidates_ranked,
            processing_time_seconds=processing_time,
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow()
        )
        
        return results
    
    def get_candidate_details(
        self,
        screening_id: str,
        candidate_id: str
    ) -> CandidateScore:
        """
        Get detailed candidate information.
        
        This would typically retrieve from database.
        For now, it's a placeholder for the API layer.
        """
        # This will be implemented in the API layer with database access
        raise NotImplementedError("Retrieve from database in API layer")


def create_orchestrator(
    llm_service: LLMService,
    embedding_service: EmbeddingService,
    vector_store_manager: VectorStoreManager,
    parser: DocumentParser,
    security_service: SecurityService,
    settings: Settings
) -> ScreeningOrchestrator:
    """Create orchestrator instance"""
    return ScreeningOrchestrator(
        llm_service=llm_service,
        embedding_service=embedding_service,
        vector_store_manager=vector_store_manager,
        parser=parser,
        security_service=security_service,
        settings=settings
    )
