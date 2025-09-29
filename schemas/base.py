"""
Base schemas for SmartPrints data contracts.

Provides foundational schema classes with versioning, validation,
and common patterns used across all agent communication.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict, field_validator


class Severity(str, Enum):
    """Severity levels for violations and issues."""
    BLOCKER = "blocker"
    WARNING = "warning"
    INFO = "info"


class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    
    model_config = ConfigDict(
        use_enum_values=True,
        validate_assignment=True,
        arbitrary_types_allowed=True,
        json_encoders={
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }
    )


class VersionedSchema(BaseSchema):
    """Schema with versioning support."""
    
    version: str = Field(default="1.0.0", description="Schema version")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    @field_validator('version')
    @classmethod
    def validate_version(cls, v: str) -> str:
        """Validate semantic versioning format."""
        parts = v.split('.')
        if len(parts) != 3:
            raise ValueError("Version must be in format 'major.minor.patch'")
        try:
            [int(part) for part in parts]
        except ValueError:
            raise ValueError("Version parts must be integers")
        return v


class ArtifactSchema(VersionedSchema):
    """Base schema for agent artifacts with lineage tracking."""
    
    id: UUID = Field(default_factory=uuid4, description="Unique artifact ID")
    agent_id: str = Field(description="ID of the agent that created this artifact")
    project_id: UUID = Field(description="Project this artifact belongs to")
    parent_artifacts: List[UUID] = Field(default_factory=list, description="Parent artifact IDs")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    status: str = Field(default="pending", description="Processing status")
    
    def add_parent(self, parent_id: UUID) -> None:
        """Add a parent artifact ID."""
        if parent_id not in self.parent_artifacts:
            self.parent_artifacts.append(parent_id)
    
    def get_lineage(self) -> List[UUID]:
        """Get the lineage chain of this artifact."""
        return self.parent_artifacts.copy()


class GeometryPoint(BaseSchema):
    """2D point with optional Z coordinate."""
    
    x: float = Field(description="X coordinate")
    y: float = Field(description="Y coordinate")
    z: Optional[float] = Field(default=None, description="Z coordinate (elevation)")


class GeometryPolygon(BaseSchema):
    """Polygon geometry with validation."""
    
    points: List[GeometryPoint] = Field(min_length=3, description="Polygon vertices")
    holes: Optional[List[List[GeometryPoint]]] = Field(default=None, description="Interior holes")
    
    @field_validator('points')
    @classmethod
    def validate_closed_polygon(cls, v: List[GeometryPoint]) -> List[GeometryPoint]:
        """Ensure polygon is closed (first and last points are the same)."""
        if len(v) < 3:
            raise ValueError("Polygon must have at least 3 points")
        
        # Check if polygon is closed
        first_point = v[0]
        last_point = v[-1]
        
        if (first_point.x != last_point.x or 
            first_point.y != last_point.y or
            (first_point.z is not None and first_point.z != last_point.z)):
            # Auto-close the polygon
            v.append(GeometryPoint(x=first_point.x, y=first_point.y, z=first_point.z))
        
        return v
    
    @property
    def area(self) -> float:
        """Calculate polygon area using the shoelace formula."""
        if len(self.points) < 3:
            return 0.0
        
        # Use shoelace formula for polygon area
        n = len(self.points)
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += self.points[i].x * self.points[j].y
            area -= self.points[j].x * self.points[i].y
        return abs(area) / 2.0


class GeometryLine(BaseSchema):
    """Line geometry."""
    
    start: GeometryPoint = Field(description="Start point")
    end: GeometryPoint = Field(description="End point")


class Dimensions(BaseSchema):
    """Standard dimensions with units."""
    
    width: float = Field(ge=0, description="Width in meters")
    length: float = Field(ge=0, description="Length in meters")
    height: Optional[float] = Field(default=None, ge=0, description="Height in meters")
    
    @property
    def area(self) -> float:
        """Calculate area."""
        return self.width * self.length
    
    @property
    def volume(self) -> Optional[float]:
        """Calculate volume if height is available."""
        return self.area * self.height if self.height is not None else None


class CodeReference(BaseSchema):
    """Reference to building code or regulation."""
    
    jurisdiction: str = Field(description="Jurisdiction (e.g., 'IBC 2021', 'IRC 2021')")
    section: str = Field(description="Code section number")
    subsection: Optional[str] = Field(default=None, description="Subsection if applicable")
    description: str = Field(description="Human-readable description of the requirement")
    url: Optional[str] = Field(default=None, description="Link to code document")


class ValidationResult(BaseSchema):
    """Result of validation check."""
    
    is_valid: bool = Field(description="Whether validation passed")
    message: str = Field(description="Validation message")
    severity: Severity = Field(description="Severity level")
    code_reference: Optional[CodeReference] = Field(default=None, description="Relevant code section")
    suggestions: List[str] = Field(default_factory=list, description="Suggested fixes")


class AgentCapabilities(BaseSchema):
    """Capabilities and constraints of an agent."""
    
    agent_id: str = Field(description="Agent identifier")
    version: str = Field(description="Agent version")
    capabilities: List[str] = Field(description="List of capabilities")
    max_input_size: Optional[int] = Field(default=None, description="Maximum input size in bytes")
    processing_time_limit: Optional[int] = Field(default=None, description="Time limit in seconds")
    dependencies: List[str] = Field(default_factory=list, description="Required agent dependencies")
