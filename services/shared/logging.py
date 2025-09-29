"""
Centralized logging configuration for SmartPrints services.

Provides structured logging with OpenTelemetry integration,
context propagation, and consistent formatting across all services.
"""

import logging
import sys
from typing import Any, Dict, Optional

import structlog
from opentelemetry import trace

from .config import get_settings


class ContextFilter(logging.Filter):
    """Filter to add OpenTelemetry context to log records."""
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Add trace context to log record."""
        span = trace.get_current_span()
        if span and span.is_recording():
            span_context = span.get_span_context()
            record.trace_id = f"{span_context.trace_id:032x}"
            record.span_id = f"{span_context.span_id:016x}"
        else:
            record.trace_id = "00000000000000000000000000000000"
            record.span_id = "0000000000000000"
        
        return True


def setup_logging(
    service_name: str,
    log_level: Optional[str] = None,
    log_format: Optional[str] = None
) -> None:
    """
    Set up structured logging for a service.
    
    Args:
        service_name: Name of the service for log identification
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Log format (json, text)
    """
    settings = get_settings()
    
    # Use provided values or fall back to settings
    level = log_level or settings.monitoring.log_level
    format_type = log_format or settings.monitoring.log_format
    
    # Configure structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if format_type == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer(colors=True))
    
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, level.upper()),
    )
    
    # Add context filter to root logger
    context_filter = ContextFilter()
    logging.getLogger().addFilter(context_filter)
    
    # Configure service-specific logger
    logger = logging.getLogger(service_name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Log startup message
    logger.info(
        f"Logging configured for {service_name} - level: {level}, format: {format_type}, environment: {settings.environment}"
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured structlog logger
    """
    return structlog.get_logger(name)


class LoggerMixin:
    """Mixin class to add logging capabilities to any class."""
    
    @property
    def logger(self) -> structlog.BoundLogger:
        """Get logger for this class."""
        return get_logger(self.__class__.__module__ + "." + self.__class__.__name__)


def log_function_call(
    func_name: str,
    args: Dict[str, Any],
    kwargs: Dict[str, Any],
    result: Any = None,
    error: Optional[Exception] = None,
    duration: Optional[float] = None,
) -> None:
    """
    Log function call details.
    
    Args:
        func_name: Name of the function
        args: Function arguments
        kwargs: Function keyword arguments
        result: Function result
        error: Exception if any
        duration: Execution duration in seconds
    """
    logger = get_logger("function_call")
    
    log_data = {
        "function": func_name,
        "args": args,
        "kwargs": kwargs,
        "duration_seconds": duration,
    }
    
    if error:
        log_data.update({
            "error": str(error),
            "error_type": type(error).__name__,
        })
        logger.error("Function call failed", **log_data)
    else:
        log_data["result"] = result
        logger.info("Function call completed", **log_data)


def log_agent_activity(
    agent_id: str,
    activity: str,
    project_id: str,
    artifact_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    error: Optional[Exception] = None,
) -> None:
    """
    Log agent activity for monitoring and debugging.
    
    Args:
        agent_id: ID of the agent
        activity: Activity description
        project_id: Project ID
        artifact_id: Artifact ID if applicable
        details: Additional details
        error: Exception if any
    """
    logger = get_logger("agent_activity")
    
    log_data = {
        "agent_id": agent_id,
        "activity": activity,
        "project_id": project_id,
        "artifact_id": artifact_id,
        "details": details or {},
    }
    
    if error:
        log_data.update({
            "error": str(error),
            "error_type": type(error).__name__,
        })
        logger.error("Agent activity failed", **log_data)
    else:
        logger.info("Agent activity completed", **log_data)


def log_performance_metrics(
    operation: str,
    duration: float,
    success: bool,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Log performance metrics for monitoring.
    
    Args:
        operation: Operation name
        duration: Duration in seconds
        success: Whether operation was successful
        metadata: Additional metadata
    """
    logger = get_logger("performance")
    
    logger.info(
        "Performance metric",
        operation=operation,
        duration_seconds=duration,
        success=success,
        metadata=metadata or {},
    )


def log_business_event(
    event_type: str,
    project_id: str,
    user_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Log business events for analytics and monitoring.
    
    Args:
        event_type: Type of business event
        project_id: Project ID
        user_id: User ID if applicable
        details: Event details
    """
    logger = get_logger("business_event")
    
    logger.info(
        "Business event",
        event_type=event_type,
        project_id=project_id,
        user_id=user_id,
        details=details or {},
    )
