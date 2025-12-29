"""
Scenario Simulator Agent
Performs what-if analysis and scenario simulation for risk assessment.
"""

from typing import Dict, Any, TypedDict, List
from langchain_core.messages import HumanMessage, SystemMessage
import sys
from pathlib import Path
import json

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_initializer import get_llm


class State(TypedDict):
    """State dictionary for the workflow."""
    project_domain: str
    base_risk_score: float
    base_delay_probability: float
    scenario_parameters: Dict[str, Any]
    scenario_results: List[Dict[str, Any]]
    error: str
    workflow_progress: list


def simulate_scenario(state: State) -> State:
    """
    Simulate what-if scenarios for risk assessment.
    
    Args:
        state: Current workflow state containing base predictions and scenario parameters
        
    Returns:
        State: Updated state with scenario_results
    """
    try:
        project_domain = state.get("project_domain", "")
        base_risk_score = state.get("base_risk_score", 50.0)
        base_delay_probability = state.get("base_delay_probability", 50.0)
        scenario_parameters = state.get("scenario_parameters", {})
        
        if not scenario_parameters:
            state["error"] = "Scenario parameters are required for simulation"
            return state
        
        llm = get_llm()
        
        system_prompt = """You are a scenario simulation expert specializing in risk assessment what-if analysis.
        Simulate how changes in project parameters affect risk scores and delay probabilities.
        
        Your response must be in valid JSON format with the following structure:
        {
            "scenario_name": "<text>",
            "scenario_parameters": {
                "budget_change_percent": <number>,
                "team_size_change": <number>,
                "timeline_change_days": <number>,
                "technology_stack_change": "<text>",
                "market_conditions_change": "<text>",
                ...
            },
            "simulated_risk_score": <0-100>,
            "simulated_delay_probability": <0-100>,
            "risk_score_delta": <number>,
            "delay_probability_delta": <number>,
            "impact_analysis": {
                "market_risk_impact": "<text>",
                "financial_risk_impact": "<text>",
                "technical_risk_impact": "<text>",
                "regulatory_risk_impact": "<text>",
                "operational_risk_impact": "<text>"
            },
            "trade_offs": [
                {
                    "trade_off": "<text>",
                    "benefit": "<text>",
                    "cost": "<text>",
                    "recommendation": "<text>"
                },
                ...
            ],
            "recommended_actions": ["<action1>", "<action2>", ...],
            "confidence": "<high/medium/low>"
        }"""
        
        user_prompt = f"""Simulate the following scenario for the project:
        
        Project Domain: {project_domain}
        
        Base Predictions:
        - Base Risk Score: {base_risk_score:.1f}/100
        - Base Delay Probability: {base_delay_probability:.1f}%
        
        Scenario Parameters:
        {json.dumps(scenario_parameters, indent=2)}
        
        Analyze how these parameter changes affect:
        1. Overall risk score
        2. Delay probability
        3. Risk category impacts
        4. Trade-offs and recommendations
        
        Provide a comprehensive scenario simulation with quantitative and qualitative analysis."""
        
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
        
        scenario_result = json.loads(response_text)
        
        # Update state
        current_results = state.get("scenario_results", [])
        current_results.append(scenario_result)
        state["scenario_results"] = current_results
        
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✓ Scenario simulation completed: {scenario_result.get('scenario_name', 'Unknown')}"
        ]
        
    except json.JSONDecodeError as e:
        state["error"] = f"Error parsing scenario simulation JSON: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Scenario simulation failed: JSON parsing error"
        ]
    except Exception as e:
        state["error"] = f"Error in scenario simulation: {str(e)}"
        state["workflow_progress"] = state.get("workflow_progress", []) + [
            f"✗ Scenario simulation failed: {str(e)}"
        ]
    
    return state


def simulate_multiple_scenarios(
    project_domain: str,
    base_risk_score: float,
    base_delay_probability: float,
    scenarios: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Simulate multiple scenarios in batch.
    
    Args:
        project_domain: Project description
        base_risk_score: Base risk score
        base_delay_probability: Base delay probability
        scenarios: List of scenario parameter dictionaries
        
    Returns:
        List[Dict]: List of scenario results
    """
    results = []
    
    for scenario_params in scenarios:
        state = {
            "project_domain": project_domain,
            "base_risk_score": base_risk_score,
            "base_delay_probability": base_delay_probability,
            "scenario_parameters": scenario_params,
            "scenario_results": [],
            "error": "",
            "workflow_progress": []
        }
        
        updated_state = simulate_scenario(state)
        
        if updated_state.get("scenario_results"):
            results.extend(updated_state["scenario_results"])
    
    return results

