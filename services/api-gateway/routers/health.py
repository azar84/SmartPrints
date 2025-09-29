"""
Health router for SmartPrints API Gateway.

Provides health check endpoints for monitoring system status
and service availability.
"""

from typing import Dict, Any, List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import get_logger
from services.shared.database import DatabaseManager
from services.shared.auth import AuthManager
from services.shared.storage import StorageManager
from services.shared.monitoring import MetricsCollector

logger = get_logger(__name__)
router = APIRouter()


@router.get("/")
async def health_check() -> Dict[str, Any]:
    """Comprehensive health check for all system components."""
    # Import global instances directly
    import sys
    from pathlib import Path
    
    # Add parent directory to import the main module
    parent_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(parent_dir))
    
    # Import from main module 
    import main
    db_manager = main.db_manager
    auth_manager = main.auth_manager
    storage_manager = main.storage_manager
    metrics_collector = main.metrics_collector
    
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "services": {},
            "dependencies": {}
        }
        
        overall_healthy = True
        
        # Check database
        try:
            if db_manager:
                db_healthy = await db_manager.health_check()
            else:
                db_healthy = False
            health_status["services"]["database"] = "healthy" if db_healthy else "unhealthy"
            if not db_healthy:
                overall_healthy = False
        except Exception as e:
            health_status["services"]["database"] = "unhealthy"
            health_status["dependencies"]["database"] = str(e)
            overall_healthy = False
        
        # Check storage
        try:
            if storage_manager:
                storage_healthy = await storage_manager.health_check()
            else:
                storage_healthy = False
            health_status["services"]["storage"] = "healthy" if storage_healthy else "unhealthy"
            if not storage_healthy:
                overall_healthy = False
        except Exception as e:
            health_status["services"]["storage"] = "unhealthy"
            health_status["dependencies"]["storage"] = str(e)
            overall_healthy = False
        
        # Check auth service
        try:
            # Auth service is stateless, so we just check if it's initialized
            auth_healthy = auth_manager is not None
            health_status["services"]["auth"] = "healthy" if auth_healthy else "unhealthy"
            if not auth_healthy:
                overall_healthy = False
        except Exception as e:
            health_status["services"]["auth"] = "unhealthy"
            health_status["dependencies"]["auth"] = str(e)
            overall_healthy = False
        
        # Check metrics service
        try:
            metrics_healthy = metrics_collector is not None
            health_status["services"]["metrics"] = "healthy" if metrics_healthy else "unhealthy"
            if not metrics_healthy:
                overall_healthy = False
        except Exception as e:
            health_status["services"]["metrics"] = "unhealthy"
            health_status["dependencies"]["metrics"] = str(e)
            overall_healthy = False
        
        # Check agent services (mock for now)
        agent_services = [
            "A1-Zoning", "A2-SiteLayout", "A3-FloorPlans", "A4-Openings",
            "A5-Kitchen", "A6-Baths", "A7-Stairs", "A8-MEP",
            "A9-Structure", "A10-Elevations", "A11-QA", "A12-Sheets"
        ]
        
        health_status["services"]["agents"] = {}
        for agent in agent_services:
            # In a real implementation, this would check actual agent health
            health_status["services"]["agents"][agent] = "healthy"  # Mock status
        
        # Set overall status
        health_status["status"] = "healthy" if overall_healthy else "unhealthy"
        
        # Return appropriate status code
        if overall_healthy:
            return health_status
        else:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content=health_status
            )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
                "version": "1.0.0"
            }
        )


@router.get("/ready")
async def readiness_check(
    db: DatabaseManager = Depends(),
    storage: StorageManager = Depends()
) -> Dict[str, Any]:
    """Readiness check for Kubernetes liveness probes."""
    try:
        # Check critical dependencies
        db_ready = await db.health_check()
        storage_ready = await storage.health_check()
        
        if db_ready and storage_ready:
            return {
                "status": "ready",
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "status": "not_ready",
                    "timestamp": datetime.utcnow().isoformat(),
                    "database": "ready" if db_ready else "not_ready",
                    "storage": "ready" if storage_ready else "not_ready"
                }
            )
        
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }
        )


@router.get("/live")
async def liveness_check() -> Dict[str, Any]:
    """Liveness check for Kubernetes liveness probes."""
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": "24h 15m 30s"  # Mock uptime
    }


@router.get("/metrics")
async def health_metrics(
    metrics: MetricsCollector = Depends()
) -> Dict[str, Any]:
    """Get health-related metrics."""
    try:
        # In a real implementation, this would collect actual metrics
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "metrics": {
                "total_requests": 1250,
                "successful_requests": 1225,
                "failed_requests": 25,
                "average_response_time": 245.5,
                "uptime_seconds": 86400,  # Mock uptime
                "memory_usage_mb": 512,
                "cpu_usage_percent": 15.5
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get health metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get health metrics: {str(e)}"
        )
