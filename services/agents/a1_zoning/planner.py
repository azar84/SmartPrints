"""
A1 - Zoning Agent Planner.

LLM-powered planning component that determines the optimal strategy
for zoning analysis based on input documents and requirements.
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from ...shared.logging import get_logger, log_agent_activity
from ...shared.config import get_settings
from .models import ZoningRequest, ZoningConfiguration


class ZoningPlanner:
    """
    LLM-powered planner for zoning analysis strategy determination.
    
    Analyzes input documents and requirements to determine the optimal
    approach for zoning analysis, document parsing, and constraint calculation.
    """
    
    def __init__(self, config: Optional[ZoningConfiguration] = None):
        """Initialize the zoning planner."""
        self.logger = get_logger(__name__)
        self.settings = get_settings()
        self.config = config or ZoningConfiguration()
        
        # Initialize LLM clients
        self.openai_client = None
        self.anthropic_client = None
        
        if self.settings.llm.openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=self.settings.llm.openai_api_key)
        
        if self.settings.llm.anthropic_api_key:
            self.anthropic_client = AsyncAnthropic(api_key=self.settings.llm.anthropic_api_key)
    
    async def plan_document_parsing(self, request: ZoningRequest) -> Dict[str, Any]:
        """
        Plan document parsing strategy based on available documents.
        
        Args:
            request: Zoning analysis request
            
        Returns:
            Parsing strategy configuration
        """
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="planning_document_parsing",
            project_id=str(request.project_id)
        )
        
        # Determine available document types
        available_docs = []
        if request.survey_pdf_url:
            available_docs.append("survey_pdf")
        if request.zoning_pdf_url:
            available_docs.append("zoning_pdf")
        if request.topo_dwg_url:
            available_docs.append("topo_dwg")
        
        # Create parsing strategy
        strategy = {
            "document_types": available_docs,
            "parsing_methods": self._determine_parsing_methods(available_docs),
            "extraction_priorities": self._determine_extraction_priorities(request),
            "quality_thresholds": {
                "min_confidence": 0.7,
                "require_manual_review": len(available_docs) < 2
            },
            "fallback_strategies": self._get_fallback_strategies(available_docs)
        }
        
        self.logger.info(
            "Document parsing strategy planned",
            project_id=str(request.project_id),
            strategy=strategy
        )
        
        return strategy
    
    async def plan_zoning_analysis(
        self, 
        parsed_data: Dict[str, Any], 
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """
        Plan zoning analysis approach based on parsed data.
        
        Args:
            parsed_data: Data extracted from documents
            request: Original zoning request
            
        Returns:
            Zoning analysis strategy
        """
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="planning_zoning_analysis",
            project_id=str(request.project_id)
        )
        
        # Analyze data quality and completeness
        data_quality = self._assess_data_quality(parsed_data)
        
        # Determine analysis approach
        analysis_strategy = {
            "approach": self._determine_analysis_approach(data_quality, request),
            "jurisdiction_analysis": self._plan_jurisdiction_analysis(request),
            "constraint_categories": self._identify_constraint_categories(parsed_data),
            "confidence_factors": self._calculate_confidence_factors(data_quality),
            "validation_level": self._determine_validation_level(data_quality)
        }
        
        # Use LLM for complex analysis planning if enabled
        if self.config.enable_ai_analysis and self.openai_client:
            analysis_strategy = await self._enhance_with_llm_analysis(
                analysis_strategy, parsed_data, request
            )
        
        self.logger.info(
            "Zoning analysis strategy planned",
            project_id=str(request.project_id),
            strategy=analysis_strategy
        )
        
        return analysis_strategy
    
    async def plan_constraint_calculation(
        self,
        parsed_data: Dict[str, Any],
        zoning_info: Dict[str, Any],
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """
        Plan constraint calculation approach.
        
        Args:
            parsed_data: Parsed document data
            zoning_info: Zoning classification information
            request: Original request
            
        Returns:
            Constraint calculation strategy
        """
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="planning_constraint_calculation",
            project_id=str(request.project_id)
        )
        
        strategy = {
            "calculation_methods": self._determine_calculation_methods(zoning_info),
            "setback_calculation": self._plan_setback_calculation(parsed_data),
            "parking_calculation": self._plan_parking_calculation(parsed_data),
            "coverage_calculation": self._plan_coverage_calculation(parsed_data),
            "height_calculation": self._plan_height_calculation(parsed_data),
            "optimization_objectives": self._determine_optimization_objectives(request)
        }
        
        self.logger.info(
            "Constraint calculation strategy planned",
            project_id=str(request.project_id),
            strategy=strategy
        )
        
        return strategy
    
    async def plan_envelope_generation(
        self,
        constraints: Dict[str, Any],
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """
        Plan buildable envelope generation approach.
        
        Args:
            constraints: Calculated constraints
            request: Original request
            
        Returns:
            Envelope generation strategy
        """
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="planning_envelope_generation",
            project_id=str(request.project_id)
        )
        
        strategy = {
            "generation_method": self._determine_generation_method(constraints),
            "optimization_criteria": self._determine_optimization_criteria(request),
            "quality_checks": self._plan_quality_checks(constraints),
            "fallback_options": self._plan_fallback_options(constraints)
        }
        
        self.logger.info(
            "Envelope generation strategy planned",
            project_id=str(request.project_id),
            strategy=strategy
        )
        
        return strategy
    
    def _determine_parsing_methods(self, available_docs: List[str]) -> Dict[str, str]:
        """Determine parsing methods for each document type."""
        methods = {}
        
        for doc_type in available_docs:
            if doc_type == "survey_pdf":
                methods[doc_type] = "pdf_text_extraction_with_coordinate_mapping"
            elif doc_type == "zoning_pdf":
                methods[doc_type] = "pdf_text_extraction_with_table_parsing"
            elif doc_type == "topo_dwg":
                methods[doc_type] = "dwg_geometry_extraction_with_layer_analysis"
        
        return methods
    
    def _determine_extraction_priorities(self, request: ZoningRequest) -> List[str]:
        """Determine extraction priorities based on request."""
        priorities = []
        
        # Always prioritize lot information
        priorities.append("lot_boundaries")
        priorities.append("lot_area")
        priorities.append("lot_dimensions")
        
        # Add zoning-specific priorities
        if request.zoning_pdf_url:
            priorities.extend(["zoning_classification", "setback_requirements"])
        
        # Add survey-specific priorities
        if request.survey_pdf_url:
            priorities.extend(["property_lines", "easements", "utilities"])
        
        # Add topographic priorities
        if request.topo_dwg_url:
            priorities.extend(["elevation_data", "slope_analysis", "drainage"])
        
        return priorities
    
    def _get_fallback_strategies(self, available_docs: List[str]) -> List[str]:
        """Get fallback strategies for missing documents."""
        fallbacks = []
        
        if "survey_pdf" not in available_docs:
            fallbacks.append("manual_lot_input")
        
        if "zoning_pdf" not in available_docs:
            fallbacks.append("municipal_database_query")
            fallbacks.append("default_zoning_assumptions")
        
        if "topo_dwg" not in available_docs:
            fallbacks.append("assume_level_site")
        
        return fallbacks
    
    def _assess_data_quality(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the quality of parsed data."""
        quality_score = 1.0
        issues = []
        
        # Check for required data
        required_fields = ["lot_boundaries", "zoning_classification"]
        for field in required_fields:
            if field not in parsed_data or not parsed_data[field]:
                quality_score -= 0.3
                issues.append(f"Missing {field}")
        
        # Check data completeness
        if parsed_data.get("setback_requirements"):
            if len(parsed_data["setback_requirements"]) < 3:
                quality_score -= 0.1
                issues.append("Incomplete setback requirements")
        
        return {
            "overall_score": max(quality_score, 0.0),
            "issues": issues,
            "confidence_level": "high" if quality_score > 0.8 else "medium" if quality_score > 0.5 else "low"
        }
    
    def _determine_analysis_approach(
        self, 
        data_quality: Dict[str, Any], 
        request: ZoningRequest
    ) -> str:
        """Determine the analysis approach based on data quality."""
        if data_quality["overall_score"] > 0.8:
            return "comprehensive_analysis"
        elif data_quality["overall_score"] > 0.5:
            return "standard_analysis_with_validation"
        else:
            return "conservative_analysis_with_manual_review"
    
    def _plan_jurisdiction_analysis(self, request: ZoningRequest) -> Dict[str, Any]:
        """Plan jurisdiction-specific analysis."""
        return {
            "municipality": request.municipality,
            "code_version": "latest",  # Could be enhanced to detect specific versions
            "analysis_depth": "standard",
            "custom_requirements": []
        }
    
    def _identify_constraint_categories(self, parsed_data: Dict[str, Any]) -> List[str]:
        """Identify constraint categories to analyze."""
        categories = ["setbacks", "coverage", "height", "parking"]
        
        # Add specific categories based on parsed data
        if parsed_data.get("environmental_constraints"):
            categories.append("environmental")
        
        if parsed_data.get("accessibility_requirements"):
            categories.append("accessibility")
        
        return categories
    
    def _calculate_confidence_factors(self, data_quality: Dict[str, Any]) -> Dict[str, float]:
        """Calculate confidence factors for different aspects."""
        base_confidence = data_quality["overall_score"]
        
        return {
            "document_parsing": base_confidence,
            "zoning_classification": base_confidence * 0.9,
            "constraint_calculation": base_confidence * 0.8,
            "envelope_generation": base_confidence * 0.7
        }
    
    def _determine_validation_level(self, data_quality: Dict[str, Any]) -> str:
        """Determine validation level based on data quality."""
        if data_quality["overall_score"] > 0.8:
            return "standard"
        elif data_quality["overall_score"] > 0.5:
            return "enhanced"
        else:
            return "comprehensive"
    
    async def _enhance_with_llm_analysis(
        self,
        strategy: Dict[str, Any],
        parsed_data: Dict[str, Any],
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """Enhance strategy using LLM analysis."""
        try:
            prompt = self._create_analysis_prompt(strategy, parsed_data, request)
            
            if self.openai_client:
                response = await self.openai_client.chat.completions.create(
                    model=self.settings.llm.openai_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self.settings.llm.openai_temperature,
                    max_tokens=self.settings.llm.openai_max_tokens
                )
                
                llm_insights = response.choices[0].message.content
                strategy["llm_insights"] = llm_insights
                strategy["ai_enhanced"] = True
            
        except Exception as e:
            self.logger.warning(f"LLM enhancement failed: {e}")
            strategy["ai_enhanced"] = False
        
        return strategy
    
    def _create_analysis_prompt(
        self,
        strategy: Dict[str, Any],
        parsed_data: Dict[str, Any],
        request: ZoningRequest
    ) -> str:
        """Create prompt for LLM analysis enhancement."""
        return f"""
        Analyze this zoning analysis scenario and provide strategic insights:
        
        Project: {request.address}
        Municipality: {request.municipality}
        Building Type: {request.building_type_preference or 'Not specified'}
        
        Available Data: {list(parsed_data.keys())}
        Current Strategy: {strategy['approach']}
        
        Provide insights on:
        1. Potential zoning challenges
        2. Optimization opportunities
        3. Risk factors
        4. Recommended analysis depth
        
        Keep response concise and actionable.
        """
    
    def _determine_calculation_methods(self, zoning_info: Dict[str, Any]) -> Dict[str, str]:
        """Determine calculation methods for different constraints."""
        return {
            "setbacks": "geometric_calculation_with_code_validation",
            "coverage": "area_calculation_with_envelope_optimization",
            "height": "elevation_based_calculation",
            "parking": "use_based_calculation_with_accessibility"
        }
    
    def _plan_setback_calculation(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Plan setback calculation approach."""
        return {
            "method": "property_line_based",
            "considerations": ["front", "side", "rear", "street_side"],
            "precision": "centimeter",
            "validation": "code_compliance_check"
        }
    
    def _plan_parking_calculation(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Plan parking calculation approach."""
        return {
            "method": "use_based_requirement",
            "space_dimensions": {"standard": "2.6x5.2m", "accessible": "3.6x5.2m"},
            "accessibility_ratio": 0.05,
            "considerations": ["garage_spaces", "driveway_access"]
        }
    
    def _plan_coverage_calculation(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Plan lot coverage calculation approach."""
        return {
            "method": "footprint_area_ratio",
            "precision": "square_meter",
            "considerations": ["building_footprint", "accessory_structures"]
        }
    
    def _plan_height_calculation(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Plan height calculation approach."""
        return {
            "method": "elevation_difference",
            "reference_point": "grade_level",
            "considerations": ["roof_type", "mechanical_equipment"]
        }
    
    def _determine_optimization_objectives(self, request: ZoningRequest) -> List[str]:
        """Determine optimization objectives based on request."""
        objectives = ["maximize_buildable_area"]
        
        if request.max_budget:
            objectives.append("cost_optimization")
        
        if request.timeline:
            objectives.append("timeline_optimization")
        
        return objectives
    
    def _determine_generation_method(self, constraints: Dict[str, Any]) -> str:
        """Determine envelope generation method."""
        if constraints.get("complex_setbacks"):
            return "iterative_geometric_optimization"
        else:
            return "direct_geometric_calculation"
    
    def _determine_optimization_criteria(self, request: ZoningRequest) -> List[str]:
        """Determine optimization criteria."""
        criteria = ["maximize_area", "minimize_setbacks"]
        
        if request.building_type_preference == "single_family":
            criteria.append("optimize_privacy")
        
        return criteria
    
    def _plan_quality_checks(self, constraints: Dict[str, Any]) -> List[str]:
        """Plan quality checks for envelope generation."""
        checks = ["geometry_validity", "code_compliance", "accessibility"]
        
        if constraints.get("environmental_constraints"):
            checks.append("environmental_compliance")
        
        return checks
    
    def _plan_fallback_options(self, constraints: Dict[str, Any]) -> List[str]:
        """Plan fallback options for envelope generation."""
        options = ["conservative_envelope", "manual_adjustment"]
        
        if constraints.get("variance_possible"):
            options.append("variance_application")
        
        return options
