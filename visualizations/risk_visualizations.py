"""
Risk Visualization Utilities
Creates charts and visualizations for risk analysis.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict, Any, List, Optional


def create_risk_heatmap(risk_breakdown: Dict[str, Any]) -> go.Figure:
    """
    Create a risk heatmap showing risk scores by category.
    
    Args:
        risk_breakdown: Risk breakdown dictionary with risk categories
        
    Returns:
        go.Figure: Plotly figure object
    """
    risk_categories = risk_breakdown.get("risk_categories", {})
    
    if not risk_categories:
        # Return empty figure
        fig = go.Figure()
        fig.add_annotation(text="No risk data available", xref="paper", yref="paper", x=0.5, y=0.5)
        return fig
    
    # Extract category names and scores
    categories = []
    scores = []
    
    for category, details in risk_categories.items():
        if isinstance(details, dict):
            categories.append(category.replace("_", " ").title())
            scores.append(details.get("score", 0))
        else:
            categories.append(category.replace("_", " ").title())
            scores.append(details if isinstance(details, (int, float)) else 0)
    
    # Create heatmap data
    data = pd.DataFrame({
        "Category": categories,
        "Risk Score": scores
    })
    
    # Create color scale based on risk levels
    colors = []
    for score in scores:
        if score >= 70:
            colors.append("#e74c3c")  # Red - Critical
        elif score >= 40:
            colors.append("#f39c12")  # Orange - Medium
        else:
            colors.append("#27ae60")  # Green - Low
    
    fig = go.Figure(data=go.Bar(
        x=categories,
        y=scores,
        marker=dict(color=colors),
        text=[f"{s:.1f}" for s in scores],
        textposition="outside"
    ))
    
    fig.update_layout(
        title="Risk Score by Category",
        xaxis_title="Risk Category",
        yaxis_title="Risk Score (0-100)",
        yaxis=dict(range=[0, 100]),
        height=400,
        showlegend=False
    )
    
    return fig


def create_delay_gauge(delay_probability: float) -> go.Figure:
    """
    Create a gauge chart showing delay probability.
    
    Args:
        delay_probability: Delay probability (0-100)
        
    Returns:
        go.Figure: Plotly figure object
    """
    # Determine color based on delay probability
    if delay_probability >= 60:
        color = "red"
    elif delay_probability >= 40:
        color = "orange"
    else:
        color = "green"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=delay_probability,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Delay Probability (%)"},
        delta={'reference': 50},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, 40], 'color': "lightgray"},
                {'range': [40, 60], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 60
            }
        }
    ))
    
    fig.update_layout(height=300)
    
    return fig


def create_timeline_chart(project_tracking: Dict[str, Any]) -> go.Figure:
    """
    Create a timeline chart showing project risks over time.
    
    Args:
        project_tracking: Project tracking dictionary
        
    Returns:
        go.Figure: Plotly figure object
    """
    timeline_risks = project_tracking.get("timeline_risks", [])
    
    if not timeline_risks:
        fig = go.Figure()
        fig.add_annotation(text="No timeline risk data available", xref="paper", yref="paper", x=0.5, y=0.5)
        return fig
    
    # Extract risk data
    risk_factors = []
    probabilities = []
    impacts = []
    
    for risk in timeline_risks:
        if isinstance(risk, dict):
            risk_factors.append(risk.get("risk_factor", "Unknown"))
            probabilities.append(risk.get("probability", 0))
            impact = risk.get("impact", "medium")
            # Convert impact to numeric for visualization
            impact_map = {"high": 3, "medium": 2, "low": 1}
            impacts.append(impact_map.get(impact.lower(), 2))
    
    fig = go.Figure(data=go.Scatter(
        x=probabilities,
        y=impacts,
        mode='markers+text',
        text=risk_factors,
        textposition="top center",
        marker=dict(
            size=[p * 2 for p in probabilities],
            color=probabilities,
            colorscale='Reds',
            showscale=True,
            colorbar=dict(title="Probability")
        )
    ))
    
    fig.update_layout(
        title="Timeline Risk Analysis",
        xaxis_title="Probability (%)",
        yaxis_title="Impact Level",
        yaxis=dict(tickmode='array', tickvals=[1, 2, 3], ticktext=['Low', 'Medium', 'High']),
        height=500
    )
    
    return fig


def create_risk_breakdown_chart(risk_breakdown: Dict[str, Any]) -> go.Figure:
    """
    Create a pie chart showing risk breakdown by category.
    
    Args:
        risk_breakdown: Risk breakdown dictionary
        
    Returns:
        go.Figure: Plotly figure object
    """
    risk_categories = risk_breakdown.get("risk_categories", {})
    
    if not risk_categories:
        fig = go.Figure()
        fig.add_annotation(text="No risk data available", xref="paper", yref="paper", x=0.5, y=0.5)
        return fig
    
    labels = []
    values = []
    
    for category, details in risk_categories.items():
        labels.append(category.replace("_", " ").title())
        if isinstance(details, dict):
            values.append(details.get("score", 0))
        else:
            values.append(details if isinstance(details, (int, float)) else 0)
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        textinfo='label+percent',
        textposition='outside'
    )])
    
    fig.update_layout(
        title="Risk Breakdown by Category",
        height=400
    )
    
    return fig

