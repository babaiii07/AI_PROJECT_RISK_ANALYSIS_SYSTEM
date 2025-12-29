"""
Risk Scoring Agent
Computes formal risk scores and mitigation strategies based on market analysis.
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


def score_risk(state: State) -> State:
    """
    Compute formal risk scores and mitigation strategies.
    Enhanced with Tavily web search and integrates market, financial, and tech analyses.
    
    Args:
        state: Current workflow state containing market_analysis, financial_analysis, tech_analysis
        
    Returns:
        State: Updated state with risk_score and risk_breakdown
    """
    try:
        market_analysis = state.get("market_analysis", "")
        financial_analysis = state.get("financial_analysis", {})
        tech_analysis = state.get("tech_analysis", {})
        project_domain = state.get("project_domain", "")
        
        if not market_analysis:
            state["error"] = "Market analysis is required for risk scoring"
            return state
        
        llm = get_llm()
        
        # Get web search manager if available
        tavily_api_key = os.getenv("TAVILY_API_KEY") or state.get("tavily_api_key")
        web_search = get_web_search_manager(api_key=tavily_api_key)
        
        # Perform web searches for risk mitigation strategies
        web_context = ""
        if web_search:
            try:
                search_queries = [
                    f"{project_domain} risk mitigation strategies best practices",
                    f"{project_domain} project risk management frameworks",
                    f"{project_domain} common project failures and how to avoid them"
                ]
                
                web_context = web_search.search_multiple_queries(
                    queries=search_queries,
                    max_results_per_query=3
                )
                
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    "✓ Web search completed for risk scoring"
                ]
            except Exception as e:
                web_context = f"Web search unavailable: {str(e)}"
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    f"⚠ Web search skipped: {str(e)}"
                ]
        
        system_prompt = """You are a risk assessment specialist. Based on market, financial, and technology analyses,
        compute formal risk scores (0-100 scale) and provide detailed risk breakdown with explainability.
        Use web search results to inform mitigation strategies with current best practices.
        
        Your response must be in valid JSON format with the following structure:
        {
            "overall_risk_score": <number between 0-100>,
            "risk_categories": {
                "market_risk": {"score": <0-100>, "description": "<text>", "explanation": "<text>"},
                "technical_risk": {"score": <0-100>, "description": "<text>", "explanation": "<text>"},
                "financial_risk": {"score": <0-100>, "description": "<text>", "explanation": "<text>"},
                "regulatory_risk": {"score": <0-100>, "description": "<text>", "explanation": "<text>"},
                "operational_risk": {"score": <0-100>, "description": "<text>", "explanation": "<text>"}
            },
            "mitigation_strategies": [
                {"strategy": "<text>", "priority": "<high/medium/low>", "rationale": "<text>"},
                ...
            ],
            "risk_level": "<low/medium/high/critical>",
            "explainability": {
                "score_calculation_method": "<text>",
                "key_factors": ["<factor1>", "<factor2>", ...],
                "confidence_level": "<high/medium/low>",
                "assumptions": ["<assumption1>", "<assumption2>", ...]
            }
        }"""
        
        web_search_section = f"\n\nWeb Search Context (Risk Mitigation Best Practices):\n{web_context}\n" if web_context else ""
        financial_section = f"\n\nFinancial Analysis:\n{json.dumps(financial_analysis, indent=2)}\n" if financial_analysis else ""
        tech_section = f"\n\nTechnology Analysis:\n{json.dumps(tech_analysis, indent=2)}\n" if tech_analysis else ""
        
        user_prompt = f"""Based on the following analyses, compute comprehensive risk scores and mitigation strategies:
        
        Project Domain: {project_domain}
        
        Market Analysis:
        {market_analysis}
        {financial_section}
        {tech_section}
        {web_search_section}
        Provide a structured JSON response with risk scores, mitigation strategies, and explainability.
        Integrate insights from all three analyses (market, financial, technology).
        If web search results are provided, incorporate proven mitigation strategies from the search results."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = llm.invoke(messages)
        response_text = response.content
        
        # Extract JSON from response (handle markdown code blocks if present)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        risk_data = json.loads(response_text)
        
        # Update state
        state["risk_score"] = risk_data.get("overall_risk_score", 50.0)
        state["risk_breakdown"] = risk_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✓ Risk scoring completed (Score: {state['risk_score']:.1f})"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing risk score JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Risk scoring failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in risk scoring: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Risk scoring failed: {str(e)}"
        ]
    
    return state

