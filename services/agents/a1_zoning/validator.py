"""
A1 - Zoning Agent Validator.

Rules-based validation component that ensures zoning analysis results
meet code compliance requirements and quality standards.
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

from ...shared.logging import get_logger, log_agent_activity
from ...shared.config import get_settings
from .models import ZoningRequest, ZoningConfiguration
from schemas.site import (
    SiteConstraints, BuildableEnvelope, SetbackRequirement,
    ValidationResult, CodeReference, SetbackType
)
from schemas.base import Severity


class ZoningValidator:
    """
    Rules-based validator for zoning analysis results.
    
    Validates calculated constraints, buildable envelopes, and
    overall analysis quality against building codes and regulations.
    """
    
    def __init__(self, config: Optional[ZoningConfiguration] = None):
        """Initialize the zoning validator."""
        self.logger = get_logger(__name__)
        self.settings = get_settings()
        self.config = config or ZoningConfiguration()
        
        # Validation rules database
        self.validation_rules = self._initialize_validation_rules()
    
    async def validate_constraints(
        self,
        envelopes: Dict[str, Any],
        constraints: Dict[str, Any],
        request: ZoningRequest
    ) -> Dict[str, Any]:
        """
        Validate calculated constraints and envelopes.
        
        Args:
            envelopes: Generated buildable envelopes
            constraints: Calculated constraints
            request: Original request
            
        Returns:
            Validation results
        """
        log_agent_activity(
            agent_id="A1-Zoning",
            activity="validating_constraints",
            project_id=str(request.project_id)
        )
        
        validation_results = {
            "is_valid": True,
            "validation_results": [],
            "warnings": [],
            "errors": [],
            "has_warnings": False,
            "has_errors": False,
            "overall_score": 1.0
        }
        
        # Validate lot information
        lot_validation = await self._validate_lot_information(constraints, request)
        validation_results["validation_results"].extend(lot_validation)
        
        # Validate zoning classification
        zoning_validation = await self._validate_zoning_classification(constraints)
        validation_results["validation_results"].extend(zoning_validation)
        
        # Validate setback requirements
        setback_validation = await self._validate_setback_requirements(constraints)
        validation_results["validation_results"].extend(setback_validation)
        
        # Validate parking requirements
        parking_validation = await self._validate_parking_requirements(constraints)
        validation_results["validation_results"].extend(parking_validation)
        
        # Validate buildable envelopes
        envelope_validation = await self._validate_buildable_envelopes(envelopes, constraints)
        validation_results["validation_results"].extend(envelope_validation)
        
        # Validate coverage and FAR limits
        coverage_validation = await self._validate_coverage_limits(constraints)
        validation_results["validation_results"].extend(coverage_validation)
        
        # Validate height limits
        height_validation = await self._validate_height_limits(constraints)
        validation_results["validation_results"].extend(height_validation)
        
        # Calculate overall validation score
        validation_results = self._calculate_overall_validation(validation_results)
        
        self.logger.info(
            "Constraints validation completed",
            project_id=str(request.project_id),
            is_valid=validation_results["is_valid"],
            warnings_count=len(validation_results["warnings"]),
            errors_count=len(validation_results["errors"])
        )
        
        return validation_results
    
    async def _validate_lot_information(
        self, 
        constraints: Dict[str, Any], 
        request: ZoningRequest
    ) -> List[ValidationResult]:
        """Validate lot information."""
        results = []
        
        # Validate lot area
        lot_area = constraints.get("lot_area", 0)
        if lot_area <= 0:
            results.append(ValidationResult(
                is_valid=False,
                message="Lot area must be greater than zero",
                severity=Severity.BLOCKER,
                code_reference=CodeReference(
                    jurisdiction="IBC 2021",
                    section="R101.2",
                    description="Minimum lot area requirements"
                ),
                suggestions=["Provide valid lot area from survey or manual input"]
            ))
        elif lot_area < 300:  # Minimum 300 sqm for residential
            results.append(ValidationResult(
                is_valid=False,
                message=f"Lot area {lot_area} sqm is below minimum requirement",
                severity=Severity.WARNING,
                code_reference=CodeReference(
                    jurisdiction="IBC 2021",
                    section="R101.2",
                    description="Minimum lot area requirements"
                ),
                suggestions=["Consider lot consolidation or variance application"]
            ))
        
        # Validate lot dimensions
        lot_frontage = constraints.get("lot_frontage", 0)
        lot_depth = constraints.get("lot_depth", 0)
        
        if lot_frontage <= 0 or lot_depth <= 0:
            results.append(ValidationResult(
                is_valid=False,
                message="Lot dimensions must be greater than zero",
                severity=Severity.BLOCKER,
                suggestions=["Provide valid lot dimensions"]
            ))
        elif lot_frontage < 10:  # Minimum 10m frontage
            results.append(ValidationResult(
                is_valid=False,
                message=f"Lot frontage {lot_frontage}m is below minimum requirement",
                severity=Severity.WARNING,
                code_reference=CodeReference(
                    jurisdiction="IBC 2021",
                    section="R101.2",
                    description="Minimum lot frontage requirements"
                ),
                suggestions=["Consider lot consolidation or variance application"]
            ))
        
        return results
    
    async def _validate_zoning_classification(self, constraints: Dict[str, Any]) -> List[ValidationResult]:
        """Validate zoning classification."""
        results = []
        
        zoning_classification = constraints.get("zoning_classification")
        if not zoning_classification:
            results.append(ValidationResult(
                is_valid=False,
                message="Zoning classification is required",
                severity=Severity.BLOCKER,
                suggestions=["Provide zoning classification from documents or municipal database"]
            ))
        else:
            # Validate against known classifications
            valid_classifications = [
                "residential_single", "residential_multi", "residential_mixed",
                "commercial", "industrial", "agricultural", "special_use"
            ]
            
            if zoning_classification not in valid_classifications:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Unknown zoning classification: {zoning_classification}",
                    severity=Severity.WARNING,
                    suggestions=["Verify zoning classification with municipal authorities"]
                ))
        
        return results
    
    async def _validate_setback_requirements(self, constraints: Dict[str, Any]) -> List[ValidationResult]:
        """Validate setback requirements."""
        results = []
        
        setback_requirements = constraints.get("setback_requirements", [])
        
        if not setback_requirements:
            results.append(ValidationResult(
                is_valid=False,
                message="Setback requirements are required",
                severity=Severity.BLOCKER,
                suggestions=["Provide setback requirements from zoning documents"]
            ))
        else:
            # Check for required setback types
            setback_types = {req.setback_type for req in setback_requirements}
            required_types = {SetbackType.FRONT, SetbackType.SIDE, SetbackType.REAR}
            
            missing_types = required_types - setback_types
            if missing_types:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Missing setback requirements: {[t.value for t in missing_types]}",
                    severity=Severity.WARNING,
                    suggestions=["Add missing setback requirements"]
                ))
            
            # Validate setback distances
            for setback in setback_requirements:
                if setback.distance < 0:
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Negative setback distance for {setback.setback_type.value}",
                        severity=Severity.BLOCKER,
                        suggestions=["Provide positive setback distance"]
                    ))
                elif setback.distance > 50:  # Unreasonably large setback
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Excessive setback distance for {setback.setback_type.value}: {setback.distance}m",
                        severity=Severity.WARNING,
                        suggestions=["Verify setback distance with municipal authorities"]
                    ))
        
        return results
    
    async def _validate_parking_requirements(self, constraints: Dict[str, Any]) -> List[ValidationResult]:
        """Validate parking requirements."""
        results = []
        
        parking_requirements = constraints.get("parking_requirements", [])
        
        if not parking_requirements:
            results.append(ValidationResult(
                is_valid=False,
                message="Parking requirements are required",
                severity=Severity.WARNING,
                code_reference=CodeReference(
                    jurisdiction="IBC 2021",
                    section="R302.7",
                    description="Parking requirements"
                ),
                suggestions=["Provide parking requirements from zoning documents"]
            ))
        else:
            for parking in parking_requirements:
                if parking.required_spaces < 0:
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Negative parking requirement for {parking.use_type}",
                        severity=Severity.BLOCKER,
                        suggestions=["Provide positive parking requirement"]
                    ))
                
                if parking.accessible_spaces < 0:
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Negative accessible parking requirement for {parking.use_type}",
                        severity=Severity.BLOCKER,
                        suggestions=["Provide positive accessible parking requirement"]
                    ))
                
                # Check accessible space ratio
                if parking.required_spaces > 0:
                    accessible_ratio = parking.accessible_spaces / parking.required_spaces
                    if accessible_ratio < 0.05:  # Minimum 5% accessible spaces
                        results.append(ValidationResult(
                            is_valid=False,
                            message=f"Insufficient accessible parking for {parking.use_type}",
                            severity=Severity.WARNING,
                            code_reference=CodeReference(
                                jurisdiction="ADA",
                                section="502",
                                description="Accessible parking requirements"
                            ),
                            suggestions=["Ensure minimum 5% accessible parking spaces"]
                        ))
        
        return results
    
    async def _validate_buildable_envelopes(
        self, 
        envelopes: Dict[str, Any], 
        constraints: Dict[str, Any]
    ) -> List[ValidationResult]:
        """Validate buildable envelopes."""
        results = []
        
        envelope_list = envelopes.get("envelopes", [])
        
        if not envelope_list:
            results.append(ValidationResult(
                is_valid=False,
                message="No buildable envelopes generated",
                severity=Severity.BLOCKER,
                suggestions=["Check setback requirements and lot boundaries"]
            ))
        else:
            for envelope in envelope_list:
                # Validate envelope area
                if envelope.polygon.area <= 0:
                    results.append(ValidationResult(
                        is_valid=False,
                        message="Buildable envelope has zero or negative area",
                        severity=Severity.BLOCKER,
                        suggestions=["Check setback requirements and lot boundaries"]
                    ))
                
                # Validate envelope dimensions
                min_x = min(point.x for point in envelope.polygon.points)
                max_x = max(point.x for point in envelope.polygon.points)
                min_y = min(point.y for point in envelope.polygon.points)
                max_y = max(point.y for point in envelope.polygon.points)
                
                width = max_x - min_x
                depth = max_y - min_y
                
                if width < 3:  # Minimum 3m width
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Buildable envelope width {width}m is too narrow",
                        severity=Severity.WARNING,
                        suggestions=["Consider reducing setbacks or lot consolidation"]
                    ))
                
                if depth < 3:  # Minimum 3m depth
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Buildable envelope depth {depth}m is too shallow",
                        severity=Severity.WARNING,
                        suggestions=["Consider reducing setbacks or lot consolidation"]
                    ))
                
                # Validate coverage ratio
                lot_area = constraints.get("lot_area", 1)
                coverage_ratio = envelope.polygon.area / lot_area
                
                max_coverage = constraints.get("max_coverage", 1.0)
                # Use tolerance for floating point comparison (allow small precision errors)
                tolerance = 1e-10
                if coverage_ratio > (max_coverage + tolerance):
                    results.append(ValidationResult(
                        is_valid=False,
                        message=f"Coverage ratio {coverage_ratio:.2f} exceeds maximum {max_coverage:.2f}",
                        severity=Severity.BLOCKER,
                        code_reference=CodeReference(
                            jurisdiction="IBC 2021",
                            section="R101.2",
                            description="Maximum lot coverage requirements"
                        ),
                        suggestions=["Reduce building footprint or apply for variance"]
                    ))
        
        return results
    
    async def _validate_coverage_limits(self, constraints: Dict[str, Any]) -> List[ValidationResult]:
        """Validate coverage and FAR limits."""
        results = []
        
        max_coverage = constraints.get("max_coverage")
        max_far = constraints.get("max_far")
        
        if max_coverage is not None:
            if max_coverage <= 0 or max_coverage > 1:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Invalid maximum coverage ratio: {max_coverage}",
                    severity=Severity.WARNING,
                    suggestions=["Coverage ratio should be between 0 and 1"]
                ))
        
        if max_far is not None:
            if max_far <= 0 or max_far > 10:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Invalid maximum FAR: {max_far}",
                    severity=Severity.WARNING,
                    suggestions=["FAR should be between 0 and 10"]
                ))
        
        # Validate FAR vs coverage relationship
        if max_coverage is not None and max_far is not None:
            if max_far < max_coverage:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"FAR {max_far} is less than coverage ratio {max_coverage}",
                    severity=Severity.WARNING,
                    suggestions=["FAR should typically be greater than or equal to coverage ratio"]
                ))
        
        return results
    
    async def _validate_height_limits(self, constraints: Dict[str, Any]) -> List[ValidationResult]:
        """Validate height limits."""
        results = []
        
        max_height = constraints.get("max_height")
        max_stories = constraints.get("max_stories")
        
        if max_height is not None:
            if max_height <= 0:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Invalid maximum height: {max_height}m",
                    severity=Severity.WARNING,
                    suggestions=["Height should be greater than zero"]
                ))
            elif max_height > 100:  # Unreasonably high
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Excessive maximum height: {max_height}m",
                    severity=Severity.WARNING,
                    suggestions=["Verify height limit with municipal authorities"]
                ))
        
        if max_stories is not None:
            if max_stories <= 0:
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Invalid maximum stories: {max_stories}",
                    severity=Severity.WARNING,
                    suggestions=["Story count should be greater than zero"]
                ))
            elif max_stories > 20:  # Unreasonably high
                results.append(ValidationResult(
                    is_valid=False,
                    message=f"Excessive maximum stories: {max_stories}",
                    severity=Severity.WARNING,
                    suggestions=["Verify story limit with municipal authorities"]
                ))
        
        return results
    
    def _calculate_overall_validation(self, validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall validation score and status."""
        results = validation_results["validation_results"]
        
        # Count issues by severity
        blocker_count = sum(1 for r in results if r.severity == Severity.BLOCKER)
        warning_count = sum(1 for r in results if r.severity == Severity.WARNING)
        info_count = sum(1 for r in results if r.severity == Severity.INFO)
        
        # Calculate overall score
        total_issues = len(results)
        if total_issues == 0:
            overall_score = 1.0
        else:
            # Weight by severity
            score = 1.0 - (blocker_count * 0.5 + warning_count * 0.2 + info_count * 0.1)
            overall_score = max(score, 0.0)
        
        # Determine overall validity
        is_valid = blocker_count == 0 and overall_score >= self.config.min_confidence_threshold
        
        # Categorize results
        warnings = [r.message for r in results if r.severity == Severity.WARNING]
        errors = [r.message for r in results if r.severity == Severity.BLOCKER]
        
        validation_results.update({
            "is_valid": is_valid,
            "warnings": warnings,
            "errors": errors,
            "has_warnings": warning_count > 0,
            "has_errors": blocker_count > 0,
            "overall_score": overall_score,
            "severity_counts": {
                "blocker": blocker_count,
                "warning": warning_count,
                "info": info_count
            }
        })
        
        return validation_results
    
    def _initialize_validation_rules(self) -> Dict[str, Any]:
        """Initialize validation rules database."""
        return {
            "minimum_lot_area": 300,  # square meters
            "minimum_frontage": 10,   # meters
            "minimum_envelope_width": 3,  # meters
            "minimum_envelope_depth": 3,  # meters
            "maximum_reasonable_height": 100,  # meters
            "maximum_reasonable_stories": 20,
            "minimum_accessible_parking_ratio": 0.05,  # 5%
            "maximum_reasonable_setback": 50,  # meters
            "maximum_reasonable_coverage": 1.0,
            "maximum_reasonable_far": 10.0
        }
