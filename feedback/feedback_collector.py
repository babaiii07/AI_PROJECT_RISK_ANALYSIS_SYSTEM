"""
Feedback Collector Module
Collects and stores actual project outcomes for self-learning and model improvement using Pinecone.
"""

import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
import os
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()


@dataclass
class OutcomeFeedback:
    """Structure for outcome feedback data."""
    project_id: str
    project_domain: str
    predicted_risk: float
    predicted_delay_probability: float
    predicted_cost_overrun: Optional[float] = None
    actual_outcome: str  # "on_time", "delayed", "cancelled", "over_budget", etc.
    actual_delay_days: Optional[int] = None
    cost_overrun_percent: Optional[float] = None
    actual_risk_events: Optional[List[str]] = None
    feedback_timestamp: Optional[str] = None
    user_id: Optional[str] = None
    organization_id: Optional[str] = None
    
    def __post_init__(self):
        """Set timestamp if not provided."""
        if self.feedback_timestamp is None:
            self.feedback_timestamp = datetime.now().isoformat()


class FeedbackCollector:
    """
    Collects and stores outcome feedback for continuous learning.
    Uses Pinecone for persistent storage with metadata.
    """
    
    def __init__(self, index_name: str = None, namespace: str = "feedback"):
        """
        Initialize the FeedbackCollector.
        
        Args:
            index_name: Pinecone index name (defaults to env var or "airiskmanagement")
            namespace: Pinecone namespace for feedback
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
        """Get a zero vector for feedback storage."""
        return [0.0] * 1024
    
    def submit_feedback(
        self,
        project_domain: str,
        predicted_risk: float,
        predicted_delay_probability: float,
        actual_outcome: str,
        predicted_cost_overrun: Optional[float] = None,
        actual_delay_days: Optional[int] = None,
        cost_overrun_percent: Optional[float] = None,
        actual_risk_events: Optional[List[str]] = None,
        user_id: Optional[str] = None,
        organization_id: Optional[str] = None
    ) -> str:
        """
        Submit outcome feedback for a project.
        
        Args:
            project_domain: Original project domain/description
            predicted_risk: Predicted risk score (0-100)
            predicted_delay_probability: Predicted delay probability (0-100)
            actual_outcome: Actual outcome category
            predicted_cost_overrun: Predicted cost overrun percentage
            actual_delay_days: Actual delay in days
            cost_overrun_percent: Actual cost overrun percentage
            actual_risk_events: List of actual risk events that occurred
            user_id: Optional user identifier
            organization_id: Optional organization identifier
            
        Returns:
            str: Generated project_id
        """
        project_id = str(uuid.uuid4())
        
        feedback = OutcomeFeedback(
            project_id=project_id,
            project_domain=project_domain,
            predicted_risk=predicted_risk,
            predicted_delay_probability=predicted_delay_probability,
            predicted_cost_overrun=predicted_cost_overrun,
            actual_outcome=actual_outcome,
            actual_delay_days=actual_delay_days,
            cost_overrun_percent=cost_overrun_percent,
            actual_risk_events=actual_risk_events or [],
            user_id=user_id,
            organization_id=organization_id
        )
        
        # Convert to dict and store in metadata
        feedback_dict = asdict(feedback)
        feedback_json = json.dumps(feedback_dict, indent=2)
        
        # Store in Pinecone
        vector = self._get_zero_vector()
        metadata = {
            "project_domain": project_domain,
            "predicted_risk": predicted_risk,
            "predicted_delay_probability": predicted_delay_probability,
            "actual_outcome": actual_outcome,
            "feedback_data": feedback_json,
            "timestamp": feedback.feedback_timestamp,
            "user_id": user_id or "anonymous",
            "organization_id": organization_id or "default"
        }
        
        if actual_delay_days is not None:
            metadata["actual_delay_days"] = actual_delay_days
        if cost_overrun_percent is not None:
            metadata["cost_overrun_percent"] = cost_overrun_percent
        if predicted_cost_overrun is not None:
            metadata["predicted_cost_overrun"] = predicted_cost_overrun
        
        try:
            self.index.upsert(
                vectors=[{
                    "id": project_id,
                    "values": vector,
                    "metadata": metadata
                }],
                namespace=self.namespace
            )
        except Exception as e:
            print(f"Error storing feedback in Pinecone: {e}")
        
        return project_id
    
    def get_feedback(self, project_id: str) -> Optional[OutcomeFeedback]:
        """
        Retrieve feedback by project_id.
        
        Args:
            project_id: Project identifier
            
        Returns:
            Optional[OutcomeFeedback]: Feedback data if found
        """
        try:
            fetch_result = self.index.fetch(ids=[project_id], namespace=self.namespace)
            
            if fetch_result and 'vectors' in fetch_result and project_id in fetch_result['vectors']:
                vector_data = fetch_result['vectors'][project_id]
                metadata = vector_data.get('metadata', {})
                
                if 'feedback_data' in metadata:
                    feedback_dict = json.loads(metadata['feedback_data'])
                    return OutcomeFeedback(**feedback_dict)
        except Exception as e:
            print(f"Error retrieving feedback: {e}")
        
        return None
    
    def get_all_feedback(
        self,
        organization_id: Optional[str] = None,
        limit: int = 100
    ) -> List[OutcomeFeedback]:
        """
        Get all feedback entries, optionally filtered by organization.
        
        Args:
            organization_id: Optional organization filter
            limit: Maximum number of results
            
        Returns:
            List[OutcomeFeedback]: List of feedback entries
        """
        try:
            # Query with metadata filter
            filter_dict = {}
            if organization_id:
                filter_dict["organization_id"] = organization_id
            
            # Use query with zero vector and metadata filter
            query_result = self.index.query(
                vector=[0.0] * 1024,
                top_k=limit,
                include_metadata=True,
                namespace=self.namespace,
                filter=filter_dict if filter_dict else None
            )
            
            feedback_list = []
            if query_result and 'matches' in query_result:
                for match in query_result['matches']:
                    metadata = match.get('metadata', {})
                    if 'feedback_data' in metadata:
                        feedback_dict = json.loads(metadata['feedback_data'])
                        feedback_list.append(OutcomeFeedback(**feedback_dict))
            
            return feedback_list
        except Exception as e:
            print(f"Error getting all feedback: {e}")
            return []
    
    def calculate_prediction_accuracy(self) -> Dict[str, Any]:
        """
        Calculate overall prediction accuracy metrics.
        
        Returns:
            Dict with accuracy statistics
        """
        all_feedback = self.get_all_feedback(limit=1000)
        
        if not all_feedback:
            return {
                "total_samples": 0,
                "risk_prediction_accuracy": 0.0,
                "delay_prediction_accuracy": 0.0,
                "cost_prediction_accuracy": 0.0
            }
        
        risk_errors = []
        delay_errors = []
        cost_errors = []
        
        for feedback in all_feedback:
            # Delay prediction error
            if feedback.actual_delay_days is not None and feedback.predicted_delay_probability is not None:
                # Convert delay days to probability (rough estimate)
                actual_delay_prob = min(100, feedback.actual_delay_days * 2)  # Rough conversion
                error = abs(actual_delay_prob - feedback.predicted_delay_probability)
                delay_errors.append(error)
            
            # Cost prediction error
            if feedback.cost_overrun_percent is not None and feedback.predicted_cost_overrun is not None:
                error = abs(feedback.cost_overrun_percent - feedback.predicted_cost_overrun)
                cost_errors.append(error)
        
        return {
            "total_samples": len(all_feedback),
            "risk_prediction_samples": len([f for f in all_feedback if f.actual_outcome]),
            "delay_prediction_accuracy": 1 - (sum(delay_errors) / len(delay_errors) / 100) if delay_errors else 0.0,
            "cost_prediction_accuracy": 1 - (sum(cost_errors) / len(cost_errors) / 100) if cost_errors else 0.0,
            "average_delay_error": sum(delay_errors) / len(delay_errors) if delay_errors else 0.0,
            "average_cost_error": sum(cost_errors) / len(cost_errors) if cost_errors else 0.0
        }
