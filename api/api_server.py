"""
FastAPI Server
Provides REST API endpoints for the risk management system.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from workflow.workflow_builder import build_workflow, get_initial_state
from memory.memory_manager import HybridMemoryManager

app = FastAPI(
    title="AI Project Risk Management API",
    description="Enterprise-grade agentic AI-powered Project Risk Intelligence Platform",
    version="2.0.0"
)

security = HTTPBearer()

# Initialize components
workflow = build_workflow()
memory_manager = HybridMemoryManager()


class RiskAnalysisRequest(BaseModel):
    """Request model for risk analysis."""
    project_domain: str = Field(..., description="Project domain to analyze")
    tavily_api_key: Optional[str] = Field(None, description="Optional Tavily API key")


class RiskAnalysisResponse(BaseModel):
    """Response model for risk analysis."""
    success: bool
    report: Dict[str, Any]
    memory_type: str
    workflow_progress: list


def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Verify API key (placeholder for future implementation).
    
    Args:
        credentials: HTTP bearer credentials
        
    Returns:
        bool: True if authorized
    """
    # For now, accept any token (implement proper auth later)
    return True


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AI Project Risk Management API",
        "version": "2.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "memory_stats": memory_manager.get_stats()
    }


@app.post("/analyze", response_model=RiskAnalysisResponse)
async def create_risk_analysis(
    request: RiskAnalysisRequest,
    authorized: bool = Depends(verify_api_key)
):
    """
    Create a risk analysis for a project domain.
    
    Args:
        request: Risk analysis request
        authorized: Authorization dependency
        
    Returns:
        RiskAnalysisResponse: Analysis results
    """
    try:
        project_domain = request.project_domain
        
        if not project_domain:
            raise HTTPException(status_code=400, detail="project_domain is required")
        
        # Check memory first
        cached_response, memory_type = memory_manager.retrieve(project_domain)
        
        if cached_response:
            return RiskAnalysisResponse(
                success=True,
                report=cached_response,
                memory_type=memory_type,
                workflow_progress=["Retrieved from memory"]
            )
        
        # Run workflow
        initial_state = get_initial_state(
            project_domain,
            tavily_api_key=request.tavily_api_key or os.getenv("TAVILY_API_KEY")
        )
        
        final_state = workflow.invoke(initial_state)
        
        # Get report
        report = final_state.get("report", {})
        workflow_progress = final_state.get("workflow_progress", [])
        
        if not report:
            raise HTTPException(status_code=500, detail="Failed to generate report")
        
        # Store in memory
        memory_manager.store(project_domain, report)
        
        return RiskAnalysisResponse(
            success=True,
            report=report,
            memory_type="none",
            workflow_progress=workflow_progress
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/memory/stats")
async def get_memory_stats(authorized: bool = Depends(verify_api_key)):
    """
    Get memory statistics.
    
    Args:
        authorized: Authorization dependency
        
    Returns:
        Dict: Memory statistics
    """
    return memory_manager.get_stats()


@app.get("/memory/search")
async def search_memory(
    query: str,
    top_k: int = 5,
    authorized: bool = Depends(verify_api_key)
):
    """
    Search for similar queries in memory.
    
    Args:
        query: Search query
        top_k: Number of results
        authorized: Authorization dependency
        
    Returns:
        List: Similar queries
    """
    return memory_manager.search_similar(query, top_k)

