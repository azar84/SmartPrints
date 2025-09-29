"""
Site-related schemas for SmartPrints.

Defines data contracts for site analysis, zoning constraints,
and site layout planning between agents A1 (Zoning) and A2 (Site Layout).
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from uuid import UUID

from pydantic import Field, field_validator

from .base import (
    ArtifactSchema, GeometryPoint, GeometryPolygon, 
    Dimensions, CodeReference, ValidationResult
)


class ZoningClassification(str, Enum):
    """Zoning classification types."""
    RESIDENTIAL_SINGLE = "residential_single"
    RESIDENTIAL_MULTI = "residential_multi"
    RESIDENTIAL_MIXED = "residential_mixed"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    AGRICULTURAL = "agricultural"
    SPECIAL_USE = "special_use"


class BuildingType(str, Enum):
    """Allowed building types."""
    SINGLE_FAMILY = "single_family"
    DUPLEX = "duplex"
    TOWNHOUSE = "townhouse"
    APARTMENT = "apartment"
    MIXED_USE = "mixed_use"


class SetbackType(str, Enum):
    """Types of setbacks."""
    FRONT = "front"
    SIDE = "side"
    REAR = "rear"
    STREET_SIDE = "street_side"


class SetbackRequirement(ArtifactSchema):
    """Setback requirement from zoning."""
    
    setback_type: SetbackType = Field(description="Type of setback")
    distance: float = Field(ge=0, description="Required distance in meters")
    measurement_from: str = Field(default="property_line", description="Measurement reference point")
    code_reference: Optional[CodeReference] = Field(default=None, description="Zoning code reference")
    notes: Optional[str] = Field(default=None, description="Additional notes or exceptions")


class ParkingRequirement(ArtifactSchema):
    """Parking requirements from zoning."""
    
    use_type: str = Field(description="Type of use (residential, commercial, etc.)")
    required_spaces: int = Field(ge=0, description="Number of required parking spaces")
    space_size: Dimensions = Field(description="Standard parking space dimensions")
    accessible_spaces: int = Field(default=0, ge=0, description="Required accessible spaces")
    covered_spaces: int = Field(default=0, ge=0, description="Required covered spaces")
    code_reference: Optional[CodeReference] = Field(default=None, description="Code reference")


class BuildableEnvelope(ArtifactSchema):
    """Buildable area envelope within zoning constraints."""
    
    polygon: GeometryPolygon = Field(description="Buildable area boundary")
    max_height: float = Field(ge=0, description="Maximum building height in meters")
    max_stories: int = Field(ge=1, description="Maximum number of stories")
    max_coverage: float = Field(ge=0, le=1, description="Maximum lot coverage ratio")
    min_setbacks: Dict[SetbackType, float] = Field(description="Minimum setback distances")
    height_restrictions: List[Dict[str, Any]] = Field(default_factory=list, description="Height restrictions")
    
    @field_validator('polygon')
    @classmethod
    def validate_envelope_size(cls, v: GeometryPolygon) -> GeometryPolygon:
        """Validate that envelope has reasonable size."""
        if len(v.points) < 3:
            raise ValueError("Buildable envelope must have at least 3 points")
        
        # Calculate approximate area (simplified)
        area = 0
        for i in range(len(v.points)):
            j = (i + 1) % len(v.points)
            area += v.points[i].x * v.points[j].y - v.points[j].x * v.points[i].y
        area = abs(area) / 2
        
        if area < 10:  # Less than 10 square meters
            raise ValueError("Buildable envelope too small")
        if area > 10000:  # More than 1 hectare
            raise ValueError("Buildable envelope too large")
        
        return v


class SiteConstraints(ArtifactSchema):
    """Complete site constraints from zoning analysis."""
    
    project_id: UUID = Field(description="Project identifier")
    address: str = Field(description="Site address")
    municipality: str = Field(description="Municipality/jurisdiction")
    zoning_classification: ZoningClassification = Field(description="Zoning classification")
    allowed_building_types: List[BuildingType] = Field(description="Permitted building types")
    
    # Lot information
    lot_area: float = Field(ge=0, description="Total lot area in square meters")
    lot_frontage: float = Field(ge=0, description="Lot frontage width in meters")
    lot_depth: float = Field(ge=0, description="Lot depth in meters")
    
    # Buildable areas
    buildable_envelopes: List[BuildableEnvelope] = Field(description="Available buildable areas")
    
    # Setback requirements
    setback_requirements: List[SetbackRequirement] = Field(description="Required setbacks")
    
    # Parking requirements
    parking_requirements: List[ParkingRequirement] = Field(description="Parking requirements")
    
    # Additional constraints
    max_far: Optional[float] = Field(default=None, ge=0, le=10, description="Maximum floor area ratio")
    max_units: Optional[int] = Field(default=None, ge=1, description="Maximum number of units")
    height_variance_allowed: bool = Field(default=False, description="Whether height variances are permitted")
    
    # Validation results
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Zoning validation results")
    
    # Metadata
    zoning_analysis_date: str = Field(description="Date of zoning analysis")
    code_version: str = Field(description="Building code version used")
    notes: Optional[str] = Field(default=None, description="Additional notes or exceptions")


class DrivewayType(str, Enum):
    """Types of driveway configurations."""
    STRAIGHT = "straight"
    CURVED = "curved"
    T_SHAPED = "t_shaped"
    CIRCULAR = "circular"
    PARALLEL = "parallel"


class GarageType(str, Enum):
    """Types of garage configurations."""
    ATTACHED = "attached"
    DETACHED = "detached"
    CARPORT = "carport"
    UNDER_BUILDING = "under_building"


class SitePlan(ArtifactSchema):
    """Site layout plan with building placement and circulation."""
    
    project_id: UUID = Field(description="Project identifier")
    
    # Building footprint
    building_footprints: List[GeometryPolygon] = Field(description="Building footprints by level")
    building_heights: List[float] = Field(description="Building heights by level in meters")
    
    # Circulation
    driveway_type: DrivewayType = Field(description="Driveway configuration")
    driveway_polygon: Optional[GeometryPolygon] = Field(default=None, description="Driveway geometry")
    turning_radius: float = Field(default=6.0, ge=3.0, le=15.0, description="Minimum turning radius in meters")
    
    # Parking
    parking_spaces: List[GeometryPolygon] = Field(default_factory=list, description="Parking space geometries")
    garage_type: Optional[GarageType] = Field(default=None, description="Garage configuration")
    garage_polygon: Optional[GeometryPolygon] = Field(default=None, description="Garage geometry")
    
    # Outdoor areas
    walkways: List[GeometryPolygon] = Field(default_factory=list, description="Walkway geometries")
    outdoor_areas: List[GeometryPolygon] = Field(default_factory=list, description="Outdoor amenity areas")
    landscaping_zones: List[GeometryPolygon] = Field(default_factory=list, description="Landscaping areas")
    
    # Utilities and access
    utility_easements: List[GeometryPolygon] = Field(default_factory=list, description="Utility easement areas")
    fire_access: List[GeometryPolygon] = Field(default_factory=list, description="Fire department access routes")
    
    # Solar and environmental
    solar_exposure_zones: Optional[List[GeometryPolygon]] = Field(default=None, description="Solar exposure areas")
    drainage_areas: List[GeometryPolygon] = Field(default_factory=list, description="Drainage zones")
    
    # Validation
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Site plan validation results")
    
    # Performance metrics
    lot_coverage_ratio: float = Field(ge=0, le=1, description="Building coverage ratio")
    impervious_coverage: float = Field(ge=0, le=1, description="Impervious surface coverage")
    green_space_ratio: float = Field(ge=0, le=1, description="Green space ratio")
    
    @field_validator('building_footprints')
    @classmethod
    def validate_footprint_count(cls, v: List[GeometryPolygon]) -> List[GeometryPolygon]:
        """Validate number of building footprints."""
        if len(v) > 5:  # Reasonable limit for residential
            raise ValueError("Too many building levels")
        return v
    
    @field_validator('building_heights')
    @classmethod
    def validate_height_count(cls, v: List[float], info) -> List[float]:
        """Validate that heights match footprint count."""
        if 'building_footprints' in info.data:
            if len(v) != len(info.data['building_footprints']):
                raise ValueError("Building heights must match footprint count")
        return v
