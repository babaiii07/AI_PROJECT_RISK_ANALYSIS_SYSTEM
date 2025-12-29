"""
Financial Risk Analysis Agent
Analyzes financial risks including cost overruns, ROI, budget burn, and vendor dependencies.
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
    financial_analysis: Dict[str, Any]
    risk_score: float
    risk_breakdown: Dict[str, Any]
    project_tracking: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list


def analyze_finance(state: State) -> State:
    """
    Analyze financial risks for the project domain.
    Enhanced with Tavily web search for current financial data and best practices.
    
    Args:
        state: Current workflow state containing project_domain
        
    Returns:
        State: Updated state with financial_analysis
    """
    try:
        project_domain = state.get("project_domain", "")
        
        if not project_domain:
            state["error"] = "Project domain is required for financial analysis"
            return state
        
        llm = get_llm()
        
        # Get web search manager if available
        tavily_api_key = os.getenv("TAVILY_API_KEY") or state.get("tavily_api_key")
        web_search = get_web_search_manager(api_key=tavily_api_key)
        
        # Perform web searches for financial insights
        web_context = ""
        if web_search:
            try:
                search_queries = [
                    f"{project_domain} cost overrun prevention strategies",
                    f"{project_domain} budget management best practices",
                    f"{project_domain} vendor dependency risks",
                    f"{project_domain} ROI calculation project management"
                ]
                
                web_context = web_search.search_multiple_queries(
                    queries=search_queries,
                    max_results_per_query=3
                )
                
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    "✓ Web search completed for financial analysis"
                ]
            except Exception as e:
                web_context = f"Web search unavailable: {str(e)}"
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    f"⚠ Web search skipped: {str(e)}"
                ]
        else:
            state["workflow_progress"] = state.get("workflow_progress", []) + [
                "ℹ Web search not available (Tavily API key not set)"
            ]
        
        system_prompt = """You are a financial risk analyst specializing in project financial management.
        Analyze financial risks including cost overruns, ROI, budget burn rate, and vendor dependencies.
        Use web search results to inform your analysis with current best practices.
        
        Your response must be in valid JSON format with the following structure:
        {
            "cost_overrun_probability": <number between 0-100>,
            "cost_overrun_factors": [
                {"factor": "<text>", "impact": "<high/medium/low>", "probability": <0-100>},
                ...
            ],
            "roi_risk": {
                "estimated_roi": <number>,
                "roi_confidence": "<high/medium/low>",
                "roi_risks": ["<risk1>", "<risk2>", ...],
                "break_even_analysis": "<text>"
            },
            "budget_burn_estimation": {
                "monthly_burn_rate": "<text>",
                "budget_at_risk": <percentage 0-100>,
                "runway_estimate": "<text>",
                "critical_budget_milestones": ["<milestone1>", ...]
            },
            "vendor_dependency": {
                "vendor_count": <number>,
                "single_vendor_risk": <0-100>,
                "vendor_lock_in_risk": <0-100>,
                "vendor_risks": [
                    {"vendor_type": "<text>", "risk_level": "<high/medium/low>", "mitigation": "<text>"},
                    ...
                ]
            },
            "financial_health_score": <0-100>,
            "confidence_score": <0-100>,
            "assumptions": ["<assumption1>", "<assumption2>", ...]
        }"""
        
        web_search_section = f"\n\nWeb Search Context (Financial Best Practices):\n{web_context}\n" if web_context else ""
        
        user_prompt = f"""Analyze financial risks for the following project domain:
        
        Project Domain: {project_domain}
        {web_search_section}
        Provide a comprehensive financial risk analysis in structured JSON format.
        Include cost overrun probability, ROI risks, budget burn estimation, and vendor dependencies.
        If web search results are provided, incorporate relevant financial management insights."""
        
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
        
        financial_data = json.loads(response_text)
        
        # Update state
        state["financial_analysis"] = financial_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✓ Financial analysis completed (Health Score: {financial_data.get('financial_health_score', 0):.1f})"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing financial analysis JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Financial analysis failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in financial analysis: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Financial analysis failed: {str(e)}"
        ]
    
    return state

