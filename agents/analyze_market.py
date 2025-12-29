"""
Market Analysis Agent
Analyzes market trends and risk indicators for a given project domain.
"""

from typing import Dict, Any, TypedDict, Optional
from langchain_core.messages import HumanMessage, SystemMessage
import sys
from pathlib import Path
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


def analyze_market(state: State) -> State:
    """
    Analyze market trends and risk indicators for the project domain.
    Enhanced with Tavily web search for current and accurate information.
    
    Args:
        state: Current workflow state containing project_domain
        
    Returns:
        State: Updated state with market_analysis
    """
    try:
        project_domain = state.get("project_domain", "")
        
        if not project_domain:
            state["error"] = "Project domain is required for market analysis"
            return state
        
        llm = get_llm()
        
        # Get web search manager if available
        tavily_api_key = os.getenv("TAVILY_API_KEY") or state.get("tavily_api_key")
        web_search = get_web_search_manager(api_key=tavily_api_key)
        
        # Perform web searches for enhanced information
        web_context = ""
        if web_search:
            try:
                search_queries = [
                    f"{project_domain} market trends 2024",
                    f"{project_domain} industry risks and challenges",
                    f"{project_domain} competitive landscape",
                    f"{project_domain} regulatory compliance requirements"
                ]
                
                web_context = web_search.search_multiple_queries(
                    queries=search_queries,
                    max_results_per_query=3
                )
                
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    "✓ Web search completed for market analysis"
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
        
        system_prompt = """You are an expert market analyst specializing in project risk assessment.
        Analyze market trends, competitive landscape, and risk indicators for the given project domain.
        Use the provided web search results to enhance your analysis with current, real-world data.
        Provide a comprehensive analysis focusing on:
        1. Current market conditions (use web search data when available)
        2. Industry trends and disruptions (cite recent examples from web search)
        3. Competitive landscape (reference actual competitors if found)
        4. Regulatory and compliance risks (use current regulatory information)
        5. Market volatility indicators (incorporate recent market data)
        
        Be formal, structured, and data-driven in your analysis.
        When web search results are provided, prioritize and cite that information."""
        
        web_search_section = f"\n\nWeb Search Context:\n{web_context}\n" if web_context else ""
        
        user_prompt = f"""Analyze the market trends and risk indicators for the following project domain:
        
        Project Domain: {project_domain}
        {web_search_section}
        Provide a detailed market analysis that will be used for risk scoring.
        If web search results were provided, incorporate the most relevant information into your analysis."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = llm.invoke(messages)
        market_analysis = response.content
        
        # Update state
        state["market_analysis"] = market_analysis
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            "✓ Market analysis completed"
        ]
        
    except Exception as e:
        state["error"] = f"Error in market analysis: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Market analysis failed: {str(e)}"
        ]
    
    return state

