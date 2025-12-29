"""
Technology Risk Analysis Agent
Analyzes technology risks including stack maturity, scalability, security, and vendor lock-in.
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
    tech_analysis: Dict[str, Any]
    risk_score: float
    risk_breakdown: Dict[str, Any]
    project_tracking: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list


def analyze_tech(state: State) -> State:
    """
    Analyze technology risks for the project domain.
    Enhanced with Tavily web search for current technology trends and vulnerabilities.
    
    Args:
        state: Current workflow state containing project_domain
        
    Returns:
        State: Updated state with tech_analysis
    """
    try:
        project_domain = state.get("project_domain", "")
        
        if not project_domain:
            state["error"] = "Project domain is required for technology analysis"
            return state
        
        llm = get_llm()
        
        # Get web search manager if available
        tavily_api_key = os.getenv("TAVILY_API_KEY") or state.get("tavily_api_key")
        web_search = get_web_search_manager(api_key=tavily_api_key)
        
        # Perform web searches for technology insights
        web_context = ""
        if web_search:
            try:
                search_queries = [
                    f"{project_domain} technology stack security vulnerabilities 2024",
                    f"{project_domain} scalability challenges",
                    f"{project_domain} vendor lock-in risks",
                    f"{project_domain} technology maturity assessment"
                ]
                
                web_context = web_search.search_multiple_queries(
                    queries=search_queries,
                    max_results_per_query=3
                )
                
                state["workflow_progress"] = state.get("workflow_progress", []) + [
                    "✓ Web search completed for technology analysis"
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
        
        system_prompt = """You are a technology risk analyst specializing in software architecture and infrastructure.
        Analyze technology risks including stack maturity, scalability, security vulnerabilities, and vendor lock-in.
        Use web search results to inform your analysis with current technology trends and known vulnerabilities.
        
        Your response must be in valid JSON format with the following structure:
        {
            "stack_maturity": {
                "maturity_score": <0-100>,
                "maturity_level": "<emerging/mature/legacy>",
                "technology_risks": [
                    {"technology": "<text>", "risk_level": "<high/medium/low>", "reason": "<text>"},
                    ...
                ],
                "recommendations": ["<rec1>", "<rec2>", ...]
            },
            "scalability": {
                "scalability_score": <0-100>,
                "scalability_concerns": ["<concern1>", "<concern2>", ...],
                "bottlenecks": [
                    {"component": "<text>", "impact": "<high/medium/low>", "mitigation": "<text>"},
                    ...
                ],
                "growth_capacity": "<text>"
            },
            "security_vulnerabilities": {
                "security_score": <0-100>,
                "vulnerability_count": <number>,
                "critical_vulnerabilities": [
                    {"vulnerability": "<text>", "severity": "<critical/high/medium/low>", "mitigation": "<text>"},
                    ...
                ],
                "compliance_risks": ["<risk1>", "<risk2>", ...],
                "security_recommendations": ["<rec1>", "<rec2>", ...]
            },
            "vendor_lock_in": {
                "lock_in_score": <0-100>,
                "vendor_dependencies": [
                    {"vendor": "<text>", "dependency_level": "<high/medium/low>", "risk": "<text>"},
                    ...
                ],
                "migration_difficulty": "<text>",
                "mitigation_strategies": ["<strategy1>", "<strategy2>", ...]
            },
            "overall_tech_risk_score": <0-100>,
            "confidence_score": <0-100>,
            "assumptions": ["<assumption1>", "<assumption2>", ...]
        }"""
        
        web_search_section = f"\n\nWeb Search Context (Technology Trends & Vulnerabilities):\n{web_context}\n" if web_context else ""
        
        user_prompt = f"""Analyze technology risks for the following project domain:
        
        Project Domain: {project_domain}
        {web_search_section}
        Provide a comprehensive technology risk analysis in structured JSON format.
        Include stack maturity, scalability, security vulnerabilities, and vendor lock-in risks.
        If web search results are provided, incorporate relevant technology insights and known vulnerabilities."""
        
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
        
        tech_data = json.loads(response_text)
        
        # Update state
        state["tech_analysis"] = tech_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✓ Technology analysis completed (Tech Risk Score: {tech_data.get('overall_tech_risk_score', 0):.1f})"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing technology analysis JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Technology analysis failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in technology analysis: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Technology analysis failed: {str(e)}"
        ]
    
    return state

