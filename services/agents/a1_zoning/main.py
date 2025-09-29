"""
A1 - Zoning Agent Service Entry Point.

FastAPI service that exposes the A1-Zoning agent functionality
with REST endpoints for zoning analysis requests.
"""

import asyncio
from typing import Optional, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import setup_logging, get_logger
from services.shared.config import get_settings
from services.shared.database import DatabaseManager
from services.shared.auth import AuthManager
from services.shared.storage import StorageManager
from services.agents.a1_zoning.service import ZoningAgentService
from services.agents.a1_zoning.models import ZoningRequest, ZoningResponse, ZoningWorkflowState, ZoningConfiguration


# Global service instances
settings = get_settings()
logger = get_logger(__name__)
zoning_service: Optional[ZoningAgentService] = None
db_manager: Optional[DatabaseManager] = None
auth_manager: Optional[AuthManager] = None
storage_manager: Optional[StorageManager] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    global zoning_service, db_manager, auth_manager, storage_manager
    
    # Startup
    logger.info("Starting A1-Zoning Agent Service")
    
    try:
        # Initialize services
        db_manager = DatabaseManager(settings.database.url)
        await db_manager.connect()
        
        auth_manager = AuthManager(settings.security.secret_key)
        
        storage_manager = StorageManager(settings.storage)
        await storage_manager.connect()
        
        # Initialize zoning service
        config = ZoningConfiguration()
        zoning_service = ZoningAgentService(config)
        
        logger.info("A1-Zoning Agent Service startup completed")
        
        yield
        
    except Exception as e:
        logger.error(f"A1-Zoning Agent Service startup failed: {e}")
        raise
    
    # Shutdown
    logger.info("Shutting down A1-Zoning Agent Service")
    
    if db_manager:
        await db_manager.disconnect()
    
    if storage_manager:
        await storage_manager.disconnect()
    
    logger.info("A1-Zoning Agent Service shutdown completed")


# Create FastAPI application
app = FastAPI(
    title="A1-Zoning Agent Service",
    version="1.0.0",
    description="Zoning analysis agent for automated architectural plan generation",
    docs_url="/docs" if settings.api.debug else None,
    redoc_url="/redoc" if settings.api.debug else None,
    openapi_url="/openapi.json" if settings.api.debug else None,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.security.allowed_origins,
    allow_credentials=True,
    allow_methods=settings.security.allowed_methods,
    allow_headers=settings.security.allowed_headers,
)


# Dependency injection
async def get_zoning_service() -> ZoningAgentService:
    """Get zoning service instance."""
    if not zoning_service:
        raise HTTPException(status_code=500, detail="Zoning service not available")
    return zoning_service


async def get_db() -> DatabaseManager:
    """Get database manager instance."""
    if not db_manager:
        raise HTTPException(status_code=500, detail="Database not available")
    return db_manager


async def get_auth() -> AuthManager:
    """Get auth manager instance."""
    if not auth_manager:
        raise HTTPException(status_code=500, detail="Auth service not available")
    return auth_manager


async def get_storage() -> StorageManager:
    """Get storage manager instance."""
    if not storage_manager:
        raise HTTPException(status_code=500, detail="Storage service not available")
    return storage_manager


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check database connection
        db_healthy = await db_manager.health_check() if db_manager else False
        
        # Check storage connection
        storage_healthy = await storage_manager.health_check() if storage_manager else False
        
        # Check service availability
        service_healthy = zoning_service is not None
        
        overall_healthy = db_healthy and storage_healthy and service_healthy
        
        return {
            "status": "healthy" if overall_healthy else "unhealthy",
            "timestamp": "2024-01-01T12:00:00Z",
            "services": {
                "database": "healthy" if db_healthy else "unhealthy",
                "storage": "healthy" if storage_healthy else "unhealthy",
                "zoning_service": "healthy" if service_healthy else "unhealthy"
            },
            "version": "1.0.0",
            "agent_id": "A1-Zoning"
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "error": str(e),
                "agent_id": "A1-Zoning"
            }
        )


# Main zoning analysis endpoint
@app.post("/analyze", response_model=ZoningResponse)
async def analyze_zoning(
    request: ZoningRequest,
    service: ZoningAgentService = Depends(get_zoning_service)
) -> ZoningResponse:
    """
    Perform comprehensive zoning analysis.
    
    Args:
        request: Zoning analysis request
        
    Returns:
        Complete zoning analysis response
    """
    try:
        logger.info(
            "Received zoning analysis request",
            project_id=str(request.project_id),
            address=request.address,
            municipality=request.municipality
        )
        
        # Perform analysis
        result = await service.analyze_zoning(request)
        
        logger.info(
            "Zoning analysis completed",
            project_id=str(request.project_id),
            processing_time=result.processing_time,
            confidence_score=result.confidence_score,
            is_valid=result.is_valid
        )
        
        return result
        
    except Exception as e:
        logger.error(
            "Zoning analysis failed",
            project_id=str(request.project_id),
            error=str(e),
            error_type=type(e).__name__
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Zoning analysis failed: {str(e)}"
        )


# Workflow status endpoint
@app.get("/workflow/{request_id}")
async def get_workflow_status(
    request_id: str,
    service: ZoningAgentService = Depends(get_zoning_service)
) -> Optional[ZoningWorkflowState]:
    """
    Get workflow status by request ID.
    
    Args:
        request_id: Request identifier
        
    Returns:
        Workflow state information
    """
    try:
        workflow_state = await service.get_workflow_status(request_id)
        
        if not workflow_state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow {request_id} not found"
            )
        
        return workflow_state
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get workflow status: {str(e)}"
        )


# Cancel workflow endpoint
@app.post("/workflow/{request_id}/cancel")
async def cancel_workflow(
    request_id: str,
    service: ZoningAgentService = Depends(get_zoning_service)
) -> Dict[str, Any]:
    """
    Cancel an active workflow.
    
    Args:
        request_id: Request identifier
        
    Returns:
        Cancellation result
    """
    try:
        cancelled = await service.cancel_workflow(request_id)
        
        if not cancelled:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow {request_id} not found or already completed"
            )
        
        return {
            "status": "cancelled",
            "request_id": request_id,
            "cancelled_at": "2024-01-01T12:00:00Z"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to cancel workflow: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel workflow: {str(e)}"
        )


# Configuration endpoint
@app.get("/config")
async def get_configuration(
    service: ZoningAgentService = Depends(get_zoning_service)
) -> Dict[str, Any]:
    """
    Get agent configuration.
    
    Returns:
        Agent configuration information
    """
    return {
        "agent_id": "A1-Zoning",
        "version": "1.0.0",
        "capabilities": [
            "document_parsing",
            "zoning_analysis",
            "constraint_calculation",
            "envelope_generation",
            "validation"
        ],
        "configuration": service.config.model_dump(),
        "supported_document_types": [
            "survey_pdf",
            "zoning_pdf",
            "topo_dwg"
        ],
        "supported_zoning_classifications": [
            "residential_single",
            "residential_multi",
            "residential_mixed",
            "commercial",
            "industrial",
            "agricultural",
            "special_use"
        ]
    }


# Metrics endpoint
@app.get("/metrics")
async def get_metrics(
    service: ZoningAgentService = Depends(get_zoning_service)
) -> Dict[str, Any]:
    """
    Get agent performance metrics.
    
    Returns:
        Agent performance metrics
    """
    # In a real implementation, this would collect actual metrics
    return {
        "agent_id": "A1-Zoning",
        "total_requests": 0,
        "successful_requests": 0,
        "failed_requests": 0,
        "average_processing_time": 0.0,
        "success_rate": 1.0,
        "last_updated": "2024-01-01T12:00:00Z"
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with proper logging."""
    logger.error(
        "HTTP exception occurred",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path,
        method=request.method
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.status_code,
                "message": exc.detail,
                "path": request.url.path,
                "method": request.method,
                "agent_id": "A1-Zoning"
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(
        "Unexpected exception occurred",
        error=str(exc),
        error_type=type(exc).__name__,
        path=request.url.path,
        method=request.method,
        exc_info=True
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": 500,
                "message": "Internal server error",
                "path": request.url.path,
                "method": request.method,
                "agent_id": "A1-Zoning"
            }
        }
    )


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "A1-Zoning Agent",
        "version": "1.0.0",
        "description": "Zoning analysis agent for automated architectural plan generation",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "analyze": "/analyze",
            "workflow_status": "/workflow/{request_id}",
            "cancel_workflow": "/workflow/{request_id}/cancel",
            "config": "/config",
            "metrics": "/metrics",
            "docs": "/docs" if settings.api.debug else None
        }
    }


def main():
    """Run the A1-Zoning agent service."""
    setup_logging("smartprints-a1-zoning")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.api.debug,
        log_level=settings.monitoring.log_level.lower(),
        access_log=True,
        use_colors=True
    )


if __name__ == "__main__":
    main()
