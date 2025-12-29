"""
Role-Based Access Control (RBAC) System
Manages users, roles, and permissions for multi-tenant SaaS using Pinecone.
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid
import os
import json
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()


class Permission(Enum):
    """Permission types."""
    VIEW_REPORTS = "view_reports"
    CREATE_ANALYSIS = "create_analysis"
    EXPORT_REPORTS = "export_reports"
    MANAGE_USERS = "manage_users"
    MANAGE_TENANT = "manage_tenant"
    VIEW_ANALYTICS = "view_analytics"
    MANAGE_API_KEYS = "manage_api_keys"
    AUDIT_LOGS = "audit_logs"


class Role(Enum):
    """Role definitions with permissions."""
    ADMIN = "admin"
    PROJECT_MANAGER = "project_manager"
    VIEWER = "viewer"
    AUDITOR = "auditor"


# Role-Permission mappings
ROLE_PERMISSIONS: Dict[Role, Set[Permission]] = {
    Role.ADMIN: {
        Permission.VIEW_REPORTS,
        Permission.CREATE_ANALYSIS,
        Permission.EXPORT_REPORTS,
        Permission.MANAGE_USERS,
        Permission.MANAGE_TENANT,
        Permission.VIEW_ANALYTICS,
        Permission.MANAGE_API_KEYS,
        Permission.AUDIT_LOGS
    },
    Role.PROJECT_MANAGER: {
        Permission.VIEW_REPORTS,
        Permission.CREATE_ANALYSIS,
        Permission.EXPORT_REPORTS,
        Permission.VIEW_ANALYTICS
    },
    Role.VIEWER: {
        Permission.VIEW_REPORTS
    },
    Role.AUDITOR: {
        Permission.VIEW_REPORTS,
        Permission.VIEW_ANALYTICS,
        Permission.AUDIT_LOGS
    }
}


@dataclass
class User:
    """User data structure."""
    user_id: str
    email: str
    tenant_id: str
    role: Role
    created_at: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has a specific permission."""
        user_permissions = ROLE_PERMISSIONS.get(self.role, set())
        return permission in user_permissions


class RBACManager:
    """
    Manages Role-Based Access Control for multi-tenant system using Pinecone.
    """
    
    def __init__(self, index_name: str = None, namespace: str = "users"):
        """
        Initialize RBAC Manager.
        
        Args:
            index_name: Pinecone index name (defaults to env var or "airiskmanagement")
            namespace: Pinecone namespace for users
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
        """Get a zero vector for user storage."""
        return [0.0] * 1024
    
    def create_user(
        self,
        email: str,
        tenant_id: str,
        role: Role = Role.VIEWER,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create a new user.
        
        Args:
            email: User email
            tenant_id: Tenant identifier
            role: User role
            metadata: Optional metadata
            
        Returns:
            str: Generated user_id
        """
        user_id = str(uuid.uuid4())
        
        user = User(
            user_id=user_id,
            email=email,
            tenant_id=tenant_id,
            role=role,
            created_at=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        user_dict = {
            "user_id": user.user_id,
            "email": user.email,
            "tenant_id": user.tenant_id,
            "role": user.role.value,
            "created_at": user.created_at,
            "metadata": user.metadata
        }
        
        # Store in Pinecone
        vector = self._get_zero_vector()
        metadata_dict = {
            "email": email,
            "tenant_id": tenant_id,
            "role": role.value,
            "user_data": json.dumps(user_dict)
        }
        
        try:
            self.index.upsert(
                vectors=[{
                    "id": user_id,
                    "values": vector,
                    "metadata": metadata_dict
                }],
                namespace=self.namespace
            )
        except Exception as e:
            print(f"Error storing user in Pinecone: {e}")
        
        return user_id
    
    def get_user(self, user_id: str) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User identifier
            
        Returns:
            Optional[User]: User if found
        """
        try:
            fetch_result = self.index.fetch(ids=[user_id], namespace=self.namespace)
            
            if fetch_result and 'vectors' in fetch_result and user_id in fetch_result['vectors']:
                vector_data = fetch_result['vectors'][user_id]
                metadata = vector_data.get('metadata', {})
                
                if 'user_data' in metadata:
                    user_dict = json.loads(metadata['user_data'])
                    user_dict["role"] = Role(user_dict["role"])
                    return User(**user_dict)
        except Exception as e:
            print(f"Error retrieving user: {e}")
        
        return None
    
    def get_user_by_email(self, email: str, tenant_id: str) -> Optional[User]:
        """
        Get user by email and tenant.
        
        Args:
            email: User email
            tenant_id: Tenant identifier
            
        Returns:
            Optional[User]: User if found
        """
        try:
            # Query with metadata filter
            query_result = self.index.query(
                vector=[0.0] * 1024,
                top_k=1,
                include_metadata=True,
                namespace=self.namespace,
                filter={"email": email, "tenant_id": tenant_id}
            )
            
            if query_result and 'matches' in query_result and len(query_result['matches']) > 0:
                match = query_result['matches'][0]
                metadata = match.get('metadata', {})
                
                if 'user_data' in metadata:
                    user_dict = json.loads(metadata['user_data'])
                    user_dict["role"] = Role(user_dict["role"])
                    return User(**user_dict)
        except Exception as e:
            print(f"Error retrieving user by email: {e}")
        
        return None
    
    def check_permission(
        self,
        user_id: str,
        permission: Permission
    ) -> bool:
        """
        Check if user has a specific permission.
        
        Args:
            user_id: User identifier
            permission: Permission to check
            
        Returns:
            bool: True if user has permission
        """
        user = self.get_user(user_id)
        if not user:
            return False
        
        return user.has_permission(permission)
    
    def list_users(self, tenant_id: str, limit: int = 100) -> List[User]:
        """
        List users for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            limit: Maximum number of results
            
        Returns:
            List[User]: List of users
        """
        try:
            # Query with metadata filter
            query_result = self.index.query(
                vector=[0.0] * 1024,
                top_k=limit,
                include_metadata=True,
                namespace=self.namespace,
                filter={"tenant_id": tenant_id}
            )
            
            users = []
            if query_result and 'matches' in query_result:
                for match in query_result['matches']:
                    metadata = match.get('metadata', {})
                    if 'user_data' in metadata:
                        user_dict = json.loads(metadata['user_data'])
                        user_dict["role"] = Role(user_dict["role"])
                        users.append(User(**user_dict))
            
            return users
        except Exception as e:
            print(f"Error listing users: {e}")
            return []
    
    def update_user_role(
        self,
        user_id: str,
        new_role: Role
    ) -> bool:
        """
        Update user role.
        
        Args:
            user_id: User identifier
            new_role: New role
            
        Returns:
            bool: True if successful
        """
        try:
            user = self.get_user(user_id)
            if not user:
                return False
            
            # Update user data
            user.role = new_role
            user_dict = {
                "user_id": user.user_id,
                "email": user.email,
                "tenant_id": user.tenant_id,
                "role": new_role.value,
                "created_at": user.created_at,
                "metadata": user.metadata
            }
            
            # Update in Pinecone
            vector = self._get_zero_vector()
            metadata_dict = {
                "email": user.email,
                "tenant_id": user.tenant_id,
                "role": new_role.value,
                "user_data": json.dumps(user_dict)
            }
            
            self.index.upsert(
                vectors=[{
                    "id": user_id,
                    "values": vector,
                    "metadata": metadata_dict
                }],
                namespace=self.namespace
            )
            return True
        except Exception as e:
            print(f"Error updating user role: {e}")
            return False
