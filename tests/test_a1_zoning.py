"""
Tests for A1-Zoning Agent.

Comprehensive test suite for the zoning analysis agent including
unit tests, integration tests, and API endpoint tests.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from uuid import uuid4
from datetime import datetime

from fastapi.testclient import TestClient
from httpx import AsyncClient

from services.agents.a1_zoning.service import ZoningAgentService
from services.agents.a1_zoning.planner import ZoningPlanner
from services.agents.a1_zoning.solver import ZoningSolver
from services.agents.a1_zoning.validator import ZoningValidator
from services.agents.a1_zoning.models import (
    ZoningRequest, ZoningResponse, ZoningConfiguration
)
from services.agents.a1_zoning.main import app, get_zoning_service
from schemas.site import (
    SiteConstraints, ZoningClassification, SetbackType, 
    ValidationResult, SetbackRequirement
)
from schemas.base import Severity


class TestZoningPlanner:
    """Test cases for ZoningPlanner."""
    
    @pytest.fixture
    def planner(self):
        """Create planner instance for testing."""
        return ZoningPlanner()
    
    @pytest.fixture
    def sample_request(self):
        """Create sample zoning request."""
        return ZoningRequest(
            project_id=uuid4(),
            address="123 Main St, Anytown, USA",
            municipality="Anytown Planning Department",
            survey_pdf_url="https://example.com/survey.pdf",
            zoning_pdf_url="https://example.com/zoning.pdf",
            lot_area=1200.0,
            lot_frontage=30.0,
            lot_depth=40.0
        )
    
    @pytest.mark.asyncio
    async def test_plan_document_parsing(self, planner, sample_request):
        """Test document parsing strategy planning."""
        strategy = await planner.plan_document_parsing(sample_request)
        
        assert "document_types" in strategy
        assert "parsing_methods" in strategy
        assert "extraction_priorities" in strategy
        assert "quality_thresholds" in strategy
        assert "fallback_strategies" in strategy
        
        assert "survey_pdf" in strategy["document_types"]
        assert "zoning_pdf" in strategy["document_types"]
        assert "lot_boundaries" in strategy["extraction_priorities"]
    
    @pytest.mark.asyncio
    async def test_plan_zoning_analysis(self, planner, sample_request):
        """Test zoning analysis strategy planning."""
        parsed_data = {
            "lot_boundaries": [{"x": 0, "y": 0}, {"x": 30, "y": 0}, {"x": 30, "y": 40}, {"x": 0, "y": 40}],
            "zoning_classification": "residential_single",
            "setback_requirements": [{"type": "front", "distance": 6.0}]
        }
        
        strategy = await planner.plan_zoning_analysis(parsed_data, sample_request)
        
        assert "approach" in strategy
        assert "jurisdiction_analysis" in strategy
        assert "constraint_categories" in strategy
        assert "confidence_factors" in strategy
        assert "validation_level" in strategy
        
        assert strategy["approach"] in ["comprehensive_analysis", "standard_analysis_with_validation", "conservative_analysis_with_manual_review"]
    
    @pytest.mark.asyncio
    async def test_plan_constraint_calculation(self, planner, sample_request):
        """Test constraint calculation strategy planning."""
        parsed_data = {"lot_area": 1200.0}
        zoning_info = {"zoning_classification": "residential_single"}
        
        strategy = await planner.plan_constraint_calculation(parsed_data, zoning_info, sample_request)
        
        assert "calculation_methods" in strategy
        assert "setback_calculation" in strategy
        assert "parking_calculation" in strategy
        assert "coverage_calculation" in strategy
        assert "height_calculation" in strategy
        assert "optimization_objectives" in strategy
    
    @pytest.mark.asyncio
    async def test_plan_envelope_generation(self, planner, sample_request):
        """Test envelope generation strategy planning."""
        constraints = {
            "setback_requirements": [{"type": "front", "distance": 6.0}],
            "max_coverage": 0.4
        }
        
        strategy = await planner.plan_envelope_generation(constraints, sample_request)
        
        assert "generation_method" in strategy
        assert "optimization_criteria" in strategy
        assert "quality_checks" in strategy
        assert "fallback_options" in strategy


class TestZoningSolver:
    """Test cases for ZoningSolver."""
    
    @pytest.fixture
    def solver(self):
        """Create solver instance for testing."""
        return ZoningSolver()
    
    @pytest.fixture
    def sample_request(self):
        """Create sample zoning request."""
        return ZoningRequest(
            project_id=uuid4(),
            address="123 Main St, Anytown, USA",
            municipality="Anytown Planning Department",
            survey_pdf_url="https://example.com/survey.pdf",
            lot_area=1200.0,
            lot_frontage=30.0,
            lot_depth=40.0
        )
    
    @pytest.mark.asyncio
    async def test_parse_documents(self, solver, sample_request):
        """Test document parsing."""
        parsing_strategy = {
            "document_types": ["survey_pdf"],
            "parsing_methods": {"survey_pdf": "pdf_text_extraction_with_coordinate_mapping"},
            "extraction_priorities": ["lot_boundaries", "lot_area"],
            "fallback_strategies": ["manual_lot_input"]
        }
        
        parsed_data = await solver.parse_documents(sample_request, parsing_strategy)
        
        assert "lot_boundaries" in parsed_data
        assert "lot_area" in parsed_data
        assert "lot_dimensions" in parsed_data
        assert parsed_data["lot_area"] == 1200.0
    
    @pytest.mark.asyncio
    async def test_analyze_zoning_classification(self, solver, sample_request):
        """Test zoning classification analysis."""
        parsed_data = {
            "zoning_classification": "residential_single",
            "lot_area": 1200.0
        }
        analysis_strategy = {
            "confidence_factors": {"zoning_classification": 0.9}
        }
        
        zoning_info = await solver.analyze_zoning_classification(parsed_data, analysis_strategy, sample_request)
        
        assert "zoning_classification" in zoning_info
        assert "regulations" in zoning_info
        assert "allowed_uses" in zoning_info
        assert "development_potential" in zoning_info
        assert zoning_info["zoning_classification"] == "residential_single"
    
    @pytest.mark.asyncio
    async def test_calculate_constraints(self, solver, sample_request):
        """Test constraint calculation."""
        parsed_data = {
            "lot_area": 1200.0,
            "lot_dimensions": {"frontage": 30.0, "depth": 40.0},
            "setback_requirements": [{"type": "front", "distance": 6.0}],
            "parking_requirements": [{"use_type": "residential", "required_spaces": 2}]
        }
        zoning_info = {
            "zoning_classification": "residential_single",
            "allowed_uses": ["single_family"],
            "regulations": {"max_coverage": 0.4, "max_height": 10.0}
        }
        calculation_strategy = {
            "calculation_methods": {"setbacks": "geometric_calculation_with_code_validation"}
        }
        
        constraints = await solver.calculate_constraints(parsed_data, zoning_info, calculation_strategy, sample_request)
        
        assert "zoning_classification" in constraints
        assert "allowed_building_types" in constraints
        assert "setback_requirements" in constraints
        assert "parking_requirements" in constraints
        assert constraints["lot_area"] == 1200.0
        assert len(constraints["setback_requirements"]) > 0
    
    @pytest.mark.asyncio
    async def test_generate_buildable_envelopes(self, solver, sample_request):
        """Test buildable envelope generation."""
        constraints = {
            "lot_boundaries": [{"x": 0, "y": 0}, {"x": 30, "y": 0}, {"x": 30, "y": 40}, {"x": 0, "y": 40}],
            "lot_area": 1200.0,
            "setback_requirements": [
                SetbackRequirement(
                    agent_id="A1-Zoning",
                    project_id=sample_request.project_id,
                    setback_type=SetbackType.FRONT,
                    distance=6.0
                ),
                SetbackRequirement(
                    agent_id="A1-Zoning",
                    project_id=sample_request.project_id,
                    setback_type=SetbackType.SIDE,
                    distance=3.0
                ),
                SetbackRequirement(
                    agent_id="A1-Zoning",
                    project_id=sample_request.project_id,
                    setback_type=SetbackType.REAR,
                    distance=6.0
                )
            ],
            "max_coverage": 0.4,
            "max_height": 10.0,
            "max_stories": 2
        }
        envelope_strategy = {
            "generation_method": "direct_geometric_calculation",
            "optimization_criteria": ["maximize_area"]
        }
        
        envelopes = await solver.generate_buildable_envelopes(constraints, envelope_strategy, sample_request)
        
        assert "envelopes" in envelopes
        assert "total_buildable_area" in envelopes
        assert "lot_coverage_ratio" in envelopes
        assert len(envelopes["envelopes"]) > 0
        assert envelopes["total_buildable_area"] > 0


class TestZoningValidator:
    """Test cases for ZoningValidator."""
    
    @pytest.fixture
    def validator(self):
        """Create validator instance for testing."""
        return ZoningValidator()
    
    @pytest.fixture
    def sample_request(self):
        """Create sample zoning request."""
        return ZoningRequest(
            project_id=uuid4(),
            address="123 Main St, Anytown, USA",
            municipality="Anytown Planning Department",
            lot_area=1200.0,
            lot_frontage=30.0,
            lot_depth=40.0
        )
    
    @pytest.mark.asyncio
    async def test_validate_constraints(self, validator, sample_request):
        """Test constraint validation."""
        envelopes = {
            "envelopes": [Mock()],
            "total_buildable_area": 400.0,
            "lot_coverage_ratio": 0.33
        }
        constraints = {
            "lot_area": 1200.0,
            "lot_frontage": 30.0,
            "lot_depth": 40.0,
            "zoning_classification": "residential_single",
            "setback_requirements": [
                Mock(setback_type=SetbackType.FRONT, distance=6.0),
                Mock(setback_type=SetbackType.SIDE, distance=3.0),
                Mock(setback_type=SetbackType.REAR, distance=6.0)
            ],
            "parking_requirements": [
                Mock(use_type="residential", required_spaces=2, accessible_spaces=1)
            ],
            "max_coverage": 0.4,
            "max_height": 10.0,
            "max_stories": 2
        }
        
        # Mock envelope polygon
        mock_polygon = Mock()
        mock_polygon.area = 400.0
        mock_polygon.points = [
            Mock(x=3, y=6), Mock(x=27, y=6), Mock(x=27, y=34), Mock(x=3, y=34)
        ]
        envelopes["envelopes"][0].polygon = mock_polygon
        
        validation_results = await validator.validate_constraints(envelopes, constraints, sample_request)
        
        assert "is_valid" in validation_results
        assert "validation_results" in validation_results
        assert "warnings" in validation_results
        assert "errors" in validation_results
        assert "overall_score" in validation_results
        assert isinstance(validation_results["validation_results"], list)
    
    @pytest.mark.asyncio
    async def test_validate_lot_information(self, validator):
        """Test lot information validation."""
        constraints = {
            "lot_area": 1200.0,
            "lot_frontage": 30.0,
            "lot_depth": 40.0
        }
        request = Mock()
        
        results = await validator._validate_lot_information(constraints, request)
        
        assert isinstance(results, list)
        # Should pass validation for valid lot information
        assert all(result.is_valid for result in results)
    
    @pytest.mark.asyncio
    async def test_validate_invalid_lot_information(self, validator):
        """Test validation of invalid lot information."""
        constraints = {
            "lot_area": 0,  # Invalid
            "lot_frontage": -5,  # Invalid
            "lot_depth": 0  # Invalid
        }
        request = Mock()
        
        results = await validator._validate_lot_information(constraints, request)
        
        assert isinstance(results, list)
        # Should have validation failures
        assert any(not result.is_valid for result in results)
        assert any(result.severity == Severity.BLOCKER for result in results)


class TestZoningAgentService:
    """Test cases for ZoningAgentService."""
    
    @pytest.fixture
    def service(self):
        """Create service instance for testing."""
        return ZoningAgentService()
    
    @pytest.fixture
    def sample_request(self):
        """Create sample zoning request."""
        return ZoningRequest(
            project_id=uuid4(),
            address="123 Main St, Anytown, USA",
            municipality="Anytown Planning Department",
            survey_pdf_url="https://example.com/survey.pdf",
            lot_area=1200.0,
            lot_frontage=30.0,
            lot_depth=40.0
        )
    
    @pytest.mark.asyncio
    async def test_analyze_zoning(self, service, sample_request):
        """Test complete zoning analysis workflow."""
        result = await service.analyze_zoning(sample_request)
        
        assert isinstance(result, ZoningResponse)
        assert result.project_id == sample_request.project_id
        assert result.processing_time > 0
        assert 0 <= result.confidence_score <= 1
        assert isinstance(result.site_constraints, SiteConstraints)
        assert isinstance(result.data_sources, list)
        assert isinstance(result.warnings, list)
        assert isinstance(result.errors, list)
        assert isinstance(result.recommendations, list)
    
    @pytest.mark.asyncio
    async def test_workflow_state_tracking(self, service, sample_request):
        """Test workflow state tracking."""
        request_id = str(uuid4())
        
        # Start analysis
        result = await service.analyze_zoning(sample_request, request_id)
        
        # Check workflow state
        workflow_state = await service.get_workflow_status(request_id)
        assert workflow_state is None  # Should be cleaned up after completion
        
        # Test with active workflow
        service.active_workflows[request_id] = Mock()
        workflow_state = await service.get_workflow_status(request_id)
        assert workflow_state is not None
    
    @pytest.mark.asyncio
    async def test_cancel_workflow(self, service):
        """Test workflow cancellation."""
        request_id = str(uuid4())
        
        # Test canceling non-existent workflow
        cancelled = await service.cancel_workflow(request_id)
        assert not cancelled
        
        # Test canceling existing workflow
        service.active_workflows[request_id] = Mock()
        cancelled = await service.cancel_workflow(request_id)
        assert cancelled
        assert request_id not in service.active_workflows


class TestZoningAPI:
    """Test cases for A1-Zoning API endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        # Initialize a real service instance for testing
        import services.agents.a1_zoning.main as main_module
        if not main_module.zoning_service:
            main_module.zoning_service = ZoningAgentService()
        
        return TestClient(app)
    
    @pytest.fixture
    def sample_request_data(self):
        """Create sample request data."""
        return {
            "project_id": str(uuid4()),
            "address": "123 Main St, Anytown, USA",
            "municipality": "Anytown Planning Department",
            "survey_pdf_url": "https://example.com/survey.pdf",
            "lot_area": 1200.0,
            "lot_frontage": 30.0,
            "lot_depth": 40.0
        }
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data
        assert "services" in data
        assert "version" in data
        assert data["agent_id"] == "A1-Zoning"
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert data["service"] == "A1-Zoning Agent"
        assert data["version"] == "1.0.0"
        assert "endpoints" in data
    
    def test_config_endpoint(self, client):
        """Test configuration endpoint."""
        response = client.get("/config")
        assert response.status_code == 200
        
        data = response.json()
        assert data["agent_id"] == "A1-Zoning"
        assert data["version"] == "1.0.0"
        assert "capabilities" in data
        assert "configuration" in data
    
    def test_metrics_endpoint(self, client):
        """Test metrics endpoint."""
        response = client.get("/metrics")
        assert response.status_code == 200
        
        data = response.json()
        assert data["agent_id"] == "A1-Zoning"
        assert "total_requests" in data
        assert "successful_requests" in data
        assert "average_processing_time" in data
    
    @pytest.mark.asyncio
    async def test_analyze_endpoint(self, sample_request_data):
        """Test analyze endpoint."""
        # Initialize service for async client
        import services.agents.a1_zoning.main as main_module
        if not main_module.zoning_service:
            main_module.zoning_service = ZoningAgentService()
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/analyze", json=sample_request_data)
            assert response.status_code == 200
            
            data = response.json()
            assert "project_id" in data
            assert "processing_time" in data
            assert "confidence_score" in data
            assert "site_constraints" in data
    
    @pytest.fixture
    def mock_zoning_service(self):
        """Fixture to provide mock zoning service with FastAPI dependency override."""
        mock_service = Mock()
        
        async def get_mock_service():
            return mock_service
        
        # Set up the FastAPI dependency override
        app.dependency_overrides[get_zoning_service] = get_mock_service
        
        yield mock_service
        
        # Cleanup - clear overrides to prevent test pollution
        app.dependency_overrides.clear()
    
    def test_workflow_status_endpoint(self, client, mock_zoning_service):
        """Test workflow status endpoint."""
        request_id = str(uuid4())
        
        # Test non-existent workflow (should return 404)
        mock_zoning_service.get_workflow_status = AsyncMock(return_value=None)
        response = client.get(f"/workflow/{request_id}")
        assert response.status_code == 404
        
        # For success case, create a proper ZoningWorkflowState object
        from services.agents.a1_zoning.models import ZoningWorkflowState
        from datetime import datetime
        
        workflow_state = ZoningWorkflowState(
            request_id=request_id,
            project_id=uuid4(),
            current_step="analyzing_zoning",
            completed_steps=["document_parsing"],
            failed_steps=[],
            total_steps=4,
            progress_percentage=25.0,
            intermediate_results={},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        mock_zoning_service.get_workflow_status = AsyncMock(return_value=workflow_state)
        response = client.get(f"/workflow/{request_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["request_id"] == request_id
        assert data["progress_percentage"] == 25.0
    
    def test_cancel_workflow_endpoint(self, client, mock_zoning_service):
        """Test cancel workflow endpoint."""
        request_id = str(uuid4())
        
        # Test non-existent workflow (service returns False)
        mock_zoning_service.cancel_workflow = AsyncMock(return_value=False)
        response = client.post(f"/workflow/{request_id}/cancel")
        assert response.status_code == 404
        
        # Test with existing workflow (service returns True)
        mock_zoning_service.cancel_workflow = AsyncMock(return_value=True)
        response = client.post(f"/workflow/{request_id}/cancel")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "cancelled"
        assert data["request_id"] == request_id


class TestIntegration:
    """Integration tests for A1-Zoning agent."""
    
    @pytest.mark.asyncio
    async def test_end_to_end_analysis(self):
        """Test complete end-to-end zoning analysis."""
        service = ZoningAgentService()
        
        request = ZoningRequest(
            project_id=uuid4(),
            address="123 Main St, Anytown, USA",
            municipality="Anytown Planning Department",
            survey_pdf_url="https://example.com/survey.pdf",
            lot_area=1200.0,
            lot_frontage=30.0,
            lot_depth=40.0,
            building_type_preference="single_family"
        )
        
        # Perform analysis
        result = await service.analyze_zoning(request)
        
        # Validate result
        assert isinstance(result, ZoningResponse)
        assert result.is_valid
        assert result.confidence_score > 0.5
        assert result.processing_time > 0
        
        # Validate site constraints
        constraints = result.site_constraints
        assert constraints.project_id == request.project_id
        assert constraints.address == request.address
        assert constraints.municipality == request.municipality
        assert constraints.lot_area == 1200.0
        assert len(constraints.buildable_envelopes) > 0
        assert len(constraints.setback_requirements) > 0
    
    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling in analysis workflow."""
        service = ZoningAgentService()
        
        # Test with invalid request
        request = ZoningRequest(
            project_id=uuid4(),
            address="",  # Invalid empty address
            municipality="Anytown Planning Department"
        )
        
        with pytest.raises(Exception):  # Should raise validation error
            await service.analyze_zoning(request)
    
    @pytest.mark.asyncio
    async def test_workflow_state_management(self):
        """Test workflow state management."""
        service = ZoningAgentService()
        
        request = ZoningRequest(
            project_id=uuid4(),
            address="123 Main St, Anytown, USA",
            municipality="Anytown Planning Department",
            lot_area=1200.0,
            lot_frontage=30.0,
            lot_depth=40.0
        )
        
        request_id = str(uuid4())
        
        # Start analysis
        result = await service.analyze_zoning(request, request_id)
        
        # Verify workflow was cleaned up
        workflow_state = await service.get_workflow_status(request_id)
        assert workflow_state is None
        
        # Verify result is valid
        assert result is not None
        assert result.project_id == request.project_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
