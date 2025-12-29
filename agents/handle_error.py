"""
Error Handling Agent
Handles exceptions and ensures stable output even when errors occur.
"""

from typing import Dict, Any, TypedDict
from datetime import datetime


class State(TypedDict):
    """State dictionary for the workflow."""
    project_domain: str
    market_analysis: str
    risk_score: float
    risk_breakdown: Dict[str, Any]
    project_tracking: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list


def handle_error(state: State) -> State:
    """
    Handle errors and ensure stable output format.
    
    Args:
        state: Current workflow state that may contain errors
        
    Returns:
        State: State with error handling applied
    """
    error = state.get("error", "")
    
    if error:
        # If there's an error, create a minimal valid report structure
        if not state.get("report"):
            state["report"] = {
                "Executive Summary": {
                    "project_domain": state.get("project_domain", "Unknown"),
                    "overall_assessment": f"Analysis encountered an error: {error}",
                    "key_findings": [
                        "Error occurred during analysis",
                        "Please review the error message and try again"
                    ],
                    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                },
                "Risk Breakdown": {
                    "overall_risk_score": state.get("risk_score", 0),
                    "risk_level": "Unknown",
                    "error": error
                },
                "Project Tracking": {
                    "error": error
                },
                "Recommendations": {
                    "immediate_actions": [
                        "Review error message",
                        "Verify input parameters",
                        "Check system configuration"
                    ]
                },
                "Final Risk Score": {
                    "score": state.get("risk_score", 0),
                    "interpretation": "Unable to complete full analysis due to error",
                    "confidence_level": "low"
                }
            }
        
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"⚠ Error handled: {error}"
        ]
    else:
        # No error - workflow completed successfully
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            "✓ Workflow completed successfully"
        ]
    
    return state

