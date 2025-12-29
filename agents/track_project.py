"""
Project Tracking Agent
Evaluates project progress and delay probability based on risk assessment.
"""

from typing import Dict, Any, TypedDict
from langchain_core.messages import HumanMessage, SystemMessage
import sys
from pathlib import Path
import json
import os

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_initializer import get_llm
from utils.web_search import get_web_search_manager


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


def track_project(state: State) -> State:
    """
    Evaluate project progress and delay probability.
    Enhanced with Tavily web search for project management best practices.
    
    Args:
        state: Current workflow state containing risk_score and risk_breakdown
        
    Returns:
        State: Updated state with project_tracking
    """
    try:
        project_domain = state.get("project_domain", "")
        risk_score = state.get("risk_score", 50.0)
        risk_breakdown = state.get("risk_breakdown", {})
        
        llm = get_llm()
        
        # Get web search manager if available
        tavily_api_key = os.getenv("TAVILY_API_KEY") or state.get("tavily_api_key")
        web_search = get_web_search_manager(api_key=tavily_api_key)
        
        # Perform web searches for project management insights
        web_context = ""
        if web_search:
            try:
                search_queries = [
                    f"{project_domain} project delay prevention strategies",
                    f"{project_domain} project timeline risk management",
                    f"project critical path analysis best practices 2024"
                ]
                
                web_context = web_search.search_multiple_queries(
                    queries=search_queries,
                    max_results_per_query=3
                )
                
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    "✓ Web search completed for project tracking"
                ]
            except Exception as e:
                web_context = f"Web search unavailable: {str(e)}"
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    f"⚠ Web search skipped: {str(e)}"
                ]
        
        system_prompt = """You are a project management expert specializing in risk-based project tracking.
        Evaluate project progress, timeline risks, and delay probability based on risk assessment.
        Use web search results to inform your analysis with current project management best practices.
        
        Your response must be in valid JSON format with the following structure:
        {
            "progress_assessment": "<text description>",
            "delay_probability": <number between 0-100>,
            "timeline_risks": [
                {"risk_factor": "<text>", "impact": "<high/medium/low>", "probability": <0-100>},
                ...
            ],
            "critical_path_analysis": "<text>",
            "recommended_actions": [
                "<action 1>",
                "<action 2>",
                ...
            ],
            "project_health": "<healthy/at_risk/critical>"
        }"""
        
        web_search_section = f"\n\nWeb Search Context (Project Management Best Practices):\n{web_context}\n" if web_context else ""
        
        user_prompt = f"""Evaluate project progress and delay probability for the following:
        
        Project Domain: {project_domain}
        Overall Risk Score: {risk_score:.1f}
        Risk Breakdown: {json.dumps(risk_breakdown, indent=2)}
        {web_search_section}
        Provide a structured JSON response with project tracking information.
        If web search results are provided, incorporate relevant project management insights."""
        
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
        
        tracking_data = json.loads(response_text)
        
        # Update state
        state["project_tracking"] = tracking_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✓ Project tracking completed (Delay Probability: {tracking_data.get('delay_probability', 0):.1f}%)"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing project tracking JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Project tracking failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in project tracking: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Project tracking failed: {str(e)}"
        ]
    
    return state

