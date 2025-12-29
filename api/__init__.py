"""
API Module
FastAPI endpoints for programmatic access to the risk management system.
"""

from .api_server import app, create_risk_analysis

__all__ = ["app", "create_risk_analysis"]

