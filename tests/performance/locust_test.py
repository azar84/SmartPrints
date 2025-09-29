"""
Locust Performance Testing Framework for SmartPrints.

This module provides comprehensive load testing capabilities for all agent services.
Implements performance validation for >100 req/min requirement.

Usage:
1. Run: locust -f tests/performance/locust_test.py --host=http://localhost:8000
2. Access web UI at http://localhost:8089
3. Configure load testing parameters
4. Monitor performance metrics and KPIs
"""

from locust import HttpUser, task, between
import json
import uuid
import random
from typing import Dict, Any
import time


class SmartPrintsUser(HttpUser):
    """Base user class for SmartPrints load testing."""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests
    
    def on_start(self):
        """Initialize user session."""
        self.project_id = str(uuid.uuid4())
        self.session_data = {}
    
    def get_headers(self) -> Dict[str, str]:
        """Get standard headers for requests."""
        return {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "SmartPrints-LoadTest/1.0"
        }


class A1ZoningUser(SmartPrintsUser):
    """Load testing user for A1-Zoning Agent."""
    
    def on_start(self):
        """Initialize A1-Zoning specific data."""
        super().on_start()
        self.zoning_scenarios = self.get_zoning_scenarios()
    
    def get_zoning_scenarios(self) -> list:
        """Get test scenarios for A1-Zoning."""
        return [
            {
                "project_id": str(uuid.uuid4()),
                "address": "123 Oak Street, Springfield, IL 62701",
                "municipality": "Springfield Planning Department",
                "lot_area": 5000.0,
                "lot_frontage": 50.0,
                "lot_depth": 100.0,
                "survey_pdf_url": "https://example.com/survey.pdf",
                "zoning_pdf_url": "https://example.com/zoning.pdf"
            },
            {
                "project_id": str(uuid.uuid4()),
                "address": "456 Maple Avenue, Springfield, IL 62702",
                "municipality": "Springfield Planning Department", 
                "lot_area": 12000.0,
                "lot_frontage": 80.0,
                "lot_depth": 150.0,
                "survey_pdf_url": "https://example.com/survey2.pdf",
                "zoning_pdf_url": "https://example.com/zoning2.pdf"
            },
            {
                "project_id": str(uuid.uuid4()),
                "address": "789 Pine Drive, Springfield, IL 62703",
                "municipality": "Springfield Planning Department",
                "lot_area": 25000.0,
                "lot_frontage": 150.0,
                "lot_depth": 166.67,
                "survey_pdf_url": "https://example.com/survey3.pdf",
                "zoning_pdf_url": "https://example.com/zoning3.pdf"
            }
        ]
    
    @task(3)
    def test_config_endpoint(self):
        """Test configuration endpoint (high frequency)."""
        with self.client.get(
            "/config",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Config endpoint failed: {response.status_code}")
    
    @task(2)
    def test_health_endpoint(self):
        """Test health endpoint (medium frequency)."""
        with self.client.get(
            "/health",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Health endpoint failed: {response.status_code}")
    
    @task(1)
    def test_analyze_endpoint(self):
        """Test analyze endpoint (low frequency - resource intensive)."""
        scenario = random.choice(self.zoning_scenarios)
        
        with self.client.post(
            "/analyze",
            json=scenario,
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                # Validate response structure
                if self.validate_zoning_response(data):
                    response.success()
                else:
                    response.failure("Invalid response structure")
            else:
                response.failure(f"Analyze endpoint failed: {response.status_code}")
    
    @task(1)
    def test_workflow_status(self):
        """Test workflow status endpoint."""
        request_id = str(uuid.uuid4())
        
        with self.client.get(
            f"/workflow/{request_id}",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code in [200, 404]:  # 404 is expected for non-existent workflow
                response.success()
            else:
                response.failure(f"Workflow status failed: {response.status_code}")
    
    def validate_zoning_response(self, data: Dict[str, Any]) -> bool:
        """Validate A1-Zoning response structure."""
        required_fields = [
            "project_id", "processing_time", "confidence_score",
            "site_constraints", "zoning_classification", "is_valid"
        ]
        
        for field in required_fields:
            if field not in data:
                return False
        
        # Validate performance KPIs
        processing_time = data.get("processing_time", 0)
        if processing_time > 2.0:  # Should be <2s
            return False
            
        return True


class A2SiteLayoutUser(SmartPrintsUser):
    """Load testing user for A2-SiteLayout Agent (when implemented)."""
    
    def on_start(self):
        """Initialize A2-SiteLayout specific data."""
        super().on_start()
        self.site_layout_scenarios = self.get_site_layout_scenarios()
    
    def get_site_layout_scenarios(self) -> list:
        """Get test scenarios for A2-SiteLayout."""
        return [
            {
                "project_id": str(uuid.uuid4()),
                "zoning_analysis_id": str(uuid.uuid4()),
                "building_type": "single_family",
                "building_area": 2500.0,
                "building_height": 30.0,
                "parking_spaces": 4,
                "landscaping_area": 0.3
            },
            {
                "project_id": str(uuid.uuid4()),
                "zoning_analysis_id": str(uuid.uuid4()),
                "building_type": "multi_family",
                "building_area": 8000.0,
                "building_height": 40.0,
                "units": 8,
                "parking_spaces": 16,
                "landscaping_area": 0.25
            }
        ]
    
    @task(3)
    def test_config_endpoint(self):
        """Test configuration endpoint."""
        with self.client.get(
            "/config",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"A2 config endpoint failed: {response.status_code}")
    
    @task(1)
    def test_analyze_endpoint(self):
        """Test analyze endpoint."""
        scenario = random.choice(self.site_layout_scenarios)
        
        with self.client.post(
            "/analyze",
            json=scenario,
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if self.validate_site_layout_response(data):
                    response.success()
                else:
                    response.failure("Invalid A2 response structure")
            else:
                response.failure(f"A2 analyze endpoint failed: {response.status_code}")
    
    def validate_site_layout_response(self, data: Dict[str, Any]) -> bool:
        """Validate A2-SiteLayout response structure."""
        required_fields = [
            "project_id", "processing_time", "confidence_score",
            "site_layout", "parking_layout", "is_valid"
        ]
        
        for field in required_fields:
            if field not in data:
                return False
        
        # Validate performance KPIs
        processing_time = data.get("processing_time", 0)
        if processing_time > 2.0:  # Should be <2s
            return False
            
        return True


class APIGatewayUser(SmartPrintsUser):
    """Load testing user for API Gateway."""
    
    def on_start(self):
        """Initialize API Gateway specific data."""
        super().on_start()
        self.api_endpoints = [
            "/health",
            "/agents/a1-zoning/config",
            "/agents/a1-zoning/health",
            "/projects",
            "/auth/status"
        ]
    
    @task(5)
    def test_health_endpoint(self):
        """Test API Gateway health endpoint (high frequency)."""
        with self.client.get(
            "/health",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"API Gateway health failed: {response.status_code}")
    
    @task(3)
    def test_agent_config_endpoints(self):
        """Test agent configuration endpoints."""
        endpoint = random.choice([
            "/agents/a1-zoning/config",
            "/agents/a2-site-layout/config"
        ])
        
        with self.client.get(
            endpoint,
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code in [200, 404]:  # 404 if agent not implemented
                response.success()
            else:
                response.failure(f"Agent config endpoint failed: {response.status_code}")
    
    @task(2)
    def test_projects_endpoint(self):
        """Test projects endpoint."""
        with self.client.get(
            "/projects",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code in [200, 401]:  # 401 if not authenticated
                response.success()
            else:
                response.failure(f"Projects endpoint failed: {response.status_code}")
    
    @task(1)
    def test_auth_status(self):
        """Test authentication status endpoint."""
        with self.client.get(
            "/auth/status",
            headers=self.get_headers(),
            catch_response=True
        ) as response:
            if response.status_code in [200, 401]:  # 401 if not authenticated
                response.success()
            else:
                response.failure(f"Auth status failed: {response.status_code}")


class PerformanceMonitor:
    """Performance monitoring utilities for load testing."""
    
    @staticmethod
    def validate_kpis(response_time: float, memory_usage: float, 
                     throughput: float) -> Dict[str, Any]:
        """Validate performance KPIs."""
        kpis = {
            "response_time": response_time,
            "memory_usage": memory_usage,
            "throughput": throughput,
            "response_time_pass": response_time < 2.0,
            "memory_pass": memory_usage < 50.0,
            "throughput_pass": throughput > 100.0,  # >100 req/min
            "overall_pass": False
        }
        
        kpis["overall_pass"] = (
            kpis["response_time_pass"] and 
            kpis["memory_pass"] and 
            kpis["throughput_pass"]
        )
        
        return kpis
    
    @staticmethod
    def generate_performance_report(results: Dict[str, Any]) -> str:
        """Generate performance test report."""
        report = f"""
SmartPrints Performance Test Report
====================================

Test Duration: {results.get('duration', 'Unknown')}
Total Requests: {results.get('total_requests', 0)}
Failed Requests: {results.get('failed_requests', 0)}
Success Rate: {results.get('success_rate', 0):.2f}%

Performance KPIs:
- Average Response Time: {results.get('avg_response_time', 0):.3f}s
- 95th Percentile Response Time: {results.get('p95_response_time', 0):.3f}s
- Requests per Second: {results.get('rps', 0):.2f}
- Requests per Minute: {results.get('rpm', 0):.2f}

KPI Validation:
- Response Time < 2s: {'✅ PASS' if results.get('response_time_pass', False) else '❌ FAIL'}
- Memory Usage < 50MB: {'✅ PASS' if results.get('memory_pass', False) else '❌ FAIL'}
- Throughput > 100 req/min: {'✅ PASS' if results.get('throughput_pass', False) else '❌ FAIL'}

Overall Result: {'✅ PASS' if results.get('overall_pass', False) else '❌ FAIL'}
        """
        return report


# Load testing scenarios
class LightLoadTest(A1ZoningUser):
    """Light load testing scenario."""
    wait_time = between(2, 5)  # Slower requests for light load


class MediumLoadTest(A1ZoningUser):
    """Medium load testing scenario."""
    wait_time = between(1, 3)  # Standard load


class HeavyLoadTest(A1ZoningUser):
    """Heavy load testing scenario."""
    wait_time = between(0.5, 1.5)  # Faster requests for heavy load


class StressTest(A1ZoningUser):
    """Stress testing scenario."""
    wait_time = between(0.1, 0.5)  # Very fast requests for stress testing


# Configuration for different test scenarios
PERFORMANCE_SCENARIOS = {
    "light_load": {
        "users": 10,
        "spawn_rate": 2,
        "duration": "5m",
        "target_rpm": 50
    },
    "medium_load": {
        "users": 25,
        "spawn_rate": 5,
        "duration": "10m", 
        "target_rpm": 100
    },
    "heavy_load": {
        "users": 50,
        "spawn_rate": 10,
        "duration": "15m",
        "target_rpm": 150
    },
    "stress_test": {
        "users": 100,
        "spawn_rate": 20,
        "duration": "20m",
        "target_rpm": 200
    }
}


# Usage instructions
USAGE_INSTRUCTIONS = """
SmartPrints Load Testing Framework
=================================

1. Install Locust:
   pip install locust

2. Run A1-Zoning load test:
   locust -f tests/performance/locust_test.py --host=http://localhost:8001

3. Run API Gateway load test:
   locust -f tests/performance/locust_test.py --host=http://localhost:8000

4. Access web UI at http://localhost:8089

5. Configure test parameters:
   - Number of users
   - Spawn rate
   - Test duration

6. Monitor performance metrics:
   - Response times
   - Throughput (req/min)
   - Error rates
   - Memory usage

7. Validate KPIs:
   - Response time < 2s
   - Memory usage < 50MB
   - Throughput > 100 req/min

8. Generate performance report after testing
"""
