"""
Enhanced Workflow Builder Module
Constructs and configures the LangGraph workflow with conditional routing and all agents.
"""

from langgraph.graph import StateGraph, END
from typing import Dict, Any, TypedDict, Literal
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.analyze_market import analyze_market
from agents.analyze_finance import analyze_finance
from agents.analyze_tech import analyze_tech
from agents.score_risk import score_risk
from agents.track_project import track_project
from agents.crisis_management import crisis_management
from agents.schedule_optimizer import schedule_optimizer
from agents.generate_report import generate_report
from agents.handle_error import handle_error


class State(TypedDict, total=False):
    """Enhanced state dictionary for the workflow."""
    project_domain: str
    market_analysis: str
    financial_analysis: Dict[str, Any]
    tech_analysis: Dict[str, Any]
    risk_score: float
    risk_breakdown: Dict[str, Any]
    project_tracking: Dict[str, Any]
    crisis_plan: Dict[str, Any]
    schedule_optimization: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list
    tavily_api_key: str
    memory_type: str  # Track memory hit type


def route_to_schedule_check(state: State) -> State:
    """
    Pass-through node for routing to schedule check.
    
    Args:
        state: Current workflow state
        
    Returns:
        State: Unchanged state
    """
    return state


def should_trigger_crisis(state: State) -> str:
    """
    Conditional routing function: Check if risk score > 75.
    
    Args:
        state: Current workflow state
        
    Returns:
        Next node to execute
    """
    risk_score = state.get("risk_score", 0)
    if risk_score > 75:
        return "crisis_management"
    return "route_to_schedule_check"


def route_to_schedule_check(state: State) -> State:
    """
    Pass-through node for routing to schedule check.
    
    Args:
        state: Current workflow state
        
    Returns:
        State: Unchanged state
    """
    return state


def should_optimize_schedule(state: State) -> str:
    """
    Conditional routing function: Check if delay probability > 60%.
    
    Args:
        state: Current workflow state
        
    Returns:
        Next node to execute
    """
    project_tracking = state.get("project_tracking", {})
    delay_probability = project_tracking.get("delay_probability", 0)
    if delay_probability > 60:
        return "schedule_optimizer"
    return "generate_report"


def build_workflow() -> StateGraph:
    """
    Build and configure the enhanced LangGraph workflow with conditional routing.
    
    Returns:
        StateGraph: Configured workflow graph ready for execution
    """
    # Create the workflow graph
    workflow = StateGraph(State)
    
    # Add all nodes (agents)
    # Parallel analysis agents
    workflow.add_node("analyze_market", analyze_market)
    workflow.add_node("analyze_finance", analyze_finance)
    workflow.add_node("analyze_tech", analyze_tech)
    
    # Sequential processing agents
    workflow.add_node("score_risk", score_risk)
    workflow.add_node("track_project", track_project)
    
    # Conditional agents
    workflow.add_node("crisis_management", crisis_management)
    workflow.add_node("schedule_optimizer", schedule_optimizer)
    
    # Routing node
    workflow.add_node("route_to_schedule_check", route_to_schedule_check)
    
    # Final agents
    workflow.add_node("generate_report", generate_report)
    workflow.add_node("handle_error", handle_error)
    
    # Define the entry point - start with parallel analysis
    workflow.set_entry_point("analyze_market")
    
    # Parallel execution: market, finance, and tech analysis can run in parallel
    # (In practice, LangGraph will execute them sequentially unless we use async)
    workflow.add_edge("analyze_market", "analyze_finance")
    workflow.add_edge("analyze_finance", "analyze_tech")
    
    # After all analyses, score the risk
    workflow.add_edge("analyze_tech", "score_risk")
    
    # After risk scoring, track the project
    workflow.add_edge("score_risk", "track_project")
    
    # Conditional routing based on risk score
    workflow.add_conditional_edges(
        "track_project",
        should_trigger_crisis,
        {
            "crisis_management": "crisis_management",
            "route_to_schedule_check": "route_to_schedule_check"
        }
    )
    
    # After crisis management (if triggered), route to schedule check
    workflow.add_edge("crisis_management", "route_to_schedule_check")
    
    # Conditional routing based on delay probability
    workflow.add_conditional_edges(
        "route_to_schedule_check",
        should_optimize_schedule,
        {
            "schedule_optimizer": "schedule_optimizer",
            "generate_report": "generate_report"
        }
    )
    
    # After schedule optimization (if triggered), generate report
    workflow.add_edge("schedule_optimizer", "generate_report")
    
    # Final error handling and end
    workflow.add_edge("generate_report", "handle_error")
    workflow.add_edge("handle_error", END)
    
    # Compile the workflow
    app = workflow.compile()
    
    return app


def get_initial_state(project_domain: str, tavily_api_key: str = None) -> State:
    """
    Create initial state for the workflow.
    
    Args:
        project_domain: The project domain to analyze
        tavily_api_key: Optional Tavily API key
        
    Returns:
        State: Initial state dictionary
    """
    return {
        "project_domain": project_domain,
        "market_analysis": "",
        "financial_analysis": {},
        "tech_analysis": {},
        "risk_score": 0.0,
        "risk_breakdown": {},
        "project_tracking": {},
        "crisis_plan": {},
        "schedule_optimization": {},
        "report": {},
        "error": "",
        "workflow_progress": [],
        "tavily_api_key": tavily_api_key,
        "memory_type": "none"
    }
