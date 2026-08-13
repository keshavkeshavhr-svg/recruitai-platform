"""
Evidence Retrieval Agent - RAG-based evidence extraction for requirements.
"""

import logging
from typing import List, Dict, Tuple
from collections import defaultdict

from app.models.schemas import Evidence, JobRequirements, CandidateProfile, ResumeChunk
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)


class EvidenceRetrievalAgent:
    """
    Agent for retrieving evidence from resumes using RAG (Retrieval-Augmented Generation).
    
    This agent:
    1. Generates embeddings for job requirements
    2. Searches vector store for relevant resume chunks
    3. Returns evidence with source tracking
    """
    
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
        logger.info("Initialized EvidenceRetrievalAgent")
    
    def retrieve_evidence(
        self,
        requirements: JobRequirements,
        candidate_id: str,
        vector_store: VectorStore,
        top_k: int = 5
    ) -> Dict[str, List[Evidence]]:
        """
        Retrieve evidence for each requirement from candidate's resume.
        
        Args:
            requirements: Job requirements
            candidate_id: Candidate ID
            vector_store: Vector store containing resume embeddings
            top_k: Number of evidence chunks to retrieve per requirement
        
        Returns:
            Dictionary mapping requirement to list of Evidence objects
        """
        logger.info(f"Retrieving evidence for candidate {candidate_id}")
        
        evidence_map = defaultdict(list)
        
        # Retrieve evidence for required skills
        for skill in requirements.required_skills:
            evidence = self._retrieve_for_requirement(
                requirement=skill,
                candidate_id=candidate_id,
                vector_store=vector_store,
                top_k=top_k
            )
            if evidence:
                evidence_map[skill] = evidence
        
        # Retrieve evidence for preferred skills (lower priority)
        for skill in requirements.preferred_skills[:10]:  # Limit to top 10
            evidence = self._retrieve_for_requirement(
                requirement=skill,
                candidate_id=candidate_id,
                vector_store=vector_store,
                top_k=max(2, top_k // 2)  # Fewer chunks for preferred
            )
            if evidence:
                evidence_map[skill] = evidence
        
        # Retrieve evidence for technologies
        for tech in requirements.technologies[:15]:  # Limit to top 15
            if tech not in evidence_map:  # Avoid duplicates
                evidence = self._retrieve_for_requirement(
                    requirement=tech,
                    candidate_id=candidate_id,
                    vector_store=vector_store,
                    top_k=2
                )
                if evidence:
                    evidence_map[tech] = evidence
        
        # Retrieve evidence for domain/experience
        if requirements.domain:
            evidence = self._retrieve_for_requirement(
                requirement=f"{requirements.domain} experience",
                candidate_id=candidate_id,
                vector_store=vector_store,
                top_k=3
            )
            if evidence:
                evidence_map[f"{requirements.domain}_domain"] = evidence
        
        logger.info(f"Retrieved evidence for {len(evidence_map)} requirements")
        
        return dict(evidence_map)
    
    def _retrieve_for_requirement(
        self,
        requirement: str,
        candidate_id: str,
        vector_store: VectorStore,
        top_k: int
    ) -> List[Evidence]:
        """
        Retrieve evidence for a single requirement.
        
        Args:
            requirement: Requirement text (e.g., "Python", "Machine Learning")
            candidate_id: Candidate ID
            vector_store: Vector store
            top_k: Number of chunks to retrieve
        
        Returns:
            List of Evidence objects
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.encode_query(requirement)
            
            # Search vector store (filtered by candidate)
            results = vector_store.search(
                query_embedding=query_embedding,
                top_k=top_k,
                candidate_id=candidate_id
            )
            
            # Convert to Evidence objects
            evidence_list = []
            for chunk, similarity_score in results:
                # Only include if similarity is above threshold
                if similarity_score >= 0.3:  # Minimum threshold
                    evidence = Evidence(
                        text=chunk.text,
                        source=chunk.section,
                        confidence=similarity_score,
                        page=chunk.page
                    )
                    evidence_list.append(evidence)
            
            return evidence_list
            
        except Exception as e:
            logger.warning(f"Failed to retrieve evidence for '{requirement}': {e}")
            return []
    
    def retrieve_best_match(
        self,
        requirement: str,
        candidate_id: str,
        vector_store: VectorStore
    ) -> Tuple[Evidence, float]:
        """
        Retrieve single best matching evidence for a requirement.
        
        Args:
            requirement: Requirement text
            candidate_id: Candidate ID
            vector_store: Vector store
        
        Returns:
            Tuple of (best Evidence, similarity_score) or (None, 0.0)
        """
        evidence_list = self._retrieve_for_requirement(
            requirement=requirement,
            candidate_id=candidate_id,
            vector_store=vector_store,
            top_k=1
        )
        
        if evidence_list:
            best_evidence = evidence_list[0]
            return best_evidence, best_evidence.confidence
        
        return None, 0.0
    
    def generate_evidence_summary(
        self,
        evidence_map: Dict[str, List[Evidence]],
        max_items: int = 10
    ) -> str:
        """
        Generate human-readable summary of evidence.
        
        Args:
            evidence_map: Evidence mapping from retrieve_evidence
            max_items: Maximum items to include in summary
        
        Returns:
            Formatted evidence summary string
        """
        if not evidence_map:
            return "No evidence found."
        
        summary_parts = []
        
        # Sort by number of evidence items (descending)
        sorted_reqs = sorted(
            evidence_map.items(),
            key=lambda x: len(x[1]),
            reverse=True
        )[:max_items]
        
        for requirement, evidence_list in sorted_reqs:
            if evidence_list:
                # Get best evidence
                best_evidence = max(evidence_list, key=lambda e: e.confidence)
                
                summary_parts.append(
                    f"- {requirement}: {best_evidence.text[:200]}... "
                    f"(confidence: {best_evidence.confidence:.2f}, source: {best_evidence.source})"
                )
        
        return "\n".join(summary_parts)
    
    def compute_evidence_coverage(
        self,
        evidence_map: Dict[str, List[Evidence]],
        required_skills: List[str]
    ) -> float:
        """
        Compute what percentage of required skills have evidence.
        
        Args:
            evidence_map: Evidence mapping
            required_skills: List of required skills
        
        Returns:
            Coverage percentage (0.0 to 1.0)
        """
        if not required_skills:
            return 1.0
        
        covered = sum(
            1 for skill in required_skills
            if skill in evidence_map and evidence_map[skill]
        )
        
        return covered / len(required_skills)
    
    def compute_evidence_quality(
        self,
        evidence_map: Dict[str, List[Evidence]]
    ) -> float:
        """
        Compute average quality of evidence based on confidence scores.
        
        Args:
            evidence_map: Evidence mapping
        
        Returns:
            Average quality score (0.0 to 1.0)
        """
        if not evidence_map:
            return 0.0
        
        all_confidences = []
        for evidence_list in evidence_map.values():
            for evidence in evidence_list:
                all_confidences.append(evidence.confidence)
        
        if not all_confidences:
            return 0.0
        
        return sum(all_confidences) / len(all_confidences)
