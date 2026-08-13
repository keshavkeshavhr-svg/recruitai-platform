"""
Vector store service using FAISS for semantic search.
Stores and retrieves document embeddings efficiently.
"""

import logging
from typing import List, Dict, Optional, Tuple
import numpy as np
import faiss
from pathlib import Path
import pickle

from app.config import Settings
from app.models.schemas import ResumeChunk

logger = logging.getLogger(__name__)


class VectorStore:
    """FAISS-based vector store for resume chunks"""
    
    def __init__(self, dimension: int):
        """
        Initialize vector store.
        
        Args:
            dimension: Embedding dimension
        """
        self.dimension = dimension
        
        # Use IndexFlatIP for inner product (cosine similarity with normalized vectors)
        self.index = faiss.IndexFlatIP(dimension)
        
        # Store metadata separately (FAISS only stores vectors)
        self.metadata: List[Dict] = []
        self.id_to_idx: Dict[str, List[int]] = {}  # candidate_id -> list of indices
        
        logger.info(f"Initialized FAISS vector store with dimension {dimension}")
    
    def add(
        self,
        embeddings: np.ndarray,
        chunks: List[ResumeChunk]
    ) -> None:
        """
        Add embeddings and chunks to vector store.
        
        Args:
            embeddings: Embeddings array (n x dimension)
            chunks: List of ResumeChunk objects
        """
        if len(embeddings) != len(chunks):
            raise ValueError("Number of embeddings must match number of chunks")
        
        if len(embeddings) == 0:
            return
        
        # Ensure embeddings are normalized for cosine similarity
        embeddings = self._normalize(embeddings)
        
        # Convert to float32 (required by FAISS)
        embeddings = embeddings.astype('float32')
        
        # Get starting index
        start_idx = self.index.ntotal
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Add metadata
        for i, chunk in enumerate(chunks):
            idx = start_idx + i
            
            # Store metadata
            self.metadata.append({
                'candidate_id': chunk.candidate_id,
                'section': chunk.section,
                'text': chunk.text,
                'page': chunk.page,
                'metadata': chunk.metadata
            })
            
            # Update candidate_id mapping
            if chunk.candidate_id not in self.id_to_idx:
                self.id_to_idx[chunk.candidate_id] = []
            self.id_to_idx[chunk.candidate_id].append(idx)
        
        logger.info(f"Added {len(embeddings)} embeddings to vector store. Total: {self.index.ntotal}")
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        candidate_id: Optional[str] = None
    ) -> List[Tuple[ResumeChunk, float]]:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query embedding (1D array)
            top_k: Number of results to return
            candidate_id: Optional filter by candidate_id
        
        Returns:
            List of (ResumeChunk, similarity_score) tuples
        """
        if self.index.ntotal == 0:
            return []
        
        # Normalize query embedding
        query_embedding = self._normalize(query_embedding.reshape(1, -1))
        query_embedding = query_embedding.astype('float32')
        
        # If filtering by candidate, search only their chunks
        if candidate_id and candidate_id in self.id_to_idx:
            return self._search_candidate(query_embedding, candidate_id, top_k)
        
        # Search all
        scores, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx < len(self.metadata):
                meta = self.metadata[idx]
                chunk = ResumeChunk(
                    candidate_id=meta['candidate_id'],
                    section=meta['section'],
                    text=meta['text'],
                    page=meta['page'],
                    metadata=meta['metadata']
                )
                results.append((chunk, float(score)))
        
        return results
    
    def _search_candidate(
        self,
        query_embedding: np.ndarray,
        candidate_id: str,
        top_k: int
    ) -> List[Tuple[ResumeChunk, float]]:
        """Search within a specific candidate's chunks"""
        candidate_indices = self.id_to_idx.get(candidate_id, [])
        
        if not candidate_indices:
            return []
        
        # Get embeddings for this candidate
        candidate_embeddings = np.array([
            self.index.reconstruct(int(idx))
            for idx in candidate_indices
        ], dtype='float32')
        
        # Compute similarities
        similarities = np.dot(candidate_embeddings, query_embedding.T).flatten()
        
        # Get top-k
        top_k = min(top_k, len(similarities))
        top_indices_local = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for local_idx in top_indices_local:
            global_idx = candidate_indices[local_idx]
            meta = self.metadata[global_idx]
            
            chunk = ResumeChunk(
                candidate_id=meta['candidate_id'],
                section=meta['section'],
                text=meta['text'],
                page=meta['page'],
                metadata=meta['metadata']
            )
            
            results.append((chunk, float(similarities[local_idx])))
        
        return results
    
    def search_multiple_queries(
        self,
        query_embeddings: np.ndarray,
        top_k: int = 5,
        candidate_id: Optional[str] = None
    ) -> List[List[Tuple[ResumeChunk, float]]]:
        """
        Search for multiple queries at once.
        
        Args:
            query_embeddings: Query embeddings (n x dimension)
            top_k: Number of results per query
            candidate_id: Optional filter by candidate_id
        
        Returns:
            List of result lists
        """
        results = []
        for query_embedding in query_embeddings:
            query_results = self.search(query_embedding, top_k, candidate_id)
            results.append(query_results)
        
        return results
    
    def get_candidate_chunks(self, candidate_id: str) -> List[ResumeChunk]:
        """
        Get all chunks for a candidate.
        
        Args:
            candidate_id: Candidate ID
        
        Returns:
            List of ResumeChunk objects
        """
        candidate_indices = self.id_to_idx.get(candidate_id, [])
        
        chunks = []
        for idx in candidate_indices:
            meta = self.metadata[idx]
            chunk = ResumeChunk(
                candidate_id=meta['candidate_id'],
                section=meta['section'],
                text=meta['text'],
                page=meta['page'],
                metadata=meta['metadata']
            )
            chunks.append(chunk)
        
        return chunks
    
    def remove_candidate(self, candidate_id: str) -> None:
        """
        Remove all chunks for a candidate.
        Note: FAISS doesn't support deletion efficiently.
        This marks chunks as invalid but doesn't remove them.
        For production, consider rebuilding index periodically.
        
        Args:
            candidate_id: Candidate ID to remove
        """
        if candidate_id in self.id_to_idx:
            indices = self.id_to_idx[candidate_id]
            
            # Mark metadata as deleted
            for idx in indices:
                if idx < len(self.metadata):
                    self.metadata[idx]['_deleted'] = True
            
            # Remove from mapping
            del self.id_to_idx[candidate_id]
            
            logger.info(f"Marked {len(indices)} chunks as deleted for candidate {candidate_id}")
    
    def clear(self) -> None:
        """Clear all data from vector store"""
        self.index.reset()
        self.metadata.clear()
        self.id_to_idx.clear()
        logger.info("Cleared vector store")
    
    def save(self, directory: str) -> None:
        """
        Save vector store to disk.
        
        Args:
            directory: Directory to save to
        """
        dir_path = Path(directory)
        dir_path.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        index_path = dir_path / "faiss.index"
        faiss.write_index(self.index, str(index_path))
        
        # Save metadata
        metadata_path = dir_path / "metadata.pkl"
        with open(metadata_path, 'wb') as f:
            pickle.dump({
                'metadata': self.metadata,
                'id_to_idx': self.id_to_idx,
                'dimension': self.dimension
            }, f)
        
        logger.info(f"Saved vector store to {directory}")
    
    @classmethod
    def load(cls, directory: str) -> 'VectorStore':
        """
        Load vector store from disk.
        
        Args:
            directory: Directory to load from
        
        Returns:
            VectorStore instance
        """
        dir_path = Path(directory)
        
        # Load metadata
        metadata_path = dir_path / "metadata.pkl"
        with open(metadata_path, 'rb') as f:
            data = pickle.load(f)
        
        # Create instance
        store = cls(data['dimension'])
        
        # Load FAISS index
        index_path = dir_path / "faiss.index"
        store.index = faiss.read_index(str(index_path))
        
        # Restore metadata
        store.metadata = data['metadata']
        store.id_to_idx = data['id_to_idx']
        
        logger.info(f"Loaded vector store from {directory}. Total vectors: {store.index.ntotal}")
        return store
    
    def get_stats(self) -> Dict:
        """Get vector store statistics"""
        return {
            'total_vectors': self.index.ntotal,
            'dimension': self.dimension,
            'total_candidates': len(self.id_to_idx),
            'candidates': list(self.id_to_idx.keys())
        }
    
    def _normalize(self, vectors: np.ndarray) -> np.ndarray:
        """Normalize vectors for cosine similarity"""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Avoid division by zero
        return vectors / norms


class VectorStoreManager:
    """Manages vector stores per screening"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.dimension = settings.EMBEDDING_DIMENSION
        self.stores: Dict[str, VectorStore] = {}
        
    def get_or_create(self, screening_id: str) -> VectorStore:
        """Get or create vector store for screening"""
        if screening_id not in self.stores:
            self.stores[screening_id] = VectorStore(self.dimension)
        return self.stores[screening_id]
    
    def get(self, screening_id: str) -> Optional[VectorStore]:
        """Get vector store for screening"""
        return self.stores.get(screening_id)
    
    def remove(self, screening_id: str) -> None:
        """Remove vector store for screening"""
        if screening_id in self.stores:
            del self.stores[screening_id]
    
    def clear_all(self) -> None:
        """Clear all vector stores"""
        self.stores.clear()


# Global vector store manager
_vector_store_manager: Optional[VectorStoreManager] = None


def init_vector_store_manager(settings: Settings) -> VectorStoreManager:
    """Initialize global vector store manager"""
    global _vector_store_manager
    _vector_store_manager = VectorStoreManager(settings)
    return _vector_store_manager


def get_vector_store_manager() -> VectorStoreManager:
    """Get global vector store manager instance"""
    if _vector_store_manager is None:
        raise RuntimeError("Vector store manager not initialized. Call init_vector_store_manager first.")
    return _vector_store_manager
