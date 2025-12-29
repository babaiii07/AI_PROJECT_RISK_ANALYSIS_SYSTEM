"""
Exact Match Memory Module
Handles MD5-hashed exact query matching for fast retrieval using Pinecone.
"""

import hashlib
import json
import os
from typing import Optional, Dict, Any
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

load_dotenv()


class ExactMemoryManager:
    """Manages exact match caching using MD5 hashing with Pinecone."""
    
    def __init__(self, index_name: str = "airiskmanagement", namespace: str = "exact"):
        """
        Initialize the ExactMemoryManager with Pinecone.
        
        Args:
            index_name: Pinecone index name
            namespace: Pinecone namespace for exact matches
        """
        self.index_name = index_name
        self.namespace = namespace
        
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
    
    def _hash_query(self, query: str) -> str:
        """
        Generate MD5 hash for a query string.
        
        Args:
            query: The query string to hash
            
        Returns:
            str: MD5 hash of the normalized query
        """
        normalized = query.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def _get_zero_vector(self) -> list:
        """Get a zero vector for exact matches (we use metadata filtering)."""
        # Return a zero vector of dimension 1024
        return [0.0] * 1024
    
    def store(self, query: str, response: Dict[str, Any], metadata: Optional[Dict] = None) -> None:
        """
        Store a query and its response.
        
        Args:
            query: The user's query/project domain
            response: The generated response dictionary
            metadata: Optional metadata to store
        """
        query_hash = self._hash_query(query)
        response_json = json.dumps(response, indent=2)
        
        meta = {
            "query": query,
            "type": "risk_analysis",
            "memory_type": "exact",
            "response": response_json  # Store response in metadata
        }
        if metadata:
            meta.update(metadata)
        
        # Store in Pinecone with zero vector (we use metadata for exact matching)
        vector = self._get_zero_vector()
        
        try:
            self.index.upsert(
                vectors=[{
                    "id": query_hash,
                    "values": vector,
                    "metadata": meta
                }],
                namespace=self.namespace
            )
        except Exception as e:
            print(f"Error storing in Pinecone: {e}")
    
    def retrieve(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a stored response for an exact query match.
        
        Args:
            query: The user's query/project domain
            
        Returns:
            Optional[Dict[str, Any]]: The stored response if found, None otherwise
        """
        query_hash = self._hash_query(query)
        
        try:
            # Fetch by ID
            fetch_result = self.index.fetch(ids=[query_hash], namespace=self.namespace)
            
            if fetch_result and 'vectors' in fetch_result and query_hash in fetch_result['vectors']:
                vector_data = fetch_result['vectors'][query_hash]
                metadata = vector_data.get('metadata', {})
                
                if 'response' in metadata:
                    return json.loads(metadata['response'])
        except Exception as e:
            print(f"Error retrieving from Pinecone: {e}")
        
        return None
    
    def exists(self, query: str) -> bool:
        """
        Check if an exact match exists.
        
        Args:
            query: The user's query/project domain
            
        Returns:
            bool: True if exact match exists
        """
        return self.retrieve(query) is not None
