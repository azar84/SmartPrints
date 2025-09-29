"""
Agents router for SmartPrints API Gateway.

Handles agent management endpoints including status monitoring,
configuration, and direct execution for testing.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import get_logger, log_agent_activity
from services.shared.database import DatabaseManager
from services.shared.auth import AuthManager
from services.shared.monitoring import MetricsCollector

# Import dependency functions from dependencies module
from dependencies import get_db_manager, get_auth_manager

logger = get_logger(__name__)
router = APIRouter()


class AgentInfo(BaseModel):
    """Agent information model."""
    
    id: str = Field(description="Agent identifier")
    name: str = Field(description="Agent name")
    status: str = Field(description="Agent status")
    version: str = Field(description="Agent version")
    capabilities: List[str] = Field(description="Agent capabilities")
    avg_processing_time: float = Field(description="Average processing time")
    success_rate: float = Field(description="Success rate")


class AgentDetail(BaseModel):
    """Detailed agent information."""
    
    id: str = Field(description="Agent identifier")
    name: str = Field(description="Agent name")
    description: str = Field(description="Agent description")
    status: str = Field(description="Agent status")
    version: str = Field(description="Agent version")
    capabilities: List[str] = Field(description="Agent capabilities")
    configuration: Dict[str, Any] = Field(description="Agent configuration")
    metrics: Dict[str, Any] = Field(description="Agent metrics")
    last_updated: datetime = Field(description="Last update timestamp")


class AgentExecutionRequest(BaseModel):
    """Request model for direct agent execution."""
    
    project_id: str = Field(description="Project identifier")
    input_data: Dict[str, Any] = Field(description="Input data for agent")
    options: Optional[Dict[str, Any]] = Field(default=None, description="Execution options")


class AgentExecutionResponse(BaseModel):
    """Response model for agent execution."""
    
    execution_id: str = Field(description="Execution identifier")
    agent_id: str = Field(description="Agent identifier")
    status: str = Field(description="Execution status")
    result: Optional[Dict[str, Any]] = Field(default=None, description="Execution result")
    processing_time: float = Field(description="Processing time")
    started_at: datetime = Field(description="Start timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Completion timestamp")


# Agent definitions
AGENT_DEFINITIONS = {
    "A1-Zoning": {
        "name": "Zoning Analysis Agent",
        "description": "Analyzes zoning constraints and calculates buildable envelopes",
        "capabilities": [
            "document_parsing",
            "zoning_analysis",
            "constraint_calculation",
            "envelope_generation",
            "validation"
        ],
        "port": 8001,
        "health_endpoint": "/health"
    },
    "A2-SiteLayout": {
        "name": "Site Layout Agent",
        "description": "Positions building mass and designs site circulation",
        "capabilities": [
            "mass_positioning",
            "circulation_design",
            "site_optimization",
            "parking_layout"
        ],
        "port": 8002,
        "health_endpoint": "/health"
    },
    "A3-FloorPlans": {
        "name": "Floor Plans Agent",
        "description": "Packs rooms into footprints and optimizes circulation",
        "capabilities": [
            "room_packing",
            "circulation_optimization",
            "dimension_calculation",
            "adjacency_analysis"
        ],
        "port": 8003,
        "health_endpoint": "/health"
    },
    "A4-Openings": {
        "name": "Doors & Windows Agent",
        "description": "Calculates opening sizes and positions with code compliance",
        "capabilities": [
            "opening_calculation",
            "egress_analysis",
            "daylight_optimization",
            "code_compliance"
        ],
        "port": 8004,
        "health_endpoint": "/health"
    },
    "A5-Kitchen": {
        "name": "Kitchen Agent",
        "description": "Optimizes cabinet runs and appliance placement",
        "capabilities": [
            "cabinet_optimization",
            "appliance_placement",
            "work_triangle",
            "mep_coordination"
        ],
        "port": 8005,
        "health_endpoint": "/health"
    },
    "A6-Baths": {
        "name": "Bathrooms Agent",
        "description": "Optimizes bathroom layouts and fixture placement",
        "capabilities": [
            "bathroom_layout",
            "fixture_placement",
            "accessibility_compliance",
            "mep_coordination"
        ],
        "port": 8006,
        "health_endpoint": "/health"
    },
    "A7-Stairs": {
        "name": "Stairs Agent",
        "description": "Designs stair geometry and ensures code compliance",
        "capabilities": [
            "stair_geometry",
            "code_compliance",
            "accessibility_design",
            "structural_coordination"
        ],
        "port": 8007,
        "health_endpoint": "/health"
    },
    "A8-MEP": {
        "name": "MEP Agent",
        "description": "Basic mechanical, electrical, and plumbing layout",
        "capabilities": [
            "mechanical_layout",
            "electrical_design",
            "plumbing_coordination",
            "system_optimization"
        ],
        "port": 8008,
        "health_endpoint": "/health"
    },
    "A9-Structure": {
        "name": "Structure Agent",
        "description": "Calculates bearing paths and structural elements",
        "capabilities": [
            "bearing_analysis",
            "joist_direction",
            "lintel_sizing",
            "structural_optimization"
        ],
        "port": 8009,
        "health_endpoint": "/health"
    },
    "A10-Elevations": {
        "name": "Elevations Agent",
        "description": "Generates 2D elevations and sections from 3D mass",
        "capabilities": [
            "elevation_generation",
            "section_creation",
            "vector_graphics",
            "cad_export"
        ],
        "port": 8010,
        "health_endpoint": "/health"
    },
    "A11-QA": {
        "name": "QA Agent",
        "description": "Runs rule engine validation and compliance checking",
        "capabilities": [
            "rule_validation",
            "compliance_checking",
            "quality_assurance",
            "report_generation"
        ],
        "port": 8011,
        "health_endpoint": "/health"
    },
    "A12-Sheets": {
        "name": "Sheet Set Agent",
        "description": "Generates layered CAD files and PDF deliverables",
        "capabilities": [
            "cad_generation",
            "pdf_export",
            "sheet_organization",
            "deliverable_packaging"
        ],
        "port": 8012,
        "health_endpoint": "/health"
    }
}


@router.get("/", response_model=List[AgentInfo])
async def list_agents(
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> List[AgentInfo]:
    """List all available agents and their status."""
    try:
        agents = []
        
        for agent_id, definition in AGENT_DEFINITIONS.items():
            # Get metrics from database
            metrics_query = "SELECT * FROM agent_metrics WHERE agent_id = :agent_id"
            metrics = await db.fetch_one(metrics_query, {"agent_id": agent_id})
            
            if not metrics:
                # Create default metrics if not found
                metrics = {
                    "request_count": 0,
                    "success_count": 0,
                    "failure_count": 0,
                    "avg_processing_time": 0.0
                }
            
            # Calculate success rate
            total_requests = metrics["request_count"]
            success_rate = metrics["success_count"] / total_requests if total_requests > 0 else 1.0
            
            # Determine status (in real implementation, check actual service health)
            agent_status = "healthy"  # Mock status
            
            if status_filter and agent_status != status_filter:
                continue
            
            agents.append(AgentInfo(
                id=agent_id,
                name=definition["name"],
                status=agent_status,
                version="1.0.0",
                capabilities=definition["capabilities"],
                avg_processing_time=metrics["avg_processing_time"],
                success_rate=success_rate
            ))
        
        return agents
        
    except Exception as e:
        logger.error(f"Failed to list agents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list agents: {str(e)}"
        )


@router.get("/{agent_id}", response_model=AgentDetail)
async def get_agent(
    agent_id: str,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> AgentDetail:
    """Get detailed information about a specific agent."""
    try:
        if agent_id not in AGENT_DEFINITIONS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent {agent_id} not found"
            )
        
        definition = AGENT_DEFINITIONS[agent_id]
        
        # Get metrics from database
        metrics_query = "SELECT * FROM agent_metrics WHERE agent_id = :agent_id"
        metrics = await db.fetch_one(metrics_query, {"agent_id": agent_id})
        
        if not metrics:
            metrics = {
                "request_count": 0,
                "success_count": 0,
                "failure_count": 0,
                "avg_processing_time": 0.0
            }
        
        # Calculate success rate
        total_requests = metrics["request_count"]
        success_rate = metrics["success_count"] / total_requests if total_requests > 0 else 1.0
        
        # Mock configuration (in real implementation, get from agent service)
        configuration = {
            "max_processing_time": 300,
            "min_confidence_threshold": 0.7,
            "enable_ai_analysis": True,
            "enable_manual_override": True,
            "cache_ttl_hours": 24,
            "max_cache_size": 1000
        }
        
        return AgentDetail(
            id=agent_id,
            name=definition["name"],
            description=definition["description"],
            status="healthy",  # Mock status
            version="1.0.0",
            capabilities=definition["capabilities"],
            configuration=configuration,
            metrics={
                "total_requests": metrics["request_count"],
                "successful_requests": metrics["success_count"],
                "failed_requests": metrics["failure_count"],
                "average_processing_time": metrics["avg_processing_time"],
                "success_rate": success_rate
            },
            last_updated=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get agent: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent: {str(e)}"
        )


@router.post("/{agent_id}/execute", response_model=AgentExecutionResponse)
async def execute_agent(
    agent_id: str,
    request: AgentExecutionRequest,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> AgentExecutionResponse:
    """Execute a specific agent directly (for testing/debugging)."""
    try:
        if agent_id not in AGENT_DEFINITIONS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent {agent_id} not found"
            )
        
        definition = AGENT_DEFINITIONS[agent_id]
        execution_id = f"exec_{agent_id}_{datetime.utcnow().timestamp()}"
        
        # Update metrics
        update_metrics_query = """
        UPDATE agent_metrics 
        SET request_count = request_count + 1, last_updated = :updated_at
        WHERE agent_id = :agent_id
        """
        await db.execute(update_metrics_query, {
            "agent_id": agent_id,
            "updated_at": datetime.utcnow()
        })
        
        # In a real implementation, this would call the actual agent service
        # For now, we'll simulate the execution
        
        start_time = datetime.utcnow()
        
        # Simulate processing time based on agent type
        processing_time = 30.0 if agent_id == "A1-Zoning" else 45.0
        
        # Mock execution result
        result = {
            "status": "completed",
            "confidence_score": 0.85,
            "processing_time": processing_time,
            "artifacts": [f"artifact_{agent_id}_1", f"artifact_{agent_id}_2"]
        }
        
        # Update success metrics
        success_metrics_query = """
        UPDATE agent_metrics 
        SET success_count = success_count + 1, 
            avg_processing_time = (avg_processing_time * (request_count - 1) + :processing_time) / request_count,
            last_updated = :updated_at
        WHERE agent_id = :agent_id
        """
        await db.execute(success_metrics_query, {
            "agent_id": agent_id,
            "processing_time": processing_time,
            "updated_at": datetime.utcnow()
        })
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="agent_execution",
            project_id=request.project_id,
            details={"agent_id": agent_id, "execution_id": execution_id}
        )
        
        return AgentExecutionResponse(
            execution_id=execution_id,
            agent_id=agent_id,
            status="completed",
            result=result,
            processing_time=processing_time,
            started_at=start_time,
            completed_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to execute agent: {e}")
        
        # Update failure metrics
        failure_metrics_query = """
        UPDATE agent_metrics 
        SET failure_count = failure_count + 1, last_updated = :updated_at
        WHERE agent_id = :agent_id
        """
        await db.execute(failure_metrics_query, {
            "agent_id": agent_id,
            "updated_at": datetime.utcnow()
        })
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to execute agent: {str(e)}"
        )


@router.get("/{agent_id}/health")
async def check_agent_health(
    agent_id: str,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """Check the health status of a specific agent."""
    try:
        if agent_id not in AGENT_DEFINITIONS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent {agent_id} not found"
            )
        
        definition = AGENT_DEFINITIONS[agent_id]
        
        # In a real implementation, this would make an HTTP request to the agent service
        # For now, we'll return mock health data
        
        return {
            "agent_id": agent_id,
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "uptime": "24h 15m 30s",  # Mock uptime
            "memory_usage": "256MB",  # Mock memory usage
            "cpu_usage": "15%",  # Mock CPU usage
            "last_request": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to check agent health: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check agent health: {str(e)}"
        )


@router.get("/{agent_id}/metrics")
async def get_agent_metrics(
    agent_id: str,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """Get detailed metrics for a specific agent."""
    try:
        if agent_id not in AGENT_DEFINITIONS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent {agent_id} not found"
            )
        
        # Get metrics from database
        metrics_query = "SELECT * FROM agent_metrics WHERE agent_id = :agent_id"
        metrics = await db.fetch_one(metrics_query, {"agent_id": agent_id})
        
        if not metrics:
            metrics = {
                "request_count": 0,
                "success_count": 0,
                "failure_count": 0,
                "avg_processing_time": 0.0
            }
        
        # Calculate additional metrics
        total_requests = metrics["request_count"]
        success_rate = metrics["success_count"] / total_requests if total_requests > 0 else 1.0
        failure_rate = metrics["failure_count"] / total_requests if total_requests > 0 else 0.0
        
        return {
            "agent_id": agent_id,
            "total_requests": total_requests,
            "successful_requests": metrics["success_count"],
            "failed_requests": metrics["failure_count"],
            "success_rate": success_rate,
            "failure_rate": failure_rate,
            "average_processing_time": metrics["avg_processing_time"],
            "last_updated": metrics.get("last_updated", datetime.utcnow()).isoformat(),
            "performance_trends": {
                "requests_per_hour": total_requests / 24,  # Mock calculation
                "avg_response_time": metrics["avg_processing_time"],
                "error_rate": failure_rate
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get agent metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent metrics: {str(e)}"
        )
