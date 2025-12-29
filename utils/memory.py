"""
Memory Module (DEPRECATED)
Legacy ChromaDB implementation - Use memory.memory_manager.HybridMemoryManager instead.

This module is kept for backward compatibility but is deprecated.
New code should use: from memory.memory_manager import HybridMemoryManager
"""

import warnings
warnings.warn(
    "utils.memory.MemoryManager is deprecated. Use memory.memory_manager.HybridMemoryManager instead.",
    DeprecationWarning,
    stacklevel=2
)

import chromadb
from chromadb.config import Settings
import hashlib
import json
import os
from typing import Optional, Dict, Any


class MemoryManager:
    """
    Manages ChromaDB operations for query-response storage and retrieval.
    
    DEPRECATED: This class is deprecated. Use memory.memory_manager.HybridMemoryManager instead.
    """
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the MemoryManager with ChromaDB.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        self.persist_directory = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="project_risk_queries",
            metadata={"hnsw:space": "cosine"}
        )
    
    def _hash_query(self, query: str) -> str:
        """
        Generate a hash for a query string.
        
        Args:
            query: The query string to hash
            
        Returns:
            str: MD5 hash of the query
        """
        return hashlib.md5(query.lower().strip().encode()).hexdigest()
    
    def store_query_response(self, query: str, response: Dict[str, Any]) -> None:
        """
        Store a query and its response in ChromaDB.
        
        Args:
            query: The user's query/project domain
            response: The generated response dictionary
        """
        query_hash = self._hash_query(query)
        
        # Convert response to JSON string for storage
        response_json = json.dumps(response, indent=2)
        
        # Store in ChromaDB
        self.collection.add(
            ids=[query_hash],
            documents=[response_json],
            metadatas=[{"query": query, "type": "risk_analysis"}]
        )
    
    def retrieve_query_response(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a stored response for a given query if it exists.
        
        Args:
            query: The user's query/project domain
            
        Returns:
            Optional[Dict[str, Any]]: The stored response if found, None otherwise
        """
        query_hash = self._hash_query(query)
        
        try:
            # Try to get the stored document
            results = self.collection.get(ids=[query_hash])
            
            if results and results['documents']:
                # Parse the stored JSON response
                response = json.loads(results['documents'][0])
                return response
        except Exception as e:
            # If not found or error, return None
            pass
        
        return None
    
    def check_exists(self, query: str) -> bool:
        """
        Check if a query exists in the database.
        
        Args:
            query: The user's query/project domain
            
        Returns:
            bool: True if query exists, False otherwise
        """
        return self.retrieve_query_response(query) is not None

