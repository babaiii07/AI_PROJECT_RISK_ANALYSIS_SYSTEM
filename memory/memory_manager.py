"""
Hybrid Memory Manager
Combines exact match and semantic memory for optimal retrieval using Pinecone.
"""

from typing import Optional, Dict, Any, Tuple
from .exact_memory import ExactMemoryManager
from .semantic_memory import SemanticMemoryManager
import os


class HybridMemoryManager:
    """
    Hybrid memory manager that uses both exact and semantic matching with Pinecone.
    Tries exact match first (fastest), then falls back to semantic search.
    """
    
    def __init__(self, index_name: str = None, similarity_threshold: float = 0.85):
        """
        Initialize the hybrid memory manager.
        
        Args:
            index_name: Pinecone index name (defaults to env var or "airiskmanagement")
            similarity_threshold: Minimum similarity for semantic matches
        """
        # Get index name from env or use default
        if index_name is None:
            index_name = os.getenv("PINECONE_INDEX_NAME", "airiskmanagement")
        
        self.exact_memory = ExactMemoryManager(index_name=index_name, namespace="exact")
        self.semantic_memory = SemanticMemoryManager(
            index_name=index_name, 
            namespace="semantic",
            similarity_threshold=similarity_threshold
        )
        self.stats = {
            "exact_hits": 0,
            "semantic_hits": 0,
            "misses": 0,
            "total_queries": 0
        }
    
    def store(self, query: str, response: Dict[str, Any], metadata: Optional[Dict] = None) -> None:
        """
        Store query and response in both exact and semantic memory.
        
        Args:
            query: The user's query/project domain
            response: The generated response dictionary
            metadata: Optional metadata
        """
        self.exact_memory.store(query, response, metadata)
        self.semantic_memory.store(query, response, metadata)
    
    def retrieve(self, query: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """
        Retrieve response using hybrid approach.
        
        Args:
            query: The user's query/project domain
            
        Returns:
            Tuple[Optional[Dict], str]: (response, memory_type)
            memory_type: "exact", "semantic", or "none"
        """
        self.stats["total_queries"] += 1
        
        # Try exact match first (fastest)
        exact_response = self.exact_memory.retrieve(query)
        if exact_response:
            self.stats["exact_hits"] += 1
            return exact_response, "exact"
        
        # Fall back to semantic search
        semantic_response = self.semantic_memory.retrieve(query)
        if semantic_response:
            self.stats["semantic_hits"] += 1
            return semantic_response, "semantic"
        
        # No match found
        self.stats["misses"] += 1
        return None, "none"
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get memory statistics.
        
        Returns:
            Dict with hit rates and query counts
        """
        total = self.stats["total_queries"]
        if total == 0:
            return {
                "total_queries": 0,
                "exact_hit_rate": 0.0,
                "semantic_hit_rate": 0.0,
                "miss_rate": 0.0
            }
        
        return {
            "total_queries": total,
            "exact_hits": self.stats["exact_hits"],
            "semantic_hits": self.stats["semantic_hits"],
            "misses": self.stats["misses"],
            "exact_hit_rate": self.stats["exact_hits"] / total,
            "semantic_hit_rate": self.stats["semantic_hits"] / total,
            "miss_rate": self.stats["misses"] / total
        }
    
    def search_similar(self, query: str, top_k: int = 5) -> list:
        """
        Search for similar queries (for analytics).
        
        Args:
            query: The user's query/project domain
            top_k: Number of results
            
        Returns:
            List of similar queries
        """
        return self.semantic_memory.search_similar(query, top_k)
