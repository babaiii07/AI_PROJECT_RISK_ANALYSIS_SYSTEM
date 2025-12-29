"""
Report Generation Agent
Produces a structured JSON-like report consolidating all analysis results.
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
    risk_score: float
    risk_breakdown: Dict[str, Any]
    project_tracking: Dict[str, Any]
    report: Dict[str, Any]
    error: str
    workflow_progress: list


def generate_report(state: State) -> State:
    """
    Generate a structured JSON report consolidating all analysis results.
    
    Args:
        state: Current workflow state containing all analysis data
        
    Returns:
        State: Updated state with final report
    """
    try:
        project_domain = state.get("project_domain", "")
        market_analysis = state.get("market_analysis", "")
        financial_analysis = state.get("financial_analysis", {})
        tech_analysis = state.get("tech_analysis", {})
        risk_score = state.get("risk_score", 50.0)
        risk_breakdown = state.get("risk_breakdown", {})
        project_tracking = state.get("project_tracking", {})
        crisis_plan = state.get("crisis_plan", {})
        schedule_optimization = state.get("schedule_optimization", {})
        
        llm = get_llm()
        
        system_prompt = """You are a senior risk management consultant. Generate a comprehensive,
        professional report consolidating all risk analysis findings including market, financial, and technology analyses.
        
        Your response must be in valid JSON format with the following structure:
        {
            "Executive Summary": {
                "project_domain": "<text>",
                "overall_assessment": "<text>",
                "key_findings": ["<finding 1>", "<finding 2>", ...],
                "generated_at": "<timestamp>"
            },
            "Risk Breakdown": {
                "overall_risk_score": <number>,
                "risk_level": "<text>",
                "risk_categories": { ... },
                "mitigation_strategies": [ ... ],
                "explainability": { ... }
            },
            "Project Tracking": {
                "progress_assessment": "<text>",
                "delay_probability": <number>,
                "project_health": "<text>",
                "timeline_risks": [ ... ]
            },
            "Financial Analysis": {
                "summary": "<text>",
                "key_metrics": { ... }
            },
            "Technology Analysis": {
                "summary": "<text>",
                "key_risks": [ ... ]
            },
            "Recommendations": {
                "immediate_actions": ["<action 1>", ...],
                "short_term_actions": ["<action 1>", ...],
                "long_term_actions": ["<action 1>", ...],
                "priority_focus_areas": ["<area 1>", ...]
            },
            "Final Risk Score": {
                "score": <number>,
                "interpretation": "<text>",
                "confidence_level": "<high/medium/low>"
            },
            "Predictions": {
                "30_day_risk": "<text>",
                "60_day_risk": "<text>",
                "90_day_risk": "<text>"
            }
        }"""
        
        financial_section = f"\n\nFinancial Analysis:\n{json.dumps(financial_analysis, indent=2)}\n" if financial_analysis else ""
        tech_section = f"\n\nTechnology Analysis:\n{json.dumps(tech_analysis, indent=2)}\n" if tech_analysis else ""
        crisis_section = f"\n\nCrisis Management Plan (if applicable):\n{json.dumps(crisis_plan, indent=2)}\n" if crisis_plan else ""
        schedule_section = f"\n\nSchedule Optimization Plan (if applicable):\n{json.dumps(schedule_optimization, indent=2)}\n" if schedule_optimization else ""
        
        user_prompt = f"""Generate a comprehensive risk management report for:
        
        Project Domain: {project_domain}
        
        Market Analysis:
        {market_analysis}
        {financial_section}
        {tech_section}
        
        Risk Score: {risk_score:.1f}
        Risk Breakdown: {json.dumps(risk_breakdown, indent=2)}
        
        Project Tracking: {json.dumps(project_tracking, indent=2)}
        {crisis_section}
        {schedule_section}
        
        Create a formal, structured JSON report with all sections. Include predictions for 30, 60, and 90 days.
        Integrate insights from market, financial, and technology analyses."""
        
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
        
        report_data = json.loads(response_text)
        
        # Add metadata
        report_data["Executive Summary"]["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report_data["Executive Summary"]["project_domain"] = project_domain
        
        # Update state
        state["report"] = report_data
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            "✓ Report generation completed"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing report JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Report generation failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in report generation: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Report generation failed: {str(e)}"
        ]
    
    return state

