"""
WebSocket Test Router for SmartPrints API Gateway.

Provides endpoints to test WebSocket functionality and trigger real-time events.
"""

import sys
from pathlib import Path
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import get_logger
from services.shared.websocket import websocket_manager

logger = get_logger(__name__)
router = APIRouter()


class TestWorkflowRequest(BaseModel):
    """Request model for testing workflow events."""
    
    project_id: str = Field(description="Project ID to test")
    progress: int = Field(default=50, ge=0, le=100, description="Progress percentage")
    message: str = Field(default="Test workflow progress", description="Progress message")


class TestAgentRequest(BaseModel):
    """Request model for testing agent events."""
    
    project_id: str = Field(description="Project ID to test")
    agent_id: str = Field(default="a1-zoning", description="Agent ID")
    agent_name: str = Field(default="A1-Zoning Agent", description="Agent name")


class TestHITLRequest(BaseModel):
    """Request model for testing HITL events."""
    
    project_id: str = Field(description="Project ID to test")
    checkpoint_id: str = Field(default="zoning-review", description="Checkpoint ID")
    checkpoint_name: str = Field(default="Zoning Review", description="Checkpoint name")


@router.post("/test/workflow-progress")
async def test_workflow_progress(request: TestWorkflowRequest) -> Dict[str, Any]:
    """Test workflow progress WebSocket event."""
    try:
        await websocket_manager.emit_workflow_progress(
            project_id=request.project_id,
            progress=request.progress,
            message=request.message
        )
        
        return {
            "success": True,
            "message": f"Emitted workflow progress for project {request.project_id}",
            "progress": request.progress
        }
    except Exception as e:
        logger.error(f"Failed to emit workflow progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to emit workflow progress: {str(e)}"
        )


@router.post("/test/workflow-completed")
async def test_workflow_completed(request: TestWorkflowRequest) -> Dict[str, Any]:
    """Test workflow completion WebSocket event."""
    try:
        await websocket_manager.emit_workflow_completed(
            project_id=request.project_id,
            result={
                "status": "completed",
                "message": request.message,
                "output": "Test workflow output"
            }
        )
        
        return {
            "success": True,
            "message": f"Emitted workflow completion for project {request.project_id}"
        }
    except Exception as e:
        logger.error(f"Failed to emit workflow completion: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to emit workflow completion: {str(e)}"
        )


@router.post("/test/agent-started")
async def test_agent_started(request: TestAgentRequest) -> Dict[str, Any]:
    """Test agent started WebSocket event."""
    try:
        await websocket_manager.emit_agent_started(
            project_id=request.project_id,
            agent_id=request.agent_id,
            agent_name=request.agent_name
        )
        
        return {
            "success": True,
            "message": f"Emitted agent started event for {request.agent_name}"
        }
    except Exception as e:
        logger.error(f"Failed to emit agent started: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to emit agent started: {str(e)}"
        )


@router.post("/test/agent-completed")
async def test_agent_completed(request: TestAgentRequest) -> Dict[str, Any]:
    """Test agent completion WebSocket event."""
    try:
        await websocket_manager.emit_agent_completed(
            project_id=request.project_id,
            agent_id=request.agent_id,
            agent_name=request.agent_name,
            result={
                "status": "completed",
                "output": "Test agent output",
                "metrics": {"execution_time": 120, "accuracy": 0.95}
            }
        )
        
        return {
            "success": True,
            "message": f"Emitted agent completion event for {request.agent_name}"
        }
    except Exception as e:
        logger.error(f"Failed to emit agent completed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to emit agent completed: {str(e)}"
        )


@router.post("/test/hitl-checkpoint")
async def test_hitl_checkpoint(request: TestHITLRequest) -> Dict[str, Any]:
    """Test HITL checkpoint WebSocket event."""
    try:
        await websocket_manager.emit_hitl_checkpoint(
            project_id=request.project_id,
            checkpoint_id=request.checkpoint_id,
            checkpoint_name=request.checkpoint_name,
            data={
                "type": "approval_required",
                "description": "Please review the zoning analysis results",
                "data": {
                    "zoning_classification": "R-1",
                    "setback_requirements": {"front": 25, "side": 10, "rear": 20},
                    "max_height": 35
                }
            }
        )
        
        return {
            "success": True,
            "message": f"Emitted HITL checkpoint event for {request.checkpoint_name}"
        }
    except Exception as e:
        logger.error(f"Failed to emit HITL checkpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to emit HITL checkpoint: {str(e)}"
        )


@router.get("/test/connection-stats")
async def get_connection_stats() -> Dict[str, Any]:
    """Get WebSocket connection statistics."""
    try:
        from services.shared.websocket import get_connection_stats
        stats = get_connection_stats()
        
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        logger.error(f"Failed to get connection stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get connection stats: {str(e)}"
        )


@router.post("/test/ping")
async def test_ping(project_id: str) -> Dict[str, Any]:
    """Test WebSocket ping functionality."""
    try:
        await websocket_manager.sio.emit(
            'ping',
            {'message': 'Test ping from API'},
            room=f'project_{project_id}'
        )
        
        return {
            "success": True,
            "message": f"Sent ping to project {project_id}"
        }
    except Exception as e:
        logger.error(f"Failed to send ping: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send ping: {str(e)}"
        )
