"""
Semantic Memory Module
Handles embedding-based similarity search for semantic query matching using Pinecone.
"""

import json
import os
import hashlib
from typing import Optional, Dict, Any, List
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()


class SemanticMemoryManager:
    """Manages semantic memory using embeddings and cosine similarity with Pinecone."""
    
    def __init__(self, index_name: str = "airiskmanagement", namespace: str = "semantic", similarity_threshold: float = 0.85):
        """
        Initialize the SemanticMemoryManager with Pinecone and embeddings.
        
        Args:
            index_name: Pinecone index name
            namespace: Pinecone namespace for semantic matches
            similarity_threshold: Minimum cosine similarity for matches (default: 0.85)
        """
        self.index_name = index_name
        self.namespace = namespace
        self.similarity_threshold = similarity_threshold
        
        # Initialize Pinecone
        api_key = os.getenv("PINECONE_API_KEY")
        if not api_key:
            raise ValueError("PINECONE_API_KEY not found in environment variables")
        
        self.pc = Pinecone(api_key=api_key)
        
        # Connect to index
        try:
            self.index = self.pc.Index(index_name)
        except Exception as e:
            raise ValueError(f"Could not connect to Pinecone index '{index_name}': {e}")
        
        # Initialize embedding model (lightweight, fast)
        try:
            # Use a model that outputs closer to 1024 dimensions, or pad
            # For now, using all-MiniLM-L6-v2 (384 dims) and padding to 1024
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            self.embedding_dim = 384
            self.target_dim = 1024
        except Exception as e:
            print(f"Warning: Could not load embedding model: {e}")
            self.embedding_model = None
            self.embedding_dim = 1024
            self.target_dim = 1024
    
    def _get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text.
        
        Args:
            text: Text to embed
            
        Returns:
            List[float]: Embedding vector (padded to 1024 dimensions)
        """
        if not self.embedding_model:
            # Return zero vector if model not available
            return [0.0] * 1024
        
        try:
            embedding = self.embedding_model.encode(text, convert_to_numpy=True)
            embedding_list = embedding.tolist()
            
            # Pad or truncate to target dimension (1024)
            if len(embedding_list) < self.target_dim:
                # Pad with zeros
                padding = [0.0] * (self.target_dim - len(embedding_list))
                embedding_list.extend(padding)
            elif len(embedding_list) > self.target_dim:
                # Truncate if somehow larger
                embedding_list = embedding_list[:self.target_dim]
            
            return embedding_list
        except Exception:
            return [0.0] * 1024
    
    def store(self, query: str, response: Dict[str, Any], metadata: Optional[Dict] = None) -> None:
        """
        Store a query and its response with semantic indexing.
        
        Args:
            query: The user's query/project domain
            response: The generated response dictionary
            metadata: Optional metadata to store
        """
        response_json = json.dumps(response, indent=2)
        
        # Generate unique ID from query
        query_id = hashlib.md5(query.encode()).hexdigest()
        
        # Generate embedding for the query
        embedding = self._get_embedding(query)
        
        meta = {
            "query": query,
            "type": "risk_analysis",
            "memory_type": "semantic",
            "response_length": len(response_json),
            "response": response_json  # Store response in metadata
        }
        if metadata:
            meta.update(metadata)
        
        # Store in Pinecone with embedding
        try:
            self.index.upsert(
                vectors=[{
                    "id": query_id,
                    "values": embedding,
                    "metadata": meta
                }],
                namespace=self.namespace
            )
        except Exception as e:
            print(f"Error storing semantic memory in Pinecone: {e}")
    
    def retrieve(self, query: str, top_k: int = 1) -> Optional[Dict[str, Any]]:
        """
        Retrieve semantically similar queries and their responses.
        
        Args:
            query: The user's query/project domain
            top_k: Number of similar queries to retrieve
            
        Returns:
            Optional[Dict[str, Any]]: The most similar response if similarity >= threshold
        """
        try:
            if not self.embedding_model:
                return None
            
            # Generate query embedding
            query_embedding = self._get_embedding(query)
            
            # Query Pinecone
            query_result = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                namespace=self.namespace
            )
            
            if query_result and 'matches' in query_result and len(query_result['matches']) > 0:
                # Get the most similar result
                best_match = query_result['matches'][0]
                similarity = best_match.get('score', 0.0)
                
                # Pinecone returns similarity scores (0-1 for cosine similarity)
                if similarity >= self.similarity_threshold:
                    metadata = best_match.get('metadata', {})
                    if 'response' in metadata:
                        return json.loads(metadata['response'])
        except Exception as e:
            print(f"Semantic retrieval error: {e}")
        
        return None
    
    def search_similar(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar queries without threshold filtering.
        
        Args:
            query: The user's query/project domain
            top_k: Number of results to return
            
        Returns:
            List[Dict[str, Any]]: List of similar queries with metadata
        """
        try:
            if not self.embedding_model:
                return []
            
            query_embedding = self._get_embedding(query)
            
            query_result = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                namespace=self.namespace
            )
            
            if query_result and 'matches' in query_result:
                similar_queries = []
                for match in query_result['matches']:
                    similarity = match.get('score', 0.0)
                    metadata = match.get('metadata', {})
                    
                    similar_queries.append({
                        "query_id": match.get('id'),
                        "similarity": similarity,
                        "metadata": metadata
                    })
                
                return similar_queries
        except Exception as e:
            print(f"Error in search_similar: {e}")
        
        return []
