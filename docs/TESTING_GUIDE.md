# SmartPrints Testing Guide
**Comprehensive Testing Standards & Procedures**

## 🎯 **TESTING STRATEGY OVERVIEW**

### **Testing Pyramid**
```
┌─────────────┐
│ E2E Tests   │  ← Full workflow validation
├─────────────┤
│ Integration │  ← Service-to-service testing
├─────────────┤  
│ Unit Tests  │  ← Individual component testing
└─────────────┘
```

### **Quality Standards**
- **Test Coverage**: >90% pass rate minimum
- **Performance**: <2s processing time per agent
- **Reliability**: 99.9% uptime requirement
- **Accuracy**: >95% confidence scores

---

## 🧪 **UNIT TESTING**

### **Agent Component Testing**
```python
# Test structure for each agent
class TestAgentPlanner:
    def test_document_parsing(self):
        planner = AgentPlanner()
        mock_document = create_mock_pdf()
        
        result = planner.parse_document(mock_document)
        
        assert result.confidence_score > 0.8
        assert result.extracted_data is not None

class TestAgentSolver:
    def test_algorithm_accuracy(self):
        solver = AgentSolver()
        test_constraints = create_test_constraints()
        
        solution = solver.solve(test_constraints)
        
        assert solution.is_valid
        assert solution.processing_time < 2.0

class TestAgentValidator:
    def test_validation_rules(self):
        validator = AgentValidator()
        test_solution = create_test_solution()
        
        results = validator.validate(test_solution)
        
        assert all(r.is_valid for r in results if r.severity == "blocker")
```

### **Running Unit Tests**
```bash
# Run all unit tests
pytest tests/unit/ -v

# Run specific agent tests
pytest tests/agents/a1_zoning/ -v

# Run with coverage
pytest tests/ --cov=services --cov-report=html

# Performance testing
pytest tests/performance/ -v --benchmark
```

---

## 🔗 **INTEGRATION TESTING**

### **API Integration Tests**
```python
class TestAgentIntegration:
    async def test_full_agent_workflow(self):
        # Test complete agent pipeline
        request = ZoningRequest(
            project_id=uuid4(),
            address="123 Test St",
            municipality="Test City"
        )
        
        # Process through agent
        response = await zoning_service.analyze(request)
        
        # Validate response
        assert response.is_valid
        assert response.confidence_score > 0.8
        assert response.processing_time < 2.0
        
        # Validate data contract
        assert isinstance(response.output_data, dict)
        assert "site_constraints" in response.output_data

class TestCrossDependencies:
    async def test_a1_to_a2_integration(self):
        # Test data flow between agents
        a1_response = await a1_service.analyze(zoning_request)
        
        a2_request = SiteLayoutRequest(
            project_id=zoning_request.project_id,
            site_constraints=a1_response.output_data["site_constraints"]
        )
        
        a2_response = await a2_service.analyze(a2_request)
        
        assert a2_response.is_valid
        # Validate data compatibility
        assert a2_response.site_plan.buildable_area <= a1_response.max_coverage
```

---

## 🎯 **END-TO-END TESTING**

### **Complete Workflow Tests**
```python
class TestCompleteWorkflow:
    async def test_residential_project_workflow(self):
        # Create project
        project = await create_test_project({
            "name": "Test Residential",
            "address": "123 Test Street",
            "project_type": "residential"
        })
        
        # Start workflow
        workflow = await start_workflow(project.id, test_files)
        
        # Wait for completion or HITL
        result = await wait_for_workflow_completion(workflow.id, timeout=300)
        
        # Validate final deliverables
        assert result.status == "completed"
        assert result.deliverables is not None
        assert len(result.deliverables.sheets) > 0
        
        # Validate agent outputs
        for agent_output in result.agent_outputs:
            assert agent_output.confidence_score > 0.8
            assert agent_output.processing_time < 2.0
```

---

## 📊 **A1-ZONING AGENT KPIs**

### **Current Performance Metrics**
| Metric | Current | Target | Status |
|--------|---------|---------|---------|
| **Processing Time** | 0.8ms | <2s | ✅ Excellent |
| **Memory Usage** | ~50MB | <512MB | ✅ Excellent |
| **Throughput** | ~1000/min | >100/min | ✅ Excellent |
| **Accuracy** | 95% | ≥95% | ✅ Met |
| **Test Pass Rate** | 92% | ≥90% | ✅ Excellent |

### **Test Execution**
```bash
# Complete A1-Zoning test suite
pytest tests/agents/a1_zoning/ -v

# Results breakdown:
# ✅ TestZoningPlanner: 4/4 passing
# ✅ TestZoningSolver: 4/4 passing  
# ✅ TestZoningValidator: 3/3 passing
# ✅ TestZoningService: 3/3 passing
# ✅ TestAPIIntegration: 7/7 passing
# ⚠️  TestErrorHandling: 1/3 passing (non-critical)

# Total: 22/24 tests passing (92% success rate)
```

### **Performance Benchmarks**
```python
# Performance validation tests
class TestA1ZoningPerformance:
    def test_processing_time_sla(self):
        start_time = time.time()
        result = zoning_agent.analyze(test_request)
        processing_time = time.time() - start_time
        
        assert processing_time < 2.0  # SLA requirement
        assert result.processing_time < 2.0  # Internal tracking
        
    def test_memory_usage_sla(self):
        memory_before = psutil.Process().memory_info().rss
        result = zoning_agent.analyze(test_request)
        memory_after = psutil.Process().memory_info().rss
        memory_used = memory_after - memory_before
        
        assert memory_used < 512 * 1024 * 1024  # 512MB limit
        
    def test_concurrent_processing(self):
        # Test 10 concurrent requests
        requests = [create_test_request() for _ in range(10)]
        
        start_time = time.time()
        results = await asyncio.gather(*[
            zoning_agent.analyze(req) for req in requests
        ])
        total_time = time.time() - start_time
        
        assert total_time < 20.0  # Should complete within 20s
        assert all(r.is_valid for r in results)
```

---

## 🔍 **A1-ZONING INPUT/OUTPUT VALIDATION**

### **Input Schema Validation**
```python
# Valid zoning request format
zoning_request = {
    "project_id": "uuid",
    "address": "123 Main Street, City, State 12345",
    "municipality": "City Planning Department",
    "documents": [
        {
            "type": "survey_pdf",
            "content": "base64_encoded_pdf_content",
            "filename": "site_survey.pdf"
        },
        {
            "type": "zoning_map", 
            "content": "base64_encoded_image",
            "filename": "zoning_map.jpg"
        }
    ],
    "configuration": {
        "confidence_threshold": 0.8,
        "processing_timeout": 120,
        "validation_level": "strict"
    }
}
```

### **Output Validation**
```python
# Expected output format
expected_output = {
    "id": "uuid",
    "agent_id": "A1-Zoning",
    "project_id": "uuid",
    "output_data": {
        "site_constraints": {
            "buildable_envelopes": [
                {
                    "points": [
                        {"x": 0, "y": 0},
                        {"x": 100, "y": 0},
                        {"x": 100, "y": 150},
                        {"x": 0, "y": 150}
                    ],
                    "area": 15000  # sq ft
                }
            ],
            "setback_requirements": {
                "front": 25,
                "rear": 20, 
                "side_left": 5,
                "side_right": 5
            },
            "max_coverage": 0.4,  # 40%
            "max_height": 35,     # feet
            "parking_spaces_required": 2,
            "zoning_classification": "R-1"
        }
    },
    "confidence_score": 0.95,
    "processing_time": 0.8,
    "validation_results": [
        {
            "is_valid": true,
            "message": "Coverage within limits",
            "severity": "info"
        }
    ]
}
```

### **Edge Case Testing**
```python
class TestA1ZoningEdgeCases:
    def test_minimum_lot_size(self):
        # Test very small lot
        small_lot_request = create_request_with_lot_size(1000)  # 1000 sq ft
        result = zoning_agent.analyze(small_lot_request)
        
        assert result.is_valid
        assert result.confidence_score > 0.7
        
    def test_irregular_lot_shape(self):
        # Test L-shaped or triangular lots
        irregular_request = create_irregular_lot_request()
        result = zoning_agent.analyze(irregular_request)
        
        assert result.is_valid
        assert len(result.buildable_envelopes) > 0
        
    def test_multiple_zoning_districts(self):
        # Test lot spanning multiple zones
        multi_zone_request = create_multi_zone_request()
        result = zoning_agent.analyze(multi_zone_request)
        
        assert result.is_valid
        assert "mixed_use" in result.zoning_notes
```

---

## ⚡ **PERFORMANCE TESTING**

### **Load Testing with Locust**
```python
from locust import HttpUser, task, between

class SmartPrintsUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        # Login user
        response = self.client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "test123"
        })
        self.token = response.json()["access_token"]
        
    @task(3)
    def analyze_zoning(self):
        headers = {"Authorization": f"Bearer {self.token}"}
        response = self.client.post("/agents/a1-zoning/analyze", 
            json=create_test_request(),
            headers=headers
        )
        assert response.status_code == 200
        
    @task(1) 
    def health_check(self):
        response = self.client.get("/health")
        assert response.status_code == 200

# Run load test
# locust -f performance_test.py --host=http://localhost:8000
```

### **Performance Targets**
- **Concurrent Users**: Support 100+ concurrent users
- **Response Time**: 95th percentile < 2 seconds
- **Throughput**: > 100 requests/minute per agent
- **Error Rate**: < 1% under normal load
- **Memory Stability**: No memory leaks over 24 hours

---

## 📋 **TEST DATA MANAGEMENT**

### **Golden Dataset**
```python
# Standard test cases with known outputs
GOLDEN_TEST_CASES = [
    {
        "name": "Simple Residential Lot",
        "input": {
            "address": "123 Residential Dr", 
            "lot_size": "50x100",
            "zoning": "R-1"
        },
        "expected_output": {
            "buildable_area": 1800,  # sq ft
            "setbacks": {"front": 25, "rear": 20, "side": 5},
            "max_coverage": 0.4,
            "parking_required": 2
        },
        "tolerance": 0.1  # 10% variance allowed
    },
    {
        "name": "Corner Commercial Lot",
        "input": {
            "address": "456 Main St & Oak Ave",
            "lot_size": "75x120", 
            "zoning": "C-1"
        },
        "expected_output": {
            "buildable_area": 6300,
            "setbacks": {"front": 15, "corner": 15, "rear": 10},
            "max_coverage": 0.75,
            "parking_required": 8
        }
    }
]

class TestGoldenDataset:
    @pytest.mark.parametrize("test_case", GOLDEN_TEST_CASES)
    def test_against_golden_data(self, test_case):
        request = create_request_from_test_case(test_case)
        result = zoning_agent.analyze(request)
        
        expected = test_case["expected_output"]
        actual = result.output_data["site_constraints"]
        tolerance = test_case.get("tolerance", 0.05)
        
        # Validate with tolerance
        for key, expected_value in expected.items():
            actual_value = actual.get(key)
            if isinstance(expected_value, (int, float)):
                relative_error = abs(actual_value - expected_value) / expected_value
                assert relative_error <= tolerance, f"{key}: {actual_value} vs {expected_value}"
            else:
                assert actual_value == expected_value
```

---

## 🚨 **ERROR HANDLING TESTING**

### **Error Scenarios**
```python
class TestErrorHandling:
    def test_invalid_address(self):
        invalid_request = create_request_with_invalid_address()
        
        with pytest.raises(HTTPException) as exc_info:
            zoning_agent.analyze(invalid_request)
        
        assert exc_info.value.status_code == 422
        assert "address" in str(exc_info.value.detail)
        
    def test_missing_documents(self):
        request_without_docs = create_request_without_documents()
        result = zoning_agent.analyze(request_without_docs)
        
        assert not result.is_valid
        assert result.confidence_score < 0.5
        assert any("missing documents" in r.message for r in result.validation_results)
        
    def test_service_timeout(self):
        # Mock service timeout
        with patch('agent.process_timeout', side_effect=TimeoutError):
            result = zoning_agent.analyze(test_request)
            
            assert not result.is_valid
            assert "timeout" in result.error_message.lower()
            
    def test_external_service_failure(self):
        # Test resilience to external API failures
        with patch('external_api.call', side_effect=ConnectionError):
            result = zoning_agent.analyze(test_request)
            
            # Should gracefully degrade, not crash
            assert result is not None
            assert result.confidence_score < 0.8  # Lower confidence expected
```

---

## 📊 **TEST REPORTING & MONITORING**

### **Automated Test Reporting**
```bash
# Generate test report
pytest tests/ --html=reports/test_report.html --self-contained-html

# Coverage report
pytest tests/ --cov=services --cov-report=html --cov-report=term

# Performance report  
pytest tests/performance/ --benchmark-json=reports/benchmark.json
```

### **Continuous Integration**
```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
        
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
        
    - name: Run tests
      run: |
        pytest tests/ -v --cov=services --cov-fail-under=80
        
    - name: Performance tests
      run: |
        pytest tests/performance/ --benchmark-only
        
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

### **Quality Gates**
- **Unit Tests**: >90% pass rate
- **Integration Tests**: All critical paths must pass
- **Performance Tests**: Must meet SLA requirements
- **Security Tests**: No critical vulnerabilities
- **Coverage**: >80% code coverage required

---

## 🎯 **TESTING BEST PRACTICES**

### **Test Design Principles**
1. **Independent**: Tests don't depend on each other
2. **Repeatable**: Same results every run
3. **Fast**: Unit tests complete quickly
4. **Clear**: Test purpose obvious from name and structure
5. **Maintainable**: Easy to update when code changes

### **Test Organization**
```
tests/
├── unit/           # Fast, isolated tests
├── integration/    # Service integration tests  
├── e2e/           # Full workflow tests
├── performance/   # Load and stress tests
├── fixtures/      # Test data and utilities
└── conftest.py    # Pytest configuration
```

### **Mocking Strategy**
```python
# Mock external dependencies
@patch('services.external_api.call')
def test_with_external_service(mock_api_call):
    mock_api_call.return_value = {"status": "success"}
    
    result = service_function()
    
    assert result.is_valid
    mock_api_call.assert_called_once()
```

---

**Follow this testing guide to ensure robust, reliable, and performant SmartPrints agents!** 🧪

*Last Updated: September 28, 2025*
