"""
Crisis Management Agent
Triggered when risk_score > 75. Provides emergency mitigation and containment strategies.
"""

from typing import Dict, Any, TypedDict
from langchain_core.messages import HumanMessage, SystemMessage
import sys
from pathlib import Path
import json
from datetime import datetime, timedelta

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
    crisis_plan: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list


def crisis_management(state: State) -> State:
    """
    Generate crisis management plan for high-risk projects (risk_score > 75).
    
    Args:
        state: Current workflow state containing risk assessment
        
    Returns:
        State: Updated state with crisis_plan
    """
    try:
        project_domain = state.get("project_domain", "")
        risk_score = state.get("risk_score", 0)
        risk_breakdown = state.get("risk_breakdown", {})
        market_analysis = state.get("market_analysis", "")
        financial_analysis = state.get("financial_analysis", {})
        tech_analysis = state.get("tech_analysis", {})
        
        llm = get_llm()
        
        system_prompt = """You are a crisis management expert specializing in high-risk project recovery.
        Generate an emergency mitigation and containment plan for projects with critical risk levels.
        Focus on immediate actions, risk containment, and executive-level recommendations.
        
        Your response must be in valid JSON format with the following structure:
        {
            "crisis_level": "<critical/high>",
            "risk_summary": "<text>",
            "immediate_actions_24h": [
                {"action": "<text>", "priority": "<critical/high>", "owner": "<role>", "timeline": "<hours>"},
                ...
            ],
            "risk_containment_strategy": {
                "containment_approach": "<text>",
                "critical_risks_to_contain": [
                    {"risk": "<text>", "containment_action": "<text>", "success_criteria": "<text>"},
                    ...
                ],
                "escalation_path": "<text>"
            },
            "executive_recommendations": [
                {"recommendation": "<text>", "impact": "<high/medium/low>", "urgency": "<immediate/short-term>"},
                ...
            ],
            "communication_plan": {
                "stakeholders_to_notify": ["<stakeholder1>", ...],
                "communication_timeline": "<text>",
                "key_messages": ["<message1>", "<message2>", ...]
            },
            "recovery_roadmap": {
                "phase_1_immediate": {
                    "duration": "<text>",
                    "objectives": ["<obj1>", ...],
                    "success_metrics": ["<metric1>", ...]
                },
                "phase_2_short_term": {
                    "duration": "<text>",
                    "objectives": ["<obj1>", ...],
                    "success_metrics": ["<metric1>", ...]
                }
            },
            "decision_points": [
                {"decision": "<text>", "deadline": "<date>", "stakeholders": ["<role1>", ...]},
                ...
            ],
            "contingency_plans": [
                {"scenario": "<text>", "trigger": "<condition>", "response": "<text>"},
                ...
            ]
        }"""
        
        user_prompt = f"""Generate a crisis management plan for the following high-risk project:
        
        Project Domain: {project_domain}
        Risk Score: {risk_score:.1f}/100 (CRITICAL)
        
        Risk Breakdown: {json.dumps(risk_breakdown, indent=2)}
        
        Market Analysis: {market_analysis[:500]}...
        
        Financial Analysis: {json.dumps(financial_analysis, indent=2) if financial_analysis else "N/A"}
        
        Technology Analysis: {json.dumps(tech_analysis, indent=2) if tech_analysis else "N/A"}
        
        Create an emergency mitigation and containment plan with immediate actions, risk containment strategies,
        executive recommendations, and a recovery roadmap. Focus on actionable, time-bound interventions."""
        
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
        
        crisis_data = json.loads(response_text)
        
        # Add metadata
        crisis_data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        crisis_data["trigger_condition"] = f"Risk score {risk_score:.1f} > 75"
        
        # Update state
        state["crisis_plan"] = crisis_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"🚨 Crisis management plan generated (Risk Score: {risk_score:.1f})"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing crisis management JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Crisis management failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in crisis management: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Crisis management failed: {str(e)}"
        ]
    
    return state

