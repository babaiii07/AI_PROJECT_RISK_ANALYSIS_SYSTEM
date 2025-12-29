"""
Outcome Analyzer Agent
Compares predictions vs actual outcomes to identify model biases and improve accuracy.
"""

from typing import Dict, Any, TypedDict
from langchain_core.messages import HumanMessage, SystemMessage
import sys
from pathlib import Path
import json

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_initializer import get_llm
from feedback.feedback_collector import FeedbackCollector


class State(TypedDict):
    """State dictionary for the workflow."""
    project_domain: str
    predicted_risk: float
    predicted_delay_probability: float
    actual_outcome: str
    outcome_analysis: Dict[str, Any]
    error: str
    workflow_progress: list


def analyze_outcome(state: State) -> State:
    """
    Analyze prediction vs actual outcome to identify biases and improve model.
    
    Args:
        state: Current workflow state containing predictions and actual outcomes
        
    Returns:
        State: Updated state with outcome_analysis
    """
    try:
        project_domain = state.get("project_domain", "")
        predicted_risk = state.get("predicted_risk", 0)
        predicted_delay_probability = state.get("predicted_delay_probability", 0)
        actual_outcome = state.get("actual_outcome", "")
        
        if not actual_outcome:
            state["error"] = "Actual outcome is required for outcome analysis"
            return state
        
        llm = get_llm()
        
        # Get historical feedback for context
        feedback_collector = FeedbackCollector()
        accuracy_stats = feedback_collector.calculate_prediction_accuracy()
        
        system_prompt = """You are a prediction accuracy analyst specializing in risk assessment models.
        Analyze the gap between predicted and actual outcomes to identify model biases, 
        calibration issues, and areas for improvement.
        
        Your response must be in valid JSON format with the following structure:
        {
            "prediction_accuracy": <0-1>,
            "risk_prediction_error": <number>,
            "delay_prediction_error": <number>,
            "bias_detected": [
                {
                    "dimension": "<market/financial/technical/regulatory/operational>",
                    "bias_type": "<overestimation/underestimation>",
                    "severity": "<high/medium/low>",
                    "evidence": "<text>"
                },
                ...
            ],
            "calibration_issues": [
                {
                    "metric": "<risk_score/delay_probability/cost_overrun>",
                    "issue": "<text>",
                    "recommended_adjustment": "<text>"
                },
                ...
            ],
            "recommended_model_adjustments": [
                {
                    "adjustment": "<text>",
                    "rationale": "<text>",
                    "priority": "<high/medium/low>",
                    "expected_impact": "<text>"
                },
                ...
            ],
            "confidence_recalibration": {
                "current_confidence": "<high/medium/low>",
                "recommended_confidence": "<high/medium/low>",
                "reason": "<text>"
            },
            "risk_weight_adjustments": {
                "market_risk_weight": <0-1>,
                "financial_risk_weight": <0-1>,
                "technical_risk_weight": <0-1>,
                "regulatory_risk_weight": <0-1>,
                "operational_risk_weight": <0-1>,
                "rationale": "<text>"
            },
            "lessons_learned": ["<lesson1>", "<lesson2>", ...]
        }"""
        
        user_prompt = f"""Analyze the prediction accuracy for the following project:
        
        Project Domain: {project_domain}
        
        Predictions:
        - Predicted Risk Score: {predicted_risk:.1f}/100
        - Predicted Delay Probability: {predicted_delay_probability:.1f}%
        
        Actual Outcome: {actual_outcome}
        
        Historical Accuracy Statistics:
        {json.dumps(accuracy_stats, indent=2)}
        
        Provide a comprehensive analysis identifying:
        1. Prediction errors and their magnitude
        2. Detected biases in risk dimensions
        3. Calibration issues
        4. Recommended model adjustments
        5. Risk weight adjustments based on actual outcomes
        6. Lessons learned for future predictions"""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = llm.invoke(messages)
        response_text = response.content
        
        # Extract JSON from response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        analysis_data = json.loads(response_text)
        
        # Update state
        state["outcome_analysis"] = analysis_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✓ Outcome analysis completed (Accuracy: {analysis_data.get('prediction_accuracy', 0)*100:.1f}%)"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing outcome analysis JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Outcome analysis failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in outcome analysis: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Outcome analysis failed: {str(e)}"
        ]
    
    return state

