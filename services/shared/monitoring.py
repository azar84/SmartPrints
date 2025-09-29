"""
Monitoring and metrics collection for SmartPrints services.

Provides metrics collection, health monitoring, and observability features.
"""

import time
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response

from .config import get_settings
from .logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


@dataclass
class MetricPoint:
    """A single metric data point."""
    
    name: str
    value: float
    timestamp: datetime
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """Metrics collector for SmartPrints services."""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MetricsCollector, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize metrics collector."""
        if self._initialized:
            return
            
        self.logger = get_logger(__name__)
        
        # Prometheus metrics
        self.request_counter = Counter(
            'smartprints_requests_total',
            'Total number of requests',
            ['method', 'endpoint', 'status_code']
        )
        
        self.request_duration = Histogram(
            'smartprints_request_duration_seconds',
            'Request duration in seconds',
            ['method', 'endpoint']
        )
        
        self.active_connections = Gauge(
            'smartprints_active_connections',
            'Number of active connections'
        )
        
        self.agent_status = Gauge(
            'smartprints_agent_status',
            'Agent status (1=healthy, 0=unhealthy)',
            ['agent_id']
        )
        
        self.workflow_progress = Gauge(
            'smartprints_workflow_progress',
            'Workflow progress percentage',
            ['project_id', 'workflow_id']
        )
        
        # Custom metrics storage
        self.custom_metrics: Dict[str, List[MetricPoint]] = {}
        
        self.logger.info("Metrics collector initialized")
        self._initialized = True
    
    def increment_request_counter(self, method: str, endpoint: str, status_code: int):
        """Increment request counter."""
        self.request_counter.labels(
            method=method,
            endpoint=endpoint,
            status_code=str(status_code)
        ).inc()
    
    def record_request_duration(self, method: str, endpoint: str, duration: float):
        """Record request duration."""
        self.request_duration.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    def set_active_connections(self, count: int):
        """Set active connections count."""
        self.active_connections.set(count)
    
    def set_agent_status(self, agent_id: str, healthy: bool):
        """Set agent status."""
        self.agent_status.labels(agent_id=agent_id).set(1 if healthy else 0)
    
    def set_workflow_progress(self, project_id: str, workflow_id: str, progress: float):
        """Set workflow progress."""
        self.workflow_progress.labels(
            project_id=project_id,
            workflow_id=workflow_id
        ).set(progress)
    
    def add_custom_metric(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Add custom metric."""
        if name not in self.custom_metrics:
            self.custom_metrics[name] = []
        
        self.custom_metrics[name].append(MetricPoint(
            name=name,
            value=value,
            timestamp=datetime.utcnow(),
            labels=labels or {}
        ))
        
        # Keep only last 1000 points per metric
        if len(self.custom_metrics[name]) > 1000:
            self.custom_metrics[name] = self.custom_metrics[name][-1000:]
    
    def get_custom_metrics(self, name: str, since: Optional[datetime] = None) -> List[MetricPoint]:
        """Get custom metrics."""
        if name not in self.custom_metrics:
            return []
        
        metrics = self.custom_metrics[name]
        
        if since:
            metrics = [m for m in metrics if m.timestamp >= since]
        
        return metrics
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        summary = {
            "timestamp": datetime.utcnow().isoformat(),
            "prometheus_metrics": {
                "request_counter": {
                    "total": sum(self.request_counter._value.values()) if hasattr(self.request_counter, '_value') else 0
                },
                "request_duration": {
                    "count": sum(self.request_duration._sum.values()) if hasattr(self.request_duration, '_sum') else 0,
                    "sum": sum(self.request_duration._sum.values()) if hasattr(self.request_duration, '_sum') else 0
                },
                "active_connections": self.active_connections._value.get() if hasattr(self.active_connections, '_value') else 0
            },
            "custom_metrics": {
                name: {
                    "count": len(metrics),
                    "latest_value": metrics[-1].value if metrics else 0,
                    "latest_timestamp": metrics[-1].timestamp.isoformat() if metrics else None
                }
                for name, metrics in self.custom_metrics.items()
            }
        }
        
        return summary
    
    def generate_prometheus_metrics(self) -> Response:
        """Generate Prometheus metrics response."""
        try:
            metrics_data = generate_latest()
            return Response(
                content=metrics_data,
                media_type=CONTENT_TYPE_LATEST
            )
        except Exception as e:
            self.logger.error(f"Failed to generate Prometheus metrics: {e}")
            return Response(
                content=b"",
                status_code=500
            )


class HealthMonitor:
    """Health monitoring for services."""
    
    def __init__(self):
        """Initialize health monitor."""
        self.logger = get_logger(__name__)
        self.health_checks: Dict[str, callable] = {}
        self.last_checks: Dict[str, datetime] = {}
        self.check_intervals: Dict[str, timedelta] = {}
    
    def register_health_check(self, name: str, check_func: callable, interval: timedelta = timedelta(minutes=1)):
        """Register a health check."""
        self.health_checks[name] = check_func
        self.check_intervals[name] = interval
        self.logger.info(f"Registered health check: {name}")
    
    async def run_health_check(self, name: str) -> Dict[str, Any]:
        """Run a specific health check."""
        if name not in self.health_checks:
            return {
                "status": "error",
                "message": f"Health check '{name}' not found"
            }
        
        try:
            check_func = self.health_checks[name]
            result = await check_func() if callable(check_func) else check_func
            
            self.last_checks[name] = datetime.utcnow()
            
            return {
                "status": "healthy" if result else "unhealthy",
                "timestamp": self.last_checks[name].isoformat(),
                "name": name
            }
        
        except Exception as e:
            self.logger.error(f"Health check '{name}' failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "timestamp": datetime.utcnow().isoformat(),
                "name": name
            }
    
    async def run_all_health_checks(self) -> Dict[str, Any]:
        """Run all registered health checks."""
        results = {}
        
        for name in self.health_checks:
            # Check if enough time has passed since last check
            if name in self.last_checks:
                time_since_last = datetime.utcnow() - self.last_checks[name]
                if time_since_last < self.check_intervals[name]:
                    # Use cached result
                    results[name] = {
                        "status": "cached",
                        "timestamp": self.last_checks[name].isoformat(),
                        "name": name
                    }
                    continue
            
            # Run health check
            results[name] = await self.run_health_check(name)
        
        return results
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get health summary."""
        total_checks = len(self.health_checks)
        healthy_checks = sum(1 for result in self.last_checks.values() if result)
        
        return {
            "total_checks": total_checks,
            "healthy_checks": healthy_checks,
            "unhealthy_checks": total_checks - healthy_checks,
            "last_check": max(self.last_checks.values()) if self.last_checks else None,
            "checks": list(self.health_checks.keys())
        }


class PerformanceMonitor:
    """Performance monitoring for services."""
    
    def __init__(self):
        """Initialize performance monitor."""
        self.logger = get_logger(__name__)
        self.performance_data: List[Dict[str, Any]] = []
        self.max_data_points = 1000
    
    def record_performance(self, operation: str, duration: float, success: bool, metadata: Optional[Dict[str, Any]] = None):
        """Record performance data."""
        data_point = {
            "operation": operation,
            "duration": duration,
            "success": success,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {}
        }
        
        self.performance_data.append(data_point)
        
        # Keep only last N data points
        if len(self.performance_data) > self.max_data_points:
            self.performance_data = self.performance_data[-self.max_data_points:]
        
        self.logger.debug(f"Recorded performance: {operation} - {duration:.3f}s - {'success' if success else 'failure'}")
    
    def get_performance_summary(self, operation: Optional[str] = None, since: Optional[datetime] = None) -> Dict[str, Any]:
        """Get performance summary."""
        data = self.performance_data
        
        if operation:
            data = [d for d in data if d["operation"] == operation]
        
        if since:
            data = [d for d in data if d["timestamp"] >= since]
        
        if not data:
            return {
                "operation": operation or "all",
                "total_operations": 0,
                "successful_operations": 0,
                "failed_operations": 0,
                "success_rate": 0.0,
                "average_duration": 0.0,
                "min_duration": 0.0,
                "max_duration": 0.0
            }
        
        successful = [d for d in data if d["success"]]
        failed = [d for d in data if not d["success"]]
        
        durations = [d["duration"] for d in data]
        
        return {
            "operation": operation or "all",
            "total_operations": len(data),
            "successful_operations": len(successful),
            "failed_operations": len(failed),
            "success_rate": len(successful) / len(data),
            "average_duration": sum(durations) / len(durations),
            "min_duration": min(durations),
            "max_duration": max(durations),
            "p95_duration": sorted(durations)[int(len(durations) * 0.95)] if durations else 0,
            "p99_duration": sorted(durations)[int(len(durations) * 0.99)] if durations else 0
        }
    
    def get_performance_trends(self, operation: str, hours: int = 24) -> List[Dict[str, Any]]:
        """Get performance trends over time."""
        since = datetime.utcnow() - timedelta(hours=hours)
        data = [d for d in self.performance_data if d["operation"] == operation and d["timestamp"] >= since]
        
        # Group by hour
        trends = {}
        for point in data:
            hour_key = point["timestamp"].replace(minute=0, second=0, microsecond=0)
            if hour_key not in trends:
                trends[hour_key] = []
            trends[hour_key].append(point)
        
        # Calculate hourly summaries
        hourly_summaries = []
        for hour, points in trends.items():
            durations = [p["duration"] for p in points]
            successful = [p for p in points if p["success"]]
            
            hourly_summaries.append({
                "hour": hour.isoformat(),
                "total_operations": len(points),
                "successful_operations": len(successful),
                "success_rate": len(successful) / len(points),
                "average_duration": sum(durations) / len(durations),
                "min_duration": min(durations),
                "max_duration": max(durations)
            })
        
        return sorted(hourly_summaries, key=lambda x: x["hour"])


# Global instances
metrics_collector = MetricsCollector()
health_monitor = HealthMonitor()
performance_monitor = PerformanceMonitor()


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector instance."""
    return metrics_collector


def get_health_monitor() -> HealthMonitor:
    """Get the global health monitor instance."""
    return health_monitor


def get_performance_monitor() -> PerformanceMonitor:
    """Get the global performance monitor instance."""
    return performance_monitor