"""
Explainability Engine
Provides detailed explanations for AI risk assessment decisions.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class DecisionTrace:
    """Tracks decision path through the workflow."""
    agent_name: str
    decision_point: str
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    reasoning: str
    confidence: float
    evidence_sources: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class ExplainabilityEngine:
    """
    Explainability engine for providing transparent AI decision explanations.
    """
    
    def __init__(self):
        """Initialize the explainability engine."""
        self.decision_trace: List[DecisionTrace] = []
    
    def add_decision_trace(
        self,
        agent_name: str,
        decision_point: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        reasoning: str,
        confidence: float,
        evidence_sources: Optional[List[str]] = None
    ):
        """
        Add a decision trace to the explanation.
        
        Args:
            agent_name: Name of the agent making the decision
            decision_point: Description of the decision point
            input_data: Input data to the agent
            output_data: Output data from the agent
            reasoning: Natural language reasoning
            confidence: Confidence level (0-1)
            evidence_sources: List of evidence sources used
        """
        trace = DecisionTrace(
            agent_name=agent_name,
            decision_point=decision_point,
            input_data=input_data,
            output_data=output_data,
            reasoning=reasoning,
            confidence=confidence,
            evidence_sources=evidence_sources or []
        )
        self.decision_trace.append(trace)
    
    def explain_risk_score(
        self,
        risk_breakdown: Dict[str, Any],
        feature_contributions: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Generate explanation for risk score calculation.
        
        Args:
            risk_breakdown: Risk breakdown dictionary
            feature_contributions: Optional feature contribution scores
            
        Returns:
            Dict with explanation
        """
        overall_score = risk_breakdown.get("overall_risk_score", 0)
        risk_categories = risk_breakdown.get("risk_categories", {})
        
        # Calculate category contributions
        category_contributions = {}
        total_weight = 0
        
        for category, details in risk_categories.items():
            if isinstance(details, dict):
                score = details.get("score", 0)
                weight = score / 100.0 if overall_score > 0 else 0
                category_contributions[category] = {
                    "score": score,
                    "weight": weight,
                    "contribution_percent": (score / 5.0) if overall_score > 0 else 0,  # Approximate
                    "description": details.get("description", ""),
                    "explanation": details.get("explanation", "")
                }
                total_weight += weight
        
        # Normalize contributions
        if total_weight > 0:
            for cat in category_contributions:
                category_contributions[cat]["contribution_percent"] = (
                    category_contributions[cat]["contribution_percent"] / total_weight * 100
                )
        
        # Generate natural language explanation
        top_contributors = sorted(
            category_contributions.items(),
            key=lambda x: x[1]["contribution_percent"],
            reverse=True
        )[:3]
        
        explanation_parts = [
            f"The overall risk score of {overall_score:.1f}/100 is calculated from multiple risk dimensions."
        ]
        
        for category, contrib in top_contributors:
            explanation_parts.append(
                f"{category.replace('_', ' ').title()} contributed {contrib['contribution_percent']:.1f}% "
                f"(score: {contrib['score']:.1f}/100) due to {contrib.get('explanation', contrib['description'])}."
            )
        
        return {
            "overall_score": overall_score,
            "calculation_method": "Weighted aggregation of risk categories",
            "category_contributions": category_contributions,
            "top_contributors": [
                {
                    "category": cat,
                    "contribution_percent": contrib["contribution_percent"],
                    "reason": contrib.get("explanation", contrib["description"])
                }
                for cat, contrib in top_contributors
            ],
            "natural_language_explanation": " ".join(explanation_parts),
            "feature_contributions": feature_contributions or {},
            "decision_trace": [self._trace_to_dict(t) for t in self.decision_trace]
        }
    
    def explain_decision_path(self) -> Dict[str, Any]:
        """
        Explain the decision path taken through the workflow.
        
        Returns:
            Dict with decision path explanation
        """
        if not self.decision_trace:
            return {
                "message": "No decision trace available",
                "path": []
            }
        
        path_explanation = []
        for i, trace in enumerate(self.decision_trace):
            path_explanation.append({
                "step": i + 1,
                "agent": trace.agent_name,
                "decision": trace.decision_point,
                "reasoning": trace.reasoning,
                "confidence": trace.confidence,
                "evidence": trace.evidence_sources
            })
        
        return {
            "total_steps": len(self.decision_trace),
            "path": path_explanation,
            "summary": f"Decision path involved {len(self.decision_trace)} agents: "
                      f"{', '.join([t.agent_name for t in self.decision_trace])}"
        }
    
    def explain_feature_importance(
        self,
        risk_breakdown: Dict[str, Any],
        project_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Explain which features/project characteristics most influenced the risk assessment.
        
        Args:
            risk_breakdown: Risk breakdown dictionary
            project_data: Original project data
            
        Returns:
            Dict with feature importance explanation
        """
        # Extract key features from project data
        features = {
            "timeline": project_data.get("timeline", ""),
            "budget": project_data.get("budget", ""),
            "team_size": project_data.get("team_size", ""),
            "technology_stack": project_data.get("technology_stack", ""),
            "complexity": project_data.get("complexity", "")
        }
        
        # Map features to risk categories
        feature_risk_mapping = {
            "timeline": "operational_risk",
            "budget": "financial_risk",
            "team_size": "operational_risk",
            "technology_stack": "technical_risk",
            "complexity": "technical_risk"
        }
        
        importance_scores = {}
        risk_categories = risk_breakdown.get("risk_categories", {})
        
        for feature, risk_category in feature_risk_mapping.items():
            if feature in features and features[feature]:
                category_data = risk_categories.get(risk_category, {})
                if isinstance(category_data, dict):
                    score = category_data.get("score", 0)
                    importance_scores[feature] = {
                        "importance": score / 100.0,
                        "affects_category": risk_category,
                        "value": features[feature],
                        "impact": "high" if score > 70 else "medium" if score > 40 else "low"
                    }
        
        # Sort by importance
        sorted_features = sorted(
            importance_scores.items(),
            key=lambda x: x[1]["importance"],
            reverse=True
        )
        
        return {
            "feature_importance": {
                feature: data for feature, data in sorted_features
            },
            "top_features": [
                {
                    "feature": feature,
                    "importance": data["importance"],
                    "impact": data["impact"],
                    "affects": data["affects_category"]
                }
                for feature, data in sorted_features[:5]
            ],
            "explanation": f"The assessment was most influenced by {sorted_features[0][0] if sorted_features else 'N/A'} "
                          f"which affects {sorted_features[0][1]['affects_category'] if sorted_features else 'N/A'} risk."
        }
    
    def _trace_to_dict(self, trace: DecisionTrace) -> Dict[str, Any]:
        """Convert DecisionTrace to dictionary."""
        return {
            "agent_name": trace.agent_name,
            "decision_point": trace.decision_point,
            "reasoning": trace.reasoning,
            "confidence": trace.confidence,
            "evidence_sources": trace.evidence_sources,
            "timestamp": trace.timestamp
        }
    
    def get_full_explanation(
        self,
        risk_breakdown: Dict[str, Any],
        project_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive explanation combining all explainability methods.
        
        Args:
            risk_breakdown: Risk breakdown dictionary
            project_data: Original project data
            
        Returns:
            Dict with full explanation
        """
        return {
            "risk_score_explanation": self.explain_risk_score(risk_breakdown),
            "decision_path": self.explain_decision_path(),
            "feature_importance": self.explain_feature_importance(risk_breakdown, project_data),
            "generated_at": datetime.now().isoformat()
        }
    
    def reset_trace(self):
        """Reset the decision trace."""
        self.decision_trace = []

