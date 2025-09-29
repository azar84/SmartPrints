"""
Planning-related schemas for SmartPrints.

Defines data contracts for floor plan generation, room layout,
and spatial organization between agents A3 (Floor Plans) and related agents.
"""

from enum import Enum
from typing import List, Optional, Dict, Any, Tuple
from uuid import UUID

from pydantic import Field, field_validator

from .base import (
    ArtifactSchema, GeometryPoint, GeometryPolygon, 
    Dimensions, CodeReference, ValidationResult
)


class RoomType(str, Enum):
    """Standard room types."""
    # Living spaces
    LIVING_ROOM = "living_room"
    DINING_ROOM = "dining_room"
    KITCHEN = "kitchen"
    FAMILY_ROOM = "family_room"
    STUDY = "study"
    LIBRARY = "library"
    
    # Bedrooms
    MASTER_BEDROOM = "master_bedroom"
    BEDROOM = "bedroom"
    NURSERY = "nursery"
    
    # Bathrooms
    MASTER_BATHROOM = "master_bathroom"
    FULL_BATHROOM = "full_bathroom"
    HALF_BATHROOM = "half_bathroom"
    POWDER_ROOM = "powder_room"
    
    # Utility spaces
    LAUNDRY = "laundry"
    MUDROOM = "mudroom"
    PANTRY = "pantry"
    STORAGE = "storage"
    CLOSET = "closet"
    WALK_IN_CLOSET = "walk_in_closet"
    
    # Circulation
    HALLWAY = "hallway"
    CORRIDOR = "corridor"
    STAIRWELL = "stairwell"
    FOYER = "foyer"
    ENTRANCE = "entrance"
    
    # Special spaces
    GARAGE = "garage"
    WORKSHOP = "workshop"
    OFFICE = "office"
    GYM = "gym"
    MEDIA_ROOM = "media_room"
    WINE_CELLAR = "wine_cellar"


class AccessibilityLevel(str, Enum):
    """Accessibility compliance levels."""
    NONE = "none"
    ADA_COMPLIANT = "ada_compliant"
    UNIVERSAL_DESIGN = "universal_design"


class Room(ArtifactSchema):
    """Individual room definition with constraints and properties."""
    
    room_id: str = Field(description="Unique room identifier")
    room_type: RoomType = Field(description="Type of room")
    name: str = Field(description="Human-readable room name")
    
    # Geometry
    polygon: GeometryPolygon = Field(description="Room boundary polygon")
    floor_level: int = Field(ge=0, description="Floor level (0=ground, 1=first floor, etc.)")
    
    # Dimensions
    area: float = Field(ge=0, description="Room area in square meters")
    min_width: float = Field(ge=1.0, description="Minimum clear width in meters")
    min_length: float = Field(ge=1.0, description="Minimum clear length in meters")
    ceiling_height: float = Field(default=2.7, ge=2.0, le=4.0, description="Ceiling height in meters")
    
    # Functional requirements
    required_fixtures: List[str] = Field(default_factory=list, description="Required fixtures")
    required_outlets: int = Field(default=0, ge=0, description="Required electrical outlets")
    required_windows: int = Field(default=0, ge=0, description="Required windows")
    natural_light_requirement: float = Field(default=0.1, ge=0, le=1, description="Natural light ratio requirement")
    
    # Accessibility
    accessibility_level: AccessibilityLevel = Field(default=AccessibilityLevel.NONE, description="Accessibility compliance")
    door_clear_width: float = Field(default=0.81, ge=0.81, description="Required door clear width in meters")
    
    # Adjacency preferences
    preferred_adjacent_rooms: List[RoomType] = Field(default_factory=list, description="Preferred adjacent room types")
    avoided_adjacent_rooms: List[RoomType] = Field(default_factory=list, description="Avoided adjacent room types")
    
    # Special requirements
    sound_insulation_required: bool = Field(default=False, description="Sound insulation requirement")
    fire_separation_required: bool = Field(default=False, description="Fire separation requirement")
    mechanical_ventilation_required: bool = Field(default=False, description="Mechanical ventilation requirement")
    
    # Validation
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Room validation results")
    
    @field_validator('area')
    @classmethod
    def validate_room_area(cls, v: float, info) -> float:
        """Validate room area against minimum requirements."""
        if 'room_type' in info.data:
            room_type = info.data['room_type']
            
            # Minimum area requirements by room type
            min_areas = {
                RoomType.BEDROOM: 9.0,  # 9 sqm minimum for bedroom
                RoomType.MASTER_BEDROOM: 12.0,  # 12 sqm minimum for master
                RoomType.KITCHEN: 6.0,  # 6 sqm minimum for kitchen
                RoomType.LIVING_ROOM: 12.0,  # 12 sqm minimum for living room
                RoomType.FULL_BATHROOM: 3.5,  # 3.5 sqm minimum for full bath
                RoomType.HALF_BATHROOM: 2.0,  # 2 sqm minimum for half bath
            }
            
            if room_type in min_areas and v < min_areas[room_type]:
                raise ValueError(f"Room area {v} sqm below minimum for {room_type} ({min_areas[room_type]} sqm)")
        
        return v


class Corridor(ArtifactSchema):
    """Corridor or hallway definition."""
    
    corridor_id: str = Field(description="Unique corridor identifier")
    name: str = Field(description="Corridor name")
    
    # Geometry
    polygon: GeometryPolygon = Field(description="Corridor boundary polygon")
    floor_level: int = Field(ge=0, description="Floor level")
    
    # Dimensions
    width: float = Field(ge=1.2, le=3.0, description="Corridor width in meters")
    length: float = Field(ge=0, description="Corridor length in meters")
    ceiling_height: float = Field(default=2.7, ge=2.0, le=4.0, description="Ceiling height in meters")
    
    # Accessibility
    accessibility_level: AccessibilityLevel = Field(default=AccessibilityLevel.NONE, description="Accessibility compliance")
    
    # Connections
    connected_rooms: List[str] = Field(description="Connected room IDs")
    
    # Requirements
    emergency_egress: bool = Field(default=False, description="Emergency egress corridor")
    fire_rated: bool = Field(default=False, description="Fire-rated corridor")
    
    # Validation
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Corridor validation results")


class StairType(str, Enum):
    """Types of stairs."""
    STRAIGHT = "straight"
    L_SHAPED = "l_shaped"
    U_SHAPED = "u_shaped"
    SPIRAL = "spiral"
    WINDER = "winder"


class Stair(ArtifactSchema):
    """Stair definition with geometry and code compliance."""
    
    stair_id: str = Field(description="Unique stair identifier")
    stair_type: StairType = Field(description="Type of stair")
    name: str = Field(description="Stair name")
    
    # Geometry
    polygon: GeometryPolygon = Field(description="Stair footprint polygon")
    floor_level_start: int = Field(description="Starting floor level")
    floor_level_end: int = Field(description="Ending floor level")
    
    # Dimensions
    width: float = Field(ge=0.9, le=2.0, description="Stair width in meters")
    rise: float = Field(ge=0.15, le=0.2, description="Individual riser height in meters")
    run: float = Field(ge=0.25, le=0.35, description="Individual tread depth in meters")
    headroom: float = Field(ge=2.0, le=3.0, description="Headroom clearance in meters")
    
    # Code compliance
    code_compliant: bool = Field(default=True, description="Code compliance status")
    handrail_required: bool = Field(default=True, description="Handrail requirement")
    guard_required: bool = Field(default=True, description="Guard requirement")
    
    # Accessibility
    accessibility_level: AccessibilityLevel = Field(default=AccessibilityLevel.NONE, description="Accessibility compliance")
    
    # Connections
    connected_floors: List[int] = Field(description="Connected floor levels")
    
    # Validation
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Stair validation results")
    
    @field_validator('floor_level_end')
    @classmethod
    def validate_floor_levels(cls, v: int, info) -> int:
        """Validate that end level is different from start level."""
        if 'floor_level_start' in info.data:
            start_level = info.data['floor_level_start']
            if v == start_level:
                raise ValueError("Stair end level must be different from start level")
        return v


class Floor(ArtifactSchema):
    """Floor level definition containing rooms, corridors, and stairs."""
    
    floor_id: str = Field(description="Unique floor identifier")
    floor_number: int = Field(description="Floor number (0=ground, 1=first floor, etc.)")
    floor_name: str = Field(description="Floor name")
    
    # Floor properties
    floor_to_floor_height: float = Field(default=3.0, ge=2.5, le=4.5, description="Floor-to-floor height in meters")
    floor_area: float = Field(ge=0, description="Total floor area in square meters")
    
    # Spaces
    rooms: List[Room] = Field(description="Rooms on this floor")
    corridors: List[Corridor] = Field(description="Corridors on this floor")
    stairs: List[Stair] = Field(description="Stairs on this floor")
    
    # Circulation analysis
    circulation_area: float = Field(ge=0, description="Total circulation area in square meters")
    circulation_ratio: float = Field(ge=0, le=1, description="Circulation area ratio")
    
    # Accessibility
    accessible_route: bool = Field(default=False, description="Accessible route available")
    
    # Validation
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Floor validation results")
    
    @field_validator('circulation_ratio')
    @classmethod
    def validate_circulation_ratio(cls, v: float) -> float:
        """Validate reasonable circulation ratio."""
        if v > 0.3:  # More than 30% circulation is excessive
            raise ValueError("Circulation ratio too high")
        return v


class AdjacencyMatrix(ArtifactSchema):
    """Room adjacency matrix for spatial relationships."""
    
    adjacency_data: Dict[Tuple[str, str], float] = Field(description="Adjacency weights between room pairs")
    
    def get_adjacency_score(self, room1_id: str, room2_id: str) -> float:
        """Get adjacency score between two rooms."""
        key1 = (room1_id, room2_id)
        key2 = (room2_id, room1_id)
        
        if key1 in self.adjacency_data:
            return self.adjacency_data[key1]
        elif key2 in self.adjacency_data:
            return self.adjacency_data[key2]
        else:
            return 0.0  # No adjacency relationship


class PlanSolution(ArtifactSchema):
    """Complete floor plan solution with all spaces and relationships."""
    
    project_id: UUID = Field(description="Project identifier")
    
    # Floor organization
    floors: List[Floor] = Field(description="All floor levels")
    total_floor_area: float = Field(ge=0, description="Total building floor area in square meters")
    total_room_count: int = Field(ge=0, description="Total number of rooms")
    
    # Spatial relationships
    adjacency_matrix: AdjacencyMatrix = Field(description="Room adjacency relationships")
    
    # Performance metrics
    space_efficiency: float = Field(ge=0, le=1, description="Space utilization efficiency")
    circulation_efficiency: float = Field(ge=0, le=1, description="Circulation efficiency")
    daylight_penetration: float = Field(ge=0, le=1, description="Natural daylight penetration ratio")
    
    # Compliance
    code_compliant: bool = Field(default=True, description="Overall code compliance")
    accessibility_compliant: bool = Field(default=False, description="Accessibility compliance")
    
    # Design quality metrics
    privacy_score: float = Field(ge=0, le=1, description="Privacy quality score")
    flow_score: float = Field(ge=0, le=1, description="Spatial flow quality score")
    flexibility_score: float = Field(ge=0, le=1, description="Space flexibility score")
    
    # Validation
    validation_results: List[ValidationResult] = Field(default_factory=list, description="Plan validation results")
    
    # Metadata
    generation_algorithm: str = Field(description="Algorithm used for plan generation")
    optimization_objective: str = Field(description="Primary optimization objective")
    processing_time: float = Field(ge=0, description="Processing time in seconds")
    
    @field_validator('floors')
    @classmethod
    def validate_floor_numbers(cls, v: List[Floor]) -> List[Floor]:
        """Validate unique floor numbers."""
        floor_numbers = [floor.floor_number for floor in v]
        if len(floor_numbers) != len(set(floor_numbers)):
            raise ValueError("Floor numbers must be unique")
        return v
    
    def get_room_by_id(self, room_id: str) -> Optional[Room]:
        """Get room by ID across all floors."""
        for floor in self.floors:
            for room in floor.rooms:
                if room.room_id == room_id:
                    return room
        return None
    
    def get_adjacent_rooms(self, room_id: str) -> List[Room]:
        """Get rooms adjacent to the specified room."""
        adjacent_rooms = []
        for floor in self.floors:
            for room in floor.rooms:
                if self.adjacency_matrix.get_adjacency_score(room_id, room.room_id) > 0:
                    adjacent_rooms.append(room)
        return adjacent_rooms
