"""
Dependency injection functions for SmartPrints API Gateway.

This module provides dependency functions that can be imported by routers
without causing circular import issues.
"""

from typing import Optional
from fastapi import HTTPException, status

from services.shared.database import DatabaseManager
from services.shared.auth import AuthManager
from services.shared.storage import StorageManager
from services.shared.monitoring import MetricsCollector

# Global service instances - these will be set by main.py
_db_manager: Optional[DatabaseManager] = None
_auth_manager: Optional[AuthManager] = None
_storage_manager: Optional[StorageManager] = None
_metrics_collector: Optional[MetricsCollector] = None


def set_global_instances(
    db_manager: DatabaseManager,
    auth_manager: AuthManager,
    storage_manager: StorageManager,
    metrics_collector: MetricsCollector
):
    """Set the global service instances."""
    global _db_manager, _auth_manager, _storage_manager, _metrics_collector
    _db_manager = db_manager
    _auth_manager = auth_manager
    _storage_manager = storage_manager
    _metrics_collector = metrics_collector


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    if _db_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database manager not initialized"
        )
    return _db_manager


def get_auth_manager() -> AuthManager:
    """Get the global auth manager instance."""
    if _auth_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Auth manager not initialized"
        )
    return _auth_manager


def get_storage_manager() -> StorageManager:
    """Get the global storage manager instance."""
    if _storage_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Storage manager not initialized"
        )
    return _storage_manager


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector instance."""
    if _metrics_collector is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Metrics collector not initialized"
        )
    return _metrics_collector
