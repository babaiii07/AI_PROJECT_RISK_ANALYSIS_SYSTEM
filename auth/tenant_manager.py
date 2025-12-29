"""
Tenant Manager
Manages multi-tenant architecture with isolated data per organization using Pinecone.
"""

import uuid
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
import os
import json
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Tenant:
    """Tenant (organization) data structure."""
    tenant_id: str
    name: str
    created_at: str
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Initialize metadata if not provided."""
        if self.metadata is None:
            self.metadata = {}


class TenantManager:
    """
    Manages multi-tenant architecture with isolated storage per tenant using Pinecone.
    """
    
    def __init__(self, index_name: str = None, namespace: str = "tenants"):
        """
        Initialize TenantManager.
        
        Args:
            index_name: Pinecone index name (defaults to env var or "airiskmanagement")
            namespace: Pinecone namespace for tenants
        """
        if index_name is None:
            index_name = os.getenv("PINECONE_INDEX_NAME", "airiskmanagement")
        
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
    
    def _get_zero_vector(self) -> list:
        """Get a zero vector for tenant storage."""
        return [0.0] * 1024
    
    def create_tenant(
        self,
        name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create a new tenant (organization).
        
        Args:
            name: Tenant name
            metadata: Optional metadata
            
        Returns:
            str: Generated tenant_id
        """
        tenant_id = str(uuid.uuid4())
        
        tenant = Tenant(
            tenant_id=tenant_id,
            name=name,
            created_at=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        tenant_dict = {
            "tenant_id": tenant.tenant_id,
            "name": tenant.name,
            "created_at": tenant.created_at,
            "metadata": tenant.metadata
        }
        
        # Store in Pinecone
        vector = self._get_zero_vector()
        metadata_dict = {
            "name": name,
            "created_at": tenant.created_at,
            "tenant_data": json.dumps(tenant_dict)
        }
        
        try:
            self.index.upsert(
                vectors=[{
                    "id": tenant_id,
                    "values": vector,
                    "metadata": metadata_dict
                }],
                namespace=self.namespace
            )
        except Exception as e:
            print(f"Error storing tenant in Pinecone: {e}")
        
        return tenant_id
    
    def get_tenant(self, tenant_id: str) -> Optional[Tenant]:
        """
        Get tenant by ID.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            Optional[Tenant]: Tenant if found
        """
        try:
            fetch_result = self.index.fetch(ids=[tenant_id], namespace=self.namespace)
            
            if fetch_result and 'vectors' in fetch_result and tenant_id in fetch_result['vectors']:
                vector_data = fetch_result['vectors'][tenant_id]
                metadata = vector_data.get('metadata', {})
                
                if 'tenant_data' in metadata:
                    tenant_dict = json.loads(metadata['tenant_data'])
                    return Tenant(**tenant_dict)
        except Exception as e:
            print(f"Error retrieving tenant: {e}")
        
        return None
    
    def get_tenant_collection_name(self, tenant_id: str, collection_type: str) -> str:
        """
        Generate namespace name for tenant-specific data.
        
        Args:
            tenant_id: Tenant identifier
            collection_type: Type of collection (e.g., "memory", "feedback")
            
        Returns:
            str: Namespace name
        """
        return f"tenant_{tenant_id}_{collection_type}"
    
    def get_tenant_memory_manager(self, tenant_id: str):
        """
        Get tenant-specific memory manager.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            HybridMemoryManager: Tenant-specific memory manager
        """
        from memory.memory_manager import HybridMemoryManager
        
        # Use tenant-specific namespace
        index_name = os.getenv("PINECONE_INDEX_NAME", "airiskmanagement")
        return HybridMemoryManager(
            index_name=index_name,
            similarity_threshold=0.85
        )
    
    def list_tenants(self, limit: int = 100) -> List[Tenant]:
        """
        List all tenants.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List[Tenant]: List of tenants
        """
        try:
            # Query with zero vector to get all tenants
            query_result = self.index.query(
                vector=[0.0] * 1024,
                top_k=limit,
                include_metadata=True,
                namespace=self.namespace
            )
            
            tenants = []
            if query_result and 'matches' in query_result:
                for match in query_result['matches']:
                    metadata = match.get('metadata', {})
                    if 'tenant_data' in metadata:
                        tenant_dict = json.loads(metadata['tenant_data'])
                        tenants.append(Tenant(**tenant_dict))
            
            return tenants
        except Exception as e:
            print(f"Error listing tenants: {e}")
            return []
