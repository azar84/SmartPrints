"""
A1 - Zoning Agent Service Implementation.

Main service class that orchestrates the zoning analysis workflow
including document parsing, constraint calculation, and validation.
"""

import asyncio
from typing import Optional, Dict, Any, List
from uuid import uuid4
from datetime import datetime, timedelta

from fastapi import HTTPException
from tenacity import retry, stop_after_attempt, wait_exponential

from ...shared.logging import get_logger, log_agent_activity
from ...shared.config import get_settings
from .models import (
    ZoningRequest, ZoningResponse, ZoningWorkflowState,
    ZoningAnalysisStep, ZoningConfiguration
)
from .planner import ZoningPlanner
from .solver import ZoningSolver
from .validator import ZoningValidator
from schemas.site import SiteConstraints


class ZoningAgentService:
    """
    Zoning analysis agent service.
    
    Orchestrates the complete zoning analysis workflow:
    1. Document parsing and data extraction
    2. Constraint calculation and envelope generation
    3. Validation and quality assurance
    4. Result compilation and caching
    """
    
    def __init__(self, config: Optional[ZoningConfiguration] = None):
        """Initialize the zoning agent service."""
        self.logger = get_logger(__name__)
        self.settings = get_settings()
        self.config = config or ZoningConfiguration()
        
        # Initialize components
        self.planner = ZoningPlanner()
        self.solver = ZoningSolver()
        self.validator = ZoningValidator()
        
        # Workflow state tracking
        self.active_workflows: Dict[str, ZoningWorkflowState] = {}
        
        self.logger.info(
            "Zoning agent service initialized",
            config=self.config.model_dump(),
            environment=self.settings.environment
        )
    
    async def analyze_zoning(
        self, 
        request: ZoningRequest,
        request_id: Optional[str] = None
    ) -> ZoningResponse:
        """
        Perform comprehensive zoning analysis.
        
        Args:
            request: Zoning analysis request
            request_id: Optional request ID for tracking
            
        Returns:
            Complete zoning analysis response
            
        Raises:
            HTTPException: If analysis fails
        """
        request_id = request_id or str(uuid4())
        
        self.logger.info(
            "Starting zoning analysis",
            request_id=request_id,
            project_id=str(request.project_id),
            address=request.address,
            municipality=request.municipality
        )
        
        # Create workflow state
        workflow_state = ZoningWorkflowState(
            request_id=request_id,
            project_id=request.project_id,
            total_steps=6,  # Document parsing, constraint calculation, validation, etc.
            progress_percentage=0.0  # Start at 0%
        )
        
        self.active_workflows[request_id] = workflow_state
        
        try:
            # Execute analysis workflow
            result = await self._execute_analysis_workflow(request, workflow_state, request_id)
            
            # Clean up workflow state
            del self.active_workflows[request_id]
            
            self.logger.info(
                "Zoning analysis completed successfully",
                request_id=request_id,
                project_id=str(request.project_id),
                processing_time=result.processing_time,
                confidence_score=result.confidence_score
            )
            
            return result
            
        except Exception as e:
            # Clean up on error
            if request_id in self.active_workflows:
                del self.active_workflows[request_id]
            
            self.logger.error(
                "Zoning analysis failed",
                request_id=request_id,
                project_id=str(request.project_id),
                error=str(e),
                error_type=type(e).__name__
            )
            
            raise HTTPException(
                status_code=500,
                detail=f"Zoning analysis failed: {str(e)}"
            )
    
    async def _execute_analysis_workflow(
        self,
        request: ZoningRequest,
        workflow_state: ZoningWorkflowState,
        request_id: str
    ) -> ZoningResponse:
        """Execute the complete zoning analysis workflow."""
        start_time = datetime.utcnow()
        
        try:
            # Step 1: Document parsing and data extraction
            await self._update_workflow_step(workflow_state, "document_parsing", "running")
            parsed_data = await self._parse_documents(request)
            await self._update_workflow_step(workflow_state, "document_parsing", "completed")
            
            # Step 2: Zoning classification analysis
            await self._update_workflow_step(workflow_state, "zoning_classification", "running")
            zoning_info = await self._analyze_zoning_classification(parsed_data, request)
            await self._update_workflow_step(workflow_state, "zoning_classification", "completed")
            
            # Step 3: Constraint calculation
            await self._update_workflow_step(workflow_state, "constraint_calculation", "running")
            constraints = await self._calculate_constraints(parsed_data, zoning_info, request)
            await self._update_workflow_step(workflow_state, "constraint_calculation", "completed")
            
            # Step 4: Buildable envelope generation
            await self._update_workflow_step(workflow_state, "envelope_generation", "running")
            envelopes = await self._generate_buildable_envelopes(constraints, request)
            await self._update_workflow_step(workflow_state, "envelope_generation", "completed")
            
            # Step 5: Validation and quality assurance
            await self._update_workflow_step(workflow_state, "validation", "running")
            validation_results = await self._validate_constraints(envelopes, constraints, request)
            await self._update_workflow_step(workflow_state, "validation", "completed")
            
            # Step 6: Result compilation
            await self._update_workflow_step(workflow_state, "result_compilation", "running")
            result = await self._compile_results(
                request, parsed_data, constraints, envelopes, 
                validation_results, start_time, request_id
            )
            await self._update_workflow_step(workflow_state, "result_compilation", "completed")
            
            # Update final workflow state
            workflow_state.final_result = result
            workflow_state.progress_percentage = 100.0
            workflow_state.updated_at = datetime.utcnow()
            
            return result
            
        except Exception as e:
            # Mark current step as failed
            if workflow_state.current_step:
                await self._update_workflow_step(workflow_state, workflow_state.current_step, "failed")
            
            workflow_state.failed_steps.append(workflow_state.current_step or "unknown")
            workflow_state.updated_at = datetime.utcnow()
            
            raise
    
    async def _parse_documents(self, request: ZoningRequest) -> Dict[str, Any]:
        """Parse input documents and extract relevant data."""
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="document_parsing",
            project_id=str(request.project_id),
            details={
                "survey_pdf": request.survey_pdf_url is not None,
                "zoning_pdf": request.zoning_pdf_url is not None,
                "topo_dwg": request.topo_dwg_url is not None
            }
        )
        
        # Use planner to determine parsing strategy
        parsing_strategy = await self.planner.plan_document_parsing(request)
        
        # Execute document parsing using solver
        parsed_data = await self.solver.parse_documents(request, parsing_strategy)
        
        return parsed_data
    
    async def _analyze_zoning_classification(
        self, 
        parsed_data: Dict[str, Any], 
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """Analyze zoning classification and regulations."""
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="zoning_classification_analysis",
            project_id=str(request.project_id)
        )
        
        # Use planner to determine analysis approach
        analysis_strategy = await self.planner.plan_zoning_analysis(parsed_data, request)
        
        # Execute zoning analysis using solver
        zoning_info = await self.solver.analyze_zoning_classification(
            parsed_data, analysis_strategy, request
        )
        
        return zoning_info
    
    async def _calculate_constraints(
        self, 
        parsed_data: Dict[str, Any], 
        zoning_info: Dict[str, Any], 
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """Calculate zoning constraints and requirements."""
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="constraint_calculation",
            project_id=str(request.project_id)
        )
        
        # Use planner to determine constraint calculation approach
        calculation_strategy = await self.planner.plan_constraint_calculation(
            parsed_data, zoning_info, request
        )
        
        # Execute constraint calculation using solver
        constraints = await self.solver.calculate_constraints(
            parsed_data, zoning_info, calculation_strategy, request
        )
        
        return constraints
    
    async def _generate_buildable_envelopes(
        self, 
        constraints: Dict[str, Any], 
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """Generate buildable area envelopes."""
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="envelope_generation",
            project_id=str(request.project_id)
        )
        
        # Use planner to determine envelope generation strategy
        envelope_strategy = await self.planner.plan_envelope_generation(constraints, request)
        
        # Execute envelope generation using solver
        envelopes = await self.solver.generate_buildable_envelopes(
            constraints, envelope_strategy, request
        )
        
        return envelopes
    
    async def _validate_constraints(
        self, 
        envelopes: Dict[str, Any], 
        constraints: Dict[str, Any], 
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """Validate calculated constraints and envelopes."""
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="constraint_validation",
            project_id=str(request.project_id)
        )
        
        # Execute validation using validator
        validation_results = await self.validator.validate_constraints(
            envelopes, constraints, request
        )
        
        return validation_results
    
    async def _compile_results(
        self,
        request: ZoningRequest,
        parsed_data: Dict[str, Any],
        constraints: Dict[str, Any],
        envelopes: Dict[str, Any],
        validation_results: Dict[str, Any],
        start_time: datetime,
        request_id: str
    ) -> ZoningResponse:
        """Compile final results into response."""
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Create site constraints object
        site_constraints = SiteConstraints(
            agent_id="A1-Zoning",
            project_id=request.project_id,
            address=request.address,
            municipality=request.municipality,
            zoning_classification=constraints.get("zoning_classification"),
            allowed_building_types=constraints.get("allowed_building_types", []),
            lot_area=constraints.get("lot_area", 0),
            lot_frontage=constraints.get("lot_frontage", 0),
            lot_depth=constraints.get("lot_depth", 0),
            buildable_envelopes=envelopes.get("envelopes", []),
            setback_requirements=constraints.get("setback_requirements", []),
            parking_requirements=constraints.get("parking_requirements", []),
            max_far=constraints.get("max_far"),
            max_units=constraints.get("max_units"),
            height_variance_allowed=constraints.get("height_variance_allowed", False),
            validation_results=validation_results.get("validation_results", []),
            zoning_analysis_date=datetime.utcnow().isoformat(),
            code_version=constraints.get("code_version", "Unknown")
        )
        
        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(
            parsed_data, constraints, validation_results
        )
        
        # Extract data sources
        data_sources = self._extract_data_sources(parsed_data, request)
        
        # Generate warnings and recommendations
        warnings = validation_results.get("warnings", [])
        recommendations = self._generate_recommendations(constraints, validation_results)
        
        # Check if result is valid
        is_valid = validation_results.get("is_valid", True) and confidence_score >= self.config.min_confidence_threshold
        
        return ZoningResponse(
            project_id=request.project_id,
            request_id=request_id,  # Use the actual request_id string
            site_constraints=site_constraints,
            processing_time=processing_time,
            confidence_score=confidence_score,
            data_sources=data_sources,
            warnings=warnings,
            errors=validation_results.get("errors", []),
            recommendations=recommendations,
            is_valid=is_valid,
            validation_errors=validation_results.get("validation_errors", [])
        )
    
    def _calculate_confidence_score(
        self,
        parsed_data: Dict[str, Any],
        constraints: Dict[str, Any],
        validation_results: Dict[str, Any]
    ) -> float:
        """Calculate confidence score for the analysis."""
        # Base confidence
        confidence = 1.0
        
        # Check if we have actual parsed data vs defaults
        survey_confidence = parsed_data.get("parsing_confidence", 0.3)
        zoning_confidence = parsed_data.get("parsing_confidence", 0.3)
        
        # Weight the confidence based on data source quality
        confidence *= (survey_confidence * 0.6 + zoning_confidence * 0.4)
        
        # Reduce confidence based on data availability
        if not parsed_data.get("lot_boundaries"):
            confidence -= 0.2
        if not parsed_data.get("lot_area"):
            confidence -= 0.2
        if not parsed_data.get("zoning_classification"):
            confidence -= 0.2
        
        # Reduce confidence based on validation issues
        if validation_results.get("has_warnings"):
            confidence -= 0.1
        if validation_results.get("has_errors"):
            confidence -= 0.2
        
        # Ensure minimum confidence
        return max(confidence, 0.0)
    
    def _extract_data_sources(self, parsed_data: Dict[str, Any], request: ZoningRequest) -> List[str]:
        """Extract list of data sources used."""
        sources = []
        
        if request.survey_pdf_url:
            sources.append("Survey PDF")
        if request.zoning_pdf_url:
            sources.append("Zoning PDF")
        if request.topo_dwg_url:
            sources.append("Topographic DWG")
        if parsed_data.get("municipal_database"):
            sources.append("Municipal Database")
        
        return sources
    
    def _generate_recommendations(
        self,
        constraints: Dict[str, Any],
        validation_results: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        # Add recommendations based on constraints
        if constraints.get("height_variance_allowed"):
            recommendations.append("Consider applying for height variance if needed")
        
        if constraints.get("max_coverage", 0) < 0.4:
            recommendations.append("Low coverage ratio allows for outdoor amenities")
        
        # Add recommendations based on validation results
        if validation_results.get("parking_insufficient"):
            recommendations.append("Consider alternative parking solutions")
        
        return recommendations
    
    async def _update_workflow_step(
        self,
        workflow_state: ZoningWorkflowState,
        step_name: str,
        status: str
    ) -> None:
        """Update workflow step status."""
        workflow_state.current_step = step_name
        workflow_state.updated_at = datetime.utcnow()
        
        if status == "completed":
            workflow_state.completed_steps.append(step_name)
        elif status == "failed":
            workflow_state.failed_steps.append(step_name)
        
        # Update progress
        total_completed = len(workflow_state.completed_steps)
        workflow_state.progress_percentage = (total_completed / workflow_state.total_steps) * 100
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def get_workflow_status(self, request_id: str) -> Optional[ZoningWorkflowState]:
        """Get workflow status by request ID."""
        return self.active_workflows.get(request_id)
    
    async def cancel_workflow(self, request_id: str) -> bool:
        """Cancel an active workflow."""
        if request_id in self.active_workflows:
            workflow = self.active_workflows[request_id]
            workflow.updated_at = datetime.utcnow()
            del self.active_workflows[request_id]
            return True
        return False
