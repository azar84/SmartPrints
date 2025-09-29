"""
Data models for A1 - Zoning Agent.

Defines request/response models and internal data structures
for the zoning analysis agent.
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from ...shared.logging import LoggerMixin
from schemas.site import SiteConstraints, ZoningClassification


class ZoningRequest(BaseModel):
    """Request model for zoning analysis."""
    
    project_id: UUID = Field(description="Project identifier")
    address: str = Field(description="Site address")
    municipality: str = Field(description="Municipality/jurisdiction")
    
    # Input documents
    survey_pdf_url: Optional[str] = Field(default=None, description="URL to survey PDF")
    zoning_pdf_url: Optional[str] = Field(default=None, description="URL to zoning document PDF")
    topo_dwg_url: Optional[str] = Field(default=None, description="URL to topographic DWG file")
    
    # Lot information (if not in survey)
    lot_area: Optional[float] = Field(default=None, ge=0, description="Lot area in square meters")
    lot_frontage: Optional[float] = Field(default=None, ge=0, description="Lot frontage in meters")
    lot_depth: Optional[float] = Field(default=None, ge=0, description="Lot depth in meters")
    
    # Additional context
    building_type_preference: Optional[str] = Field(default=None, description="Preferred building type")
    max_budget: Optional[float] = Field(default=None, ge=0, description="Maximum project budget")
    timeline: Optional[str] = Field(default=None, description="Project timeline")
    
    # Processing options
    enable_variance_analysis: bool = Field(default=True, description="Analyze variance possibilities")
    include_environmental_constraints: bool = Field(default=True, description="Include environmental constraints")
    detailed_analysis: bool = Field(default=False, description="Perform detailed analysis")
    
    @field_validator('address')
    @classmethod
    def validate_address(cls, v: str) -> str:
        """Validate address format."""
        if not v or len(v.strip()) < 5:
            raise ValueError("Address must be at least 5 characters")
        return v.strip()


class ZoningResponse(BaseModel):
    """Response model for zoning analysis."""
    
    project_id: UUID = Field(description="Project identifier")
    request_id: str = Field(description="Request identifier")
    
    # Results
    site_constraints: SiteConstraints = Field(description="Computed site constraints")
    
    # Processing metadata
    processing_time: float = Field(ge=0, description="Processing time in seconds")
    confidence_score: float = Field(ge=0, le=1, description="Analysis confidence score")
    data_sources: List[str] = Field(description="Data sources used")
    
    # Warnings and issues
    warnings: List[str] = Field(default_factory=list, description="Analysis warnings")
    errors: List[str] = Field(default_factory=list, description="Processing errors")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    
    # Validation
    is_valid: bool = Field(description="Whether analysis is valid")
    validation_errors: List[str] = Field(default_factory=list, description="Validation errors")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = Field(default=None, description="Result expiration")


class ZoningAnalysisStep(BaseModel):
    """Individual step in zoning analysis process."""
    
    step_name: str = Field(description="Name of the analysis step")
    step_type: str = Field(description="Type of step (parse, calculate, validate)")
    status: str = Field(description="Step status (pending, running, completed, failed)")
    
    # Input/Output
    input_data: Dict[str, Any] = Field(default_factory=dict, description="Input data for step")
    output_data: Dict[str, Any] = Field(default_factory=dict, description="Output data from step")
    
    # Metrics
    duration: Optional[float] = Field(default=None, ge=0, description="Step duration in seconds")
    confidence: Optional[float] = Field(default=None, ge=0, le=1, description="Step confidence score")
    
    # Error handling
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    retry_count: int = Field(default=0, ge=0, description="Number of retries")
    
    # Timestamps
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)


class ZoningWorkflowState(BaseModel):
    """State tracking for zoning analysis workflow."""
    
    request_id: str = Field(description="Request identifier")
    project_id: UUID = Field(description="Project identifier")
    
    # Workflow state
    current_step: Optional[str] = Field(default=None, description="Current step name")
    completed_steps: List[str] = Field(default_factory=list, description="Completed step names")
    failed_steps: List[str] = Field(default_factory=list, description="Failed step names")
    
    # Progress tracking
    total_steps: int = Field(ge=1, description="Total number of steps")
    progress_percentage: float = Field(ge=0, le=100, description="Progress percentage")
    
    # Error handling
    max_retries: int = Field(default=3, ge=0, description="Maximum retry attempts")
    current_retry: int = Field(default=0, ge=0, description="Current retry count")
    
    # Results
    intermediate_results: Dict[str, Any] = Field(default_factory=dict, description="Intermediate results")
    final_result: Optional[ZoningResponse] = Field(default=None, description="Final analysis result")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    estimated_completion: Optional[datetime] = Field(default=None, description="Estimated completion time")


class ZoningCache(BaseModel):
    """Cache entry for zoning analysis results."""
    
    cache_key: str = Field(description="Cache key")
    address: str = Field(description="Address used for caching")
    municipality: str = Field(description="Municipality used for caching")
    
    # Cached data
    site_constraints: SiteConstraints = Field(description="Cached site constraints")
    
    # Cache metadata
    hit_count: int = Field(default=0, ge=0, description="Number of cache hits")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_accessed: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime = Field(description="Cache expiration time")
    
    # Data freshness
    data_source_version: str = Field(description="Version of data sources")
    analysis_version: str = Field(description="Version of analysis algorithm")


class ZoningMetrics(BaseModel):
    """Metrics for zoning agent performance monitoring."""
    
    # Request metrics
    total_requests: int = Field(default=0, ge=0, description="Total requests processed")
    successful_requests: int = Field(default=0, ge=0, description="Successful requests")
    failed_requests: int = Field(default=0, ge=0, description="Failed requests")
    
    # Performance metrics
    average_processing_time: float = Field(default=0, ge=0, description="Average processing time")
    median_processing_time: float = Field(default=0, ge=0, description="Median processing time")
    p95_processing_time: float = Field(default=0, ge=0, description="95th percentile processing time")
    
    # Quality metrics
    average_confidence_score: float = Field(default=0, ge=0, le=1, description="Average confidence score")
    validation_success_rate: float = Field(default=0, ge=0, le=1, description="Validation success rate")
    
    # Cache metrics
    cache_hit_rate: float = Field(default=0, ge=0, le=1, description="Cache hit rate")
    cache_size: int = Field(default=0, ge=0, description="Number of cached entries")
    
    # Error metrics
    error_types: Dict[str, int] = Field(default_factory=dict, description="Error type counts")
    retry_rate: float = Field(default=0, ge=0, le=1, description="Request retry rate")
    
    # Timestamps
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    reporting_period: str = Field(description="Metrics reporting period")


class ZoningConfiguration(BaseModel):
    """Configuration for zoning agent."""
    
    # Processing settings
    max_processing_time: int = Field(default=300, ge=30, le=1800, description="Max processing time in seconds")
    enable_parallel_processing: bool = Field(default=True, description="Enable parallel processing")
    max_concurrent_requests: int = Field(default=10, ge=1, le=50, description="Max concurrent requests")
    
    # Quality settings
    min_confidence_threshold: float = Field(default=0.7, ge=0, le=1, description="Minimum confidence threshold")
    require_manual_review: bool = Field(default=True, description="Require manual review for low confidence")
    
    # Cache settings
    cache_ttl_hours: int = Field(default=24, ge=1, le=168, description="Cache TTL in hours")
    max_cache_size: int = Field(default=1000, ge=10, le=10000, description="Maximum cache size")
    
    # Retry settings
    max_retries: int = Field(default=3, ge=0, le=10, description="Maximum retry attempts")
    retry_delay_seconds: int = Field(default=5, ge=1, le=60, description="Retry delay in seconds")
    
    # Feature flags
    enable_ai_analysis: bool = Field(default=True, description="Enable AI-powered analysis")
    enable_manual_override: bool = Field(default=True, description="Enable manual override")
    enable_detailed_logging: bool = Field(default=False, description="Enable detailed logging")
