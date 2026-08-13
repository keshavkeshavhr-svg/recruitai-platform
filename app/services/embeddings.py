"""
Embedding generation service using sentence transformers.
Generates semantic embeddings for text content.
"""

import logging
from typing import List, Optional, Union
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import Settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Generate embeddings using sentence transformers"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.model_name = settings.EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION
        
        logger.info(f"Loading embedding model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        logger.info(f"Embedding model loaded successfully. Dimension: {self.dimension}")
    
    def encode(
        self,
        text: Union[str, List[str]],
        batch_size: Optional[int] = None,
        show_progress: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for text.
        
        Args:
            text: Single text string or list of strings
            batch_size: Batch size for processing (defaults to config)
            show_progress: Show progress bar
        
        Returns:
            Numpy array of embeddings (1D for single text, 2D for list)
        """
        if isinstance(text, str):
            text = [text]
            single = True
        else:
            single = False
        
        if not text:
            return np.array([])
        
        batch_size = batch_size or self.settings.BATCH_SIZE
        
        try:
            embeddings = self.model.encode(
                text,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                convert_to_numpy=True,
                normalize_embeddings=True  # Normalize for cosine similarity
            )
            
            # Return 1D array for single input
            if single:
                return embeddings[0]
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            raise
    
    def encode_query(self, query: str) -> np.ndarray:
        """
        Generate embedding for a search query.
        
        Args:
            query: Query text
        
        Returns:
            1D numpy array
        """
        return self.encode(query)
    
    def encode_documents(
        self,
        documents: List[str],
        batch_size: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate embeddings for multiple documents.
        
        Args:
            documents: List of document texts
            batch_size: Batch size for processing
        
        Returns:
            2D numpy array (num_docs x embedding_dim)
        """
        if not documents:
            return np.array([]).reshape(0, self.dimension)
        
        return self.encode(documents, batch_size=batch_size)
    
    def compute_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding (1D array)
            embedding2: Second embedding (1D array)
        
        Returns:
            Cosine similarity score (0 to 1)
        """
        # Embeddings are already normalized, so dot product = cosine similarity
        similarity = np.dot(embedding1, embedding2)
        
        # Ensure in range [0, 1]
        similarity = max(0.0, min(1.0, similarity))
        
        return float(similarity)
    
    def compute_similarity_matrix(
        self,
        embeddings1: np.ndarray,
        embeddings2: np.ndarray
    ) -> np.ndarray:
        """
        Compute similarity matrix between two sets of embeddings.
        
        Args:
            embeddings1: First set (n x dim)
            embeddings2: Second set (m x dim)
        
        Returns:
            Similarity matrix (n x m)
        """
        # Matrix multiplication for normalized embeddings
        similarity_matrix = np.dot(embeddings1, embeddings2.T)
        
        # Clip to [0, 1]
        similarity_matrix = np.clip(similarity_matrix, 0.0, 1.0)
        
        return similarity_matrix
    
    def find_most_similar(
        self,
        query_embedding: np.ndarray,
        document_embeddings: np.ndarray,
        top_k: int = 5
    ) -> List[tuple]:
        """
        Find most similar documents to query.
        
        Args:
            query_embedding: Query embedding (1D)
            document_embeddings: Document embeddings (2D)
            top_k: Number of results to return
        
        Returns:
            List of (index, similarity_score) tuples
        """
        if len(document_embeddings) == 0:
            return []
        
        # Compute similarities
        similarities = np.dot(document_embeddings, query_embedding)
        
        # Get top-k indices
        top_k = min(top_k, len(similarities))
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = [
            (int(idx), float(similarities[idx]))
            for idx in top_indices
        ]
        
        return results
    
    def get_dimension(self) -> int:
        """Get embedding dimension"""
        return self.dimension


# Global embedding service instance
_embedding_service: Optional[EmbeddingService] = None


def init_embedding_service(settings: Settings) -> EmbeddingService:
    """Initialize global embedding service"""
    global _embedding_service
    _embedding_service = EmbeddingService(settings)
    return _embedding_service


def get_embedding_service() -> EmbeddingService:
    """Get global embedding service instance"""
    if _embedding_service is None:
        raise RuntimeError("Embedding service not initialized. Call init_embedding_service first.")
    return _embedding_service
