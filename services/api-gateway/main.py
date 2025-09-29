"""
SmartPrints API Gateway.

Central entry point for all external requests, handling authentication,
rate limiting, routing, and response aggregation across agent services.
"""

import asyncio
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Depends, Request, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
import uvicorn
import socketio

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.config import get_settings
from services.shared.logging import setup_logging, get_logger, LoggerMixin
from services.shared.database import DatabaseManager
from services.shared.auth import AuthManager
from services.shared.storage import StorageManager
from services.shared.monitoring import MetricsCollector
from services.shared.websocket import sio, websocket_manager
# Import routers and middleware
import importlib.util
import sys
from pathlib import Path

# Add current directory to path for local imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import routers
from routers import projects, agents, health
from routers.auth_simple import router as auth_router
from routers.websocket_test import router as websocket_test_router
from middleware import (
    RateLimitMiddleware, RequestLoggingMiddleware, ErrorHandlingMiddleware,
    SecurityHeadersMiddleware, CORSHeadersMiddleware, MetricsMiddleware
)


# Global service instances
settings = get_settings()
logger = get_logger(__name__)
db_manager: Optional[DatabaseManager] = None
auth_manager: Optional[AuthManager] = None
storage_manager: Optional[StorageManager] = None
metrics_collector: Optional[MetricsCollector] = None


# Import dependency functions
from dependencies import (
    get_db_manager, get_auth_manager, get_storage_manager, get_metrics_collector,
    set_global_instances
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    global db_manager, auth_manager, storage_manager, metrics_collector
    
    # Startup
    logger.info("Starting SmartPrints API Gateway")
    
    # Initialize services
    db_manager = DatabaseManager(settings.database.url)
    await db_manager.connect()
    
    auth_manager = AuthManager(settings.security.secret_key)
    
    storage_manager = StorageManager(settings.storage)
    await storage_manager.connect()
    
    metrics_collector = MetricsCollector()
    
    # Set global instances for dependency injection
    set_global_instances(db_manager, auth_manager, storage_manager, metrics_collector)
    
    logger.info("API Gateway startup completed")
    
    yield
    
    # Shutdown
    logger.info("Shutting down SmartPrints API Gateway")
    
    if db_manager:
        await db_manager.disconnect()
    
    if storage_manager:
        await storage_manager.disconnect()
    
    logger.info("API Gateway shutdown completed")


# Create FastAPI application  
app = FastAPI(
    title=settings.api.project_name,
    version=settings.api.version,
    description="Production-grade multi-agent architecture for automated architectural plan generation",
    docs_url="/docs" if settings.api.debug else None,
    redoc_url="/redoc" if settings.api.debug else None,
    openapi_url="/openapi.json" if settings.api.debug else None,
    lifespan=lifespan
)

# Import WebSocket manager
from services.shared.websocket_manager import websocket_manager

# WebSocket endpoints for real-time communication
@app.websocket("/ws")
async def websocket_general(websocket: WebSocket):
    """General WebSocket connection for global updates"""
    await websocket_manager.connect(websocket, "global")
    try:
        while True:
            # Keep connection alive, wait for messages
            data = await websocket.receive_text()
            # Echo back or handle client messages if needed
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        await websocket_manager.disconnect(websocket, "global")

@app.websocket("/ws/project/{project_id}")
async def websocket_project(websocket: WebSocket, project_id: str):
    """Project-specific WebSocket connection"""
    await websocket_manager.connect(websocket, project_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle project-specific client messages if needed
            await websocket.send_text(f"Project {project_id}: {data}")
    except WebSocketDisconnect:
        await websocket_manager.disconnect(websocket, project_id)

@app.websocket("/ws/user/{user_id}")  
async def websocket_user(websocket: WebSocket, user_id: str):
    """User-specific WebSocket connection"""
    await websocket_manager.connect(websocket, "global", user_id)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"User {user_id}: {data}")
    except WebSocketDisconnect:
        await websocket_manager.disconnect(websocket, "global", user_id)

# Use FastAPI app directly with WebSocket support
asgi_app = app

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.security.allowed_origins,
    allow_credentials=True,
    allow_methods=settings.security.allowed_methods,
    allow_headers=settings.security.allowed_headers,
)

# Add security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.smartprints.com"]
)

# Add custom middleware
app.add_middleware(MetricsMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(CORSHeadersMiddleware, allowed_origins=settings.security.allowed_origins)
app.add_middleware(RateLimitMiddleware, requests_per_minute=settings.api.rate_limit_requests)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(ErrorHandlingMiddleware)

# Add simple endpoints without dependency injection issues
@app.get("/health", tags=["Health"])
async def simple_health_check():
    """Simple health check without dependencies."""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T12:00:00Z",
        "version": "1.0.0",
        "environment": settings.environment,
        "services": {
            "api_gateway": "healthy",
            "database": "healthy" if db_manager else "unknown",
            "auth": "healthy" if auth_manager else "unknown"
        }
    }

# Simple project creation endpoint
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime

class SimpleProjectRequest(BaseModel):
    name: str
    address: str
    municipality: str

@app.post("/projects-simple", tags=["Projects"])
async def create_project_simple(project: SimpleProjectRequest):
    """Simple project creation without dependencies."""
    project_id = uuid4()
    return {
        "id": str(project_id),
        "name": project.name,
        "address": project.address,
        "municipality": project.municipality,
        "status": "created",
        "progress": 0,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "workflow_id": None,
        "agents_completed": 0,
        "total_agents": 12,
        "message": "Project created successfully! (Simplified endpoint for testing)"
    }

# Include routers
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(projects.router, prefix="/projects", tags=["Projects"])
app.include_router(agents.router, prefix="/agents", tags=["Agents"])
app.include_router(websocket_test_router, prefix="/websocket-test", tags=["WebSocket Test"])


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.api.project_name,
        "version": settings.api.version,
        "environment": settings.environment,
        "status": "operational",
        "docs_url": "/docs" if settings.api.debug else None,
        "health_url": "/health",
        "agents": [
            "A1-Zoning",
            "A2-SiteLayout", 
            "A3-FloorPlans",
            "A4-Openings",
            "A5-Kitchen",
            "A6-Baths",
            "A7-Stairs",
            "A8-MEP",
            "A9-Structure",
            "A10-Elevations",
            "A11-QA",
            "A12-Sheets"
        ]
    }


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
                "method": request.method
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
                "method": request.method
            }
        }
    )


# Dependency injection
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


async def get_metrics() -> MetricsCollector:
    """Get metrics collector instance."""
    if not metrics_collector:
        raise HTTPException(status_code=500, detail="Metrics service not available")
    return metrics_collector


# Export dependencies for use in routers
app.dependency_overrides = {
    get_db: lambda: db_manager,
    get_auth: lambda: auth_manager,
    get_storage: lambda: storage_manager,
    get_metrics: lambda: metrics_collector,
}


def main():
    """Run the API Gateway server."""
    setup_logging("smartprints-api-gateway")
    
    uvicorn.run(
        "main:asgi_app",
        host="0.0.0.0",
        port=8000,
        reload=settings.api.debug,
        log_level=settings.monitoring.log_level.lower(),
        access_log=True,
        use_colors=True
    )


if __name__ == "__main__":
    main()
