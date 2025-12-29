"""
Schedule Optimization Agent
Triggered when delay_probability > 60%. Provides timeline compression and resource reallocation strategies.
"""

from typing import Dict, Any, TypedDict
from langchain_core.messages import HumanMessage, SystemMessage
import sys
from pathlib import Path
import json
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_initializer import get_llm


class State(TypedDict):
    """State dictionary for the workflow."""
    project_domain: str
    market_analysis: str
    financial_analysis: Dict[str, Any]
    tech_analysis: Dict[str, Any]
    risk_score: float
    risk_breakdown: Dict[str, Any]
    project_tracking: Dict[str, Any]
    schedule_optimization: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list


def schedule_optimizer(state: State) -> State:
    """
    Generate schedule optimization plan for projects with high delay probability (>60%).
    
    Args:
        state: Current workflow state containing project tracking data
        
    Returns:
        State: Updated state with schedule_optimization
    """
    try:
        project_domain = state.get("project_domain", "")
        project_tracking = state.get("project_tracking", {})
        delay_probability = project_tracking.get("delay_probability", 0)
        risk_breakdown = state.get("risk_breakdown", {})
        
        llm = get_llm()
        
        system_prompt = """You are a project schedule optimization expert specializing in timeline compression
        and resource reallocation for at-risk projects. Generate strategies to recover schedule delays
        while managing risk trade-offs.
        
        Your response must be in valid JSON format with the following structure:
        {
            "delay_analysis": {
                "current_delay_probability": <0-100>,
                "estimated_delay_days": <number>,
                "critical_path_impact": "<text>",
                "root_causes": ["<cause1>", "<cause2>", ...]
            },
            "timeline_compression_strategies": [
                {
                    "strategy": "<text>",
                    "time_savings_days": <number>,
                    "risk_trade_off": "<text>",
                    "resource_impact": "<text>",
                    "feasibility": "<high/medium/low>",
                    "implementation_steps": ["<step1>", "<step2>", ...]
                },
                ...
            ],
            "resource_reallocation": {
                "current_resource_constraints": ["<constraint1>", ...],
                "reallocation_options": [
                    {
                        "resource_type": "<text>",
                        "from_activity": "<text>",
                        "to_activity": "<text>",
                        "impact": "<text>",
                        "risk_level": "<high/medium/low>"
                    },
                    ...
                ],
                "additional_resources_needed": [
                    {"resource": "<text>", "quantity": "<text>", "cost_impact": "<text>"},
                    ...
                ]
            },
            "fast_tracking_options": [
                {
                    "activity_pair": "<text>",
                    "overlap_days": <number>,
                    "risk_increase": "<text>",
                    "recommendation": "<text>"
                },
                ...
            ],
            "crashing_options": [
                {
                    "activity": "<text>",
                    "compression_days": <number>,
                    "cost_increase": "<text>",
                    "resource_requirements": "<text>",
                    "recommendation": "<text>"
                },
                ...
            ],
            "risk_trade_offs": [
                {
                    "optimization": "<text>",
                    "time_saved": "<text>",
                    "risk_added": "<text>",
                    "mitigation": "<text>"
                },
                ...
            ],
            "optimized_schedule": {
                "original_timeline": "<text>",
                "optimized_timeline": "<text>",
                "time_reduction": "<text>",
                "new_delay_probability": <0-100>,
                "confidence": "<high/medium/low>"
            },
            "implementation_plan": {
                "phase_1": {
                    "duration": "<text>",
                    "actions": ["<action1>", ...],
                    "success_criteria": ["<criteria1>", ...]
                },
                "phase_2": {
                    "duration": "<text>",
                    "actions": ["<action1>", ...],
                    "success_criteria": ["<criteria1>", ...]
                }
            },
            "monitoring_metrics": [
                {"metric": "<text>", "target": "<value>", "frequency": "<text>"},
                ...
            ]
        }"""
        
        user_prompt = f"""Generate a schedule optimization plan for the following project with high delay probability:
        
        Project Domain: {project_domain}
        Delay Probability: {delay_probability:.1f}% (HIGH RISK)
        
        Project Tracking Data: {json.dumps(project_tracking, indent=2)}
        
        Risk Breakdown: {json.dumps(risk_breakdown, indent=2)}
        
        Create a comprehensive schedule optimization plan with timeline compression strategies, resource reallocation
        options, fast-tracking and crashing alternatives, and risk trade-off analysis. Focus on actionable strategies
        that can reduce delay probability while managing associated risks."""
        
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
        
        optimization_data = json.loads(response_text)
        
        # Add metadata
        optimization_data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        optimization_data["trigger_condition"] = f"Delay probability {delay_probability:.1f}% > 60%"
        
        # Update state
        state["schedule_optimization"] = optimization_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"⏱️ Schedule optimization plan generated (Delay Probability: {delay_probability:.1f}%)"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing schedule optimization JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Schedule optimization failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in schedule optimization: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Schedule optimization failed: {str(e)}"
        ]
    
    return state

