"""
Shared services and utilities for SmartPrints microservices.

Provides common functionality used across all agent services including:
- Database connections and models
- Logging and monitoring
- Configuration management
- Authentication and authorization
- Common utilities and helpers
"""

from .config import Settings, get_settings
from .database import DatabaseManager, get_database
from .logging import setup_logging, get_logger
from .auth import AuthManager, get_auth_manager
from .storage import StorageManager, get_storage_manager
from .monitoring import MetricsCollector, get_metrics_collector

__all__ = [
    "Settings",
    "get_settings",
    "DatabaseManager", 
    "get_database",
    "setup_logging",
    "get_logger",
    "AuthManager",
    "get_auth_manager",
    "StorageManager",
    "get_storage_manager",
    "MetricsCollector",
    "get_metrics_collector",
]
