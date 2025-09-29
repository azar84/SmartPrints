"""
Projects router for SmartPrints API Gateway.

Handles project management endpoints including creation, status tracking,
and workflow management.
"""

from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime
import json
import re
import base64
import unicodedata
from enum import Enum

from fastapi import APIRouter, HTTPException, Depends, Query, status, UploadFile, File, Form
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import get_logger, log_agent_activity
from services.shared.database import DatabaseManager
from services.shared.auth import AuthManager
from services.shared.storage import StorageManager
from services.shared.monitoring import MetricsCollector
from services.shared.websocket_manager import websocket_manager
from schemas.site import SiteConstraints
from schemas.planning import PlanSolution

# Import dependency functions from dependencies module
from dependencies import get_db_manager, get_auth_manager

logger = get_logger(__name__)
router = APIRouter()


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for HTTP headers by converting Unicode characters to ASCII.
    
    This prevents encoding errors in Content-Disposition headers while maintaining
    file readability. Unicode characters are converted to their closest ASCII
    equivalents or removed if no equivalent exists.
    
    Args:
        filename: Original filename (may contain Unicode characters)
        
    Returns:
        Sanitized filename safe for HTTP headers
        
    Example:
        "résumé.pdf" -> "resume.pdf"
        "测试文档.pdf" -> ".pdf" (Unicode removed)
        "file with spaces.pdf" -> "file_with_spaces.pdf"
    """
    if not filename:
        return "download"
    
    try:
        # Normalize Unicode characters (NFD decomposition)
        normalized = unicodedata.normalize('NFD', filename)
        
        # Convert to ASCII, ignoring characters that can't be converted
        ascii_filename = normalized.encode('ascii', 'ignore').decode('ascii')
        
        # Clean up the filename
        # Remove any remaining problematic characters
        ascii_filename = re.sub(r'[<>:"/\\|?*]', '_', ascii_filename)
        
        # Replace multiple spaces with single underscore
        ascii_filename = re.sub(r'\s+', '_', ascii_filename)
        
        # Remove leading/trailing dots and underscores
        ascii_filename = ascii_filename.strip('._')
        
        # Ensure we have a filename
        if not ascii_filename:
            ascii_filename = "download"
        
        # Add file extension if it was lost
        if '.' not in ascii_filename and '.' in filename:
            original_ext = filename.split('.')[-1]
            # Only add extension if it's safe
            if re.match(r'^[a-zA-Z0-9]+$', original_ext):
                ascii_filename += f".{original_ext}"
        
        return ascii_filename
        
    except Exception as e:
        logger.warning(f"Failed to sanitize filename '{filename}': {e}")
        # Fallback: return a safe default filename
        return "download"


# Common zoning classifications (for frontend suggestions)
COMMON_ZONING_TYPES = [
    {"value": "A1", "label": "A1 - Low Density Residential"},
    {"value": "A2", "label": "A2 - Medium Density Residential"},
    {"value": "R1", "label": "R1 - Single Family Residential"},
    {"value": "R2", "label": "R2 - Two Family Residential"},
    {"value": "R3", "label": "R3 - Multi Family Residential"},
    {"value": "R4", "label": "R4 - High Density Residential"},
    {"value": "C1", "label": "C1 - Local Commercial"},
    {"value": "C2", "label": "C2 - General Commercial"},
    {"value": "C3", "label": "C3 - Heavy Commercial"},
    {"value": "M1", "label": "M1 - Light Industrial"},
    {"value": "M2", "label": "M2 - Heavy Industrial"},
    {"value": "PUD", "label": "PUD - Planned Unit Development"},
    {"value": "MXD", "label": "MXD - Mixed Use Development"},
    {"value": "CBD", "label": "CBD - Central Business District"},
    {"value": "OS", "label": "OS - Open Space"},
    {"value": "AG", "label": "AG - Agricultural"}
]


class ZoningType(str, Enum):
    """Valid zoning classifications."""
    A1 = "A1"  # Low Density Residential
    A2 = "A2"  # Medium Density Residential  
    R1 = "R1"  # Single Family Residential
    R2 = "R2"  # Two Family Residential
    R3 = "R3"  # Multi Family Residential
    C1 = "C1"  # Local Commercial
    C2 = "C2"  # General Commercial
    M1 = "M1"  # Light Industrial
    M2 = "M2"  # Heavy Industrial


class DocumentType(str, Enum):
    """Valid document types for project documents."""
    SURVEY_PDF = "survey_pdf"
    ZONING_DOCUMENT = "zoning_document" 
    SITE_PLAN = "site_plan"
    ELEVATION = "elevation"
    OTHER = "other"


class ProjectCreateRequest(BaseModel):
    """Request model for creating a new project."""
    
    name: str = Field(description="Project name")
    address: str = Field(description="Site address")
    municipality: str = Field(description="Municipality/jurisdiction")
    zoning: str = Field(description="Zoning classification (A1, A2, R1, C1, PUD, MXD, etc.)", max_length=20)
    
    @field_validator('zoning')
    @classmethod
    def validate_zoning(cls, v: str) -> str:
        """Validate zoning format and ensure it's not empty or invalid."""
        # Check for empty or whitespace-only input
        if not v or not v.strip():
            raise ValueError("Zoning classification cannot be empty")
        
        # Convert to uppercase and trim whitespace
        zoning_clean = v.strip().upper()
        
        # Check for invalid characters (only allow alphanumeric, hyphens, periods, slashes)
        if not re.match(r'^[A-Z0-9\-\./]+$', zoning_clean):
            raise ValueError("Zoning must contain only letters, numbers, hyphens, periods, and slashes")
        
        # Check length
        if len(zoning_clean) > 20:
            raise ValueError("Zoning classification must be 20 characters or less")
        
        # Check against valid zoning types (case-insensitive)
        valid_zoning_values = [z["value"] for z in COMMON_ZONING_TYPES]
        if zoning_clean not in valid_zoning_values:
            # Allow custom zoning codes that follow the pattern but warn
            logger.warning(f"Custom zoning code used: {zoning_clean}")
        
        return zoning_clean


class ProjectUpdateRequest(BaseModel):
    """Request model for updating an existing project."""
    
    name: Optional[str] = Field(default=None, description="Project name")
    address: Optional[str] = Field(default=None, description="Site address")
    municipality: Optional[str] = Field(default=None, description="Municipality/jurisdiction")
    zoning: Optional[str] = Field(default=None, description="Zoning classification (A1, A2, R1, C1, PUD, MXD, etc.)", max_length=20)
    
    @field_validator('zoning')
    @classmethod
    def validate_zoning(cls, v: Optional[str]) -> Optional[str]:
        """Validate zoning format and length for updates (optional field)."""
        # For updates, None is allowed (means no change)
        if v is None:
            return None
        
        # Empty string is not allowed - must be None for no change
        if not v.strip():
            raise ValueError("Zoning classification cannot be empty. Use null to keep existing value.")
        
        # Convert to uppercase and trim whitespace
        zoning_clean = v.strip().upper()
        
        # Check for invalid characters (only allow alphanumeric, hyphens, periods, slashes)
        if not re.match(r'^[A-Z0-9\-\./]+$', zoning_clean):
            raise ValueError("Zoning must contain only letters, numbers, hyphens, periods, and slashes")
        
        # Check length
        if len(zoning_clean) > 20:
            raise ValueError("Zoning classification must be 20 characters or less")
        
        # Check against valid zoning types (case-insensitive)
        valid_zoning_values = [z["value"] for z in COMMON_ZONING_TYPES]
        if zoning_clean not in valid_zoning_values:
            # Allow custom zoning codes that follow the pattern but warn
            logger.warning(f"Custom zoning code used in update: {zoning_clean}")
        
        return zoning_clean


class ProjectResponse(BaseModel):
    """Response model for project information."""
    
    id: UUID = Field(description="Project ID")
    name: str = Field(description="Project name")
    address: str = Field(description="Site address")
    municipality: str = Field(description="Municipality")
    zoning: Optional[str] = Field(default=None, description="Zoning classification")
    status: str = Field(description="Project status")
    progress: int = Field(description="Progress percentage")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    workflow_id: Optional[str] = Field(default=None, description="Workflow ID")
    agents_completed: int = Field(default=0, description="Number of completed agents")
    total_agents: int = Field(default=12, description="Total number of agents")


class ProjectDetailResponse(ProjectResponse):
    """Detailed project response with workflow state and artifacts."""
    
    workflow_state: Optional[Dict[str, Any]] = Field(default=None, description="Workflow state")
    artifacts: Dict[str, str] = Field(default_factory=dict, description="Generated artifacts")
    hitl_checkpoints: List[Dict[str, Any]] = Field(default_factory=list, description="HITL checkpoints")


class WorkflowStartRequest(BaseModel):
    """Request model for starting a workflow."""
    
    input_documents: Dict[str, str] = Field(description="Input document URLs")
    program_requirements: Dict[str, Any] = Field(description="Program requirements")
    preferences: Dict[str, Any] = Field(description="Design preferences")


class WorkflowStatusResponse(BaseModel):
    """Response model for workflow status."""
    
    workflow_id: str = Field(description="Workflow ID")
    status: str = Field(description="Workflow status")
    current_agent: Optional[str] = Field(default=None, description="Current agent")
    progress: int = Field(description="Progress percentage")
    estimated_completion: Optional[datetime] = Field(default=None, description="Estimated completion")
    steps: List[Dict[str, Any]] = Field(description="Workflow steps")


class HITLApprovalRequest(BaseModel):
    """Request model for HITL approval."""
    
    checkpoint: str = Field(description="Checkpoint name")
    action: str = Field(description="Action (approve/reject)")
    feedback: Optional[str] = Field(default=None, description="User feedback")
    changes_requested: Optional[Dict[str, Any]] = Field(default=None, description="Requested changes")


class DocumentUploadRequest(BaseModel):
    """Request model for document upload (form data)."""
    
    document_type: DocumentType = Field(description="Type of document being uploaded")


class DocumentResponse(BaseModel):
    """Response model for document information."""
    
    document_id: str = Field(description="Document ID")
    filename: str = Field(description="Original filename")
    document_type: str = Field(description="Document type")
    file_type: str = Field(description="MIME type")
    file_size: int = Field(description="File size in bytes")
    uploaded_at: datetime = Field(description="Upload timestamp")


class DocumentListResponse(BaseModel):
    """Response model for document list."""
    
    project_id: str = Field(description="Project ID")
    project_name: str = Field(description="Project name")
    documents: List[DocumentResponse] = Field(description="List of documents")
    total_documents: int = Field(description="Total number of documents")


@router.get("/zoning-types", tags=["Reference Data"])
async def get_zoning_types() -> Dict[str, Any]:
    """Get list of common zoning classifications for frontend dropdown."""
    return {
        "zoning_types": COMMON_ZONING_TYPES,
        "supports_custom": True,
        "custom_validation": {
            "max_length": 20,
            "format": "Letters, numbers, hyphens, and periods only"
        }
    }


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, description="Search in names and addresses"),
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> List[ProjectResponse]:
    """List all projects for the authenticated user."""
    try:
        # Build query
        query = "SELECT id, name, address, municipality, zoning, status, workflow_id, created_at, updated_at FROM projects WHERE 1=1"
        params = {}
        
        if status:
            query += " AND status = :status"
            params["status"] = status
        
        if search:
            query += " AND (name ILIKE :search OR address ILIKE :search)"
            params["search"] = f"%{search}%"
        
        # Add pagination
        offset = (page - 1) * limit
        query += " ORDER BY created_at DESC LIMIT :limit OFFSET :offset"
        params.update({"limit": limit, "offset": offset})
        
        # Execute query
        projects = await db.fetch_all(query, params)
        
        # Convert to response models
        project_responses = []
        for project in projects:
            # Get workflow state for progress calculation
            workflow_query = "SELECT * FROM workflow_states WHERE project_id = :project_id"
            workflow_state = await db.fetch_one(workflow_query, {"project_id": project["id"]})
            
            progress = 0
            agents_completed = 0
            if workflow_state:
                progress = workflow_state.get("progress", 0)
                # Parse metadata JSON
                metadata_str = workflow_state.get("metadata", "{}")
                metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str
                agents_completed = len(metadata.get("completed_agents", []))
            
            project_responses.append(ProjectResponse(
                id=project["id"],
                name=project["name"],
                address=project["address"],
                municipality=project["municipality"],
                zoning=project.get("zoning"),
                status=project["status"],
                progress=progress,
                created_at=project["created_at"],
                updated_at=project["updated_at"],
                workflow_id=project.get("workflow_id"),
                agents_completed=agents_completed,
                total_agents=12
            ))
        
        return project_responses
        
    except Exception as e:
        logger.error(f"Failed to list projects: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list projects: {str(e)}"
        )


@router.post("/", response_model=ProjectResponse)
async def create_project(
    request: ProjectCreateRequest,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> ProjectResponse:
    """Create a new project."""
    try:
        project_id = uuid4()
        workflow_id = f"wf_{project_id}"
        
        # Insert project
        insert_query = """
        INSERT INTO projects (id, name, address, municipality, zoning, status, workflow_id, created_at, updated_at)
        VALUES (:id, :name, :address, :municipality, :zoning, :status, :workflow_id, :created_at, :updated_at)
        RETURNING *
        """
        
        now = datetime.utcnow()
        
        # Debug logging
        logger.info(f"Creating project with zoning: '{request.zoning}' (type: {type(request.zoning)})")
        print(f"[DEBUG] Database insert - zoning value: '{request.zoning}'")
        
        db_params = {
            "id": project_id,
            "name": request.name,
            "address": request.address,
            "municipality": request.municipality,
            "zoning": request.zoning,  # Now a string, not enum.value
            "status": "draft",
            "workflow_id": workflow_id,
            "created_at": now,
            "updated_at": now
        }
        
        print(f"[DEBUG] Database parameters: {db_params}")
        
        project = await db.fetch_one(insert_query, db_params)
        
        # Debug logging
        logger.info(f"Created project result: {project}")
        print(f"[DEBUG] Database returned project: {project}")
        
        # Create initial workflow state
        workflow_query = """
        INSERT INTO workflow_states (workflow_id, project_id, status, progress, metadata, created_at, updated_at)
        VALUES (:workflow_id, :project_id, :status, :progress, :metadata, :created_at, :updated_at)
        """
        
        await db.execute(workflow_query, {
            "workflow_id": workflow_id,
            "project_id": project_id,
            "status": "pending",
            "progress": 0,
            "metadata": json.dumps({"completed_agents": [], "current_step": None}),
            "created_at": now,
            "updated_at": now
        })
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="project_created",
            project_id=str(project_id),
            details={"name": request.name, "address": request.address}
        )
        
        return ProjectResponse(
            id=project["id"],
            name=project["name"],
            address=project["address"],
            municipality=project["municipality"],
            zoning=project.get("zoning"),
            status=project["status"],
            progress=0,
            created_at=project["created_at"],
            updated_at=project["updated_at"],
            workflow_id=workflow_id,
            agents_completed=0,
            total_agents=12
        )
        
    except Exception as e:
        logger.error(f"Failed to create project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create project: {str(e)}"
        )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    request: ProjectUpdateRequest,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> ProjectResponse:
    """Update an existing project."""
    try:
        # Verify project exists
        project_query = "SELECT * FROM projects WHERE id = :project_id"
        existing_project = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not existing_project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {project_id} not found"
            )
        
        # Build update fields - only include non-None values
        update_fields = []
        update_params = {"project_id": project_id, "updated_at": datetime.utcnow()}
        
        if request.name is not None:
            update_fields.append("name = :name")
            update_params["name"] = request.name
            
        if request.address is not None:
            update_fields.append("address = :address")
            update_params["address"] = request.address
            
        if request.municipality is not None:
            update_fields.append("municipality = :municipality")
            update_params["municipality"] = request.municipality
            
        if request.zoning is not None:
            update_fields.append("zoning = :zoning")
            update_params["zoning"] = request.zoning
            print(f"[DEBUG] Updating project {project_id} with zoning: '{request.zoning}'")
        
        # Always update the updated_at timestamp
        update_fields.append("updated_at = :updated_at")
        
        if len(update_fields) == 1:  # Only updated_at field
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update"
            )
        
        # Build and execute update query
        update_query = f"""
        UPDATE projects 
        SET {', '.join(update_fields)}
        WHERE id = :project_id
        RETURNING *
        """
        
        print(f"[DEBUG] Update query: {update_query}")
        print(f"[DEBUG] Update params: {update_params}")
        
        updated_project = await db.fetch_one(update_query, update_params)
        
        if not updated_project:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update project"
            )
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="project_updated",
            project_id=str(project_id),
            details={"updated_fields": list(update_params.keys())}
        )
        
        print(f"[DEBUG] Updated project result: {updated_project}")
        
        return ProjectResponse(
            id=updated_project["id"],
            name=updated_project["name"],
            address=updated_project["address"],
            municipality=updated_project["municipality"],
            zoning=updated_project.get("zoning"),
            status=updated_project["status"],
            progress=0,  # TODO: Calculate actual progress
            created_at=updated_project["created_at"],
            updated_at=updated_project["updated_at"],
            workflow_id=updated_project.get("workflow_id"),
            agents_completed=0,  # TODO: Calculate from workflow state
            total_agents=12
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update project: {str(e)}"
        )


@router.get("/{project_id}", response_model=ProjectDetailResponse)
async def get_project(
    project_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> ProjectDetailResponse:
    """Get detailed information about a specific project."""
    try:
        # Get project
        project_query = "SELECT id, name, address, municipality, zoning, status, workflow_id, created_at, updated_at FROM projects WHERE id = :project_id"
        project = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {project_id} not found"
            )
        
        # Get workflow state
        workflow_query = "SELECT * FROM workflow_states WHERE project_id = :project_id"
        workflow_state = await db.fetch_one(workflow_query, {"project_id": project_id})
        
        # Get artifacts
        artifacts_query = """
        SELECT artifact_type, id FROM artifacts 
        WHERE project_id = :project_id AND status = 'completed'
        ORDER BY created_at
        """
        artifacts_rows = await db.fetch_all(artifacts_query, {"project_id": project_id})
        artifacts = {row["artifact_type"]: str(row["id"]) for row in artifacts_rows}
        
        # Calculate progress and workflow state
        progress = 0
        agents_completed = 0
        workflow_state_data = None
        hitl_checkpoints = []
        
        if workflow_state:
            progress = workflow_state.get("progress", 0)
            # Parse metadata JSON
            metadata_str = workflow_state.get("metadata", "{}")
            metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str
            agents_completed = len(metadata.get("completed_agents", []))
            
            workflow_state_data = {
                "current_step": workflow_state.get("current_step"),
                "status": workflow_state.get("status"),
                "progress": progress,
                "completed_agents": metadata.get("completed_agents", []),
                "failed_agents": metadata.get("failed_agents", []),
                "hitl_checkpoints": metadata.get("hitl_checkpoints", [])
            }
            
            hitl_checkpoints = metadata.get("hitl_checkpoints", [])
        
        return ProjectDetailResponse(
            id=project["id"],
            name=project["name"],
            address=project["address"],
            municipality=project["municipality"],
            zoning=project.get("zoning"),
            status=project["status"],
            progress=progress,
            created_at=project["created_at"],
            updated_at=project["updated_at"],
            workflow_id=project.get("workflow_id"),
            agents_completed=agents_completed,
            total_agents=12,
            workflow_state=workflow_state_data,
            artifacts=artifacts,
            hitl_checkpoints=hitl_checkpoints
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get project: {str(e)}"
        )


@router.post("/{project_id}/start")
async def start_workflow(
    project_id: UUID,
    request: WorkflowStartRequest,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """Start the design workflow for a project."""
    try:
        # Verify project exists
        project_query = "SELECT * FROM projects WHERE id = :project_id"
        project = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project {project_id} not found"
            )
        
        if project["status"] != "draft":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project workflow can only be started from draft status"
            )
        
        # Update project status
        update_query = """
        UPDATE projects 
        SET status = 'processing', updated_at = :updated_at
        WHERE id = :project_id
        """
        await db.execute(update_query, {
            "project_id": project_id,
            "updated_at": datetime.utcnow()
        })
        
        # Update workflow state
        workflow_query = """
        UPDATE workflow_states 
        SET status = 'running', current_step = 'A1-Zoning', progress = 0, updated_at = :updated_at
        WHERE project_id = :project_id
        """
        await db.execute(workflow_query, {
            "project_id": project_id,
            "updated_at": datetime.utcnow()
        })
        
        # In a real implementation, this would trigger the Temporal workflow
        # For now, we'll simulate the workflow start
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="workflow_started",
            project_id=str(project_id),
            details={"input_documents": request.input_documents}
        )
        
        return {
            "workflow_id": project["workflow_id"],
            "status": "started",
            "estimated_completion": "2024-01-01T14:00:00Z",  # Mock time
            "current_step": "A1-Zoning"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start workflow: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start workflow: {str(e)}"
        )


@router.get("/{project_id}/status", response_model=WorkflowStatusResponse)
async def get_workflow_status(
    project_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> WorkflowStatusResponse:
    """Get real-time workflow status."""
    try:
        # Get workflow state
        workflow_query = "SELECT * FROM workflow_states WHERE project_id = :project_id"
        workflow_state = await db.fetch_one(workflow_query, {"project_id": project_id})
        
        if not workflow_state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow for project {project_id} not found"
            )
        
        # Build steps from metadata
        metadata_str = workflow_state.get("metadata", "{}")
        metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str
        completed_agents = metadata.get("completed_agents", [])
        failed_agents = metadata.get("failed_agents", [])
        current_step = workflow_state.get("current_step")
        
        # Define all agent steps
        all_agents = [
            "A1-Zoning", "A2-SiteLayout", "A3-FloorPlans", "A4-Openings",
            "A5-Kitchen", "A6-Baths", "A7-Stairs", "A8-MEP",
            "A9-Structure", "A10-Elevations", "A11-QA", "A12-Sheets"
        ]
        
        steps = []
        for agent in all_agents:
            if agent in completed_agents:
                steps.append({
                    "agent": agent,
                    "status": "completed",
                    "completed_at": "2024-01-01T12:00:00Z",  # Mock time
                    "duration": 45.2  # Mock duration
                })
            elif agent in failed_agents:
                steps.append({
                    "agent": agent,
                    "status": "failed",
                    "failed_at": "2024-01-01T12:00:00Z",  # Mock time
                    "error": "Processing failed"
                })
            elif agent == current_step:
                steps.append({
                    "agent": agent,
                    "status": "running",
                    "started_at": "2024-01-01T12:00:00Z",  # Mock time
                    "estimated_completion": "2024-01-01T13:00:00Z"  # Mock time
                })
            else:
                steps.append({
                    "agent": agent,
                    "status": "pending"
                })
        
        return WorkflowStatusResponse(
            workflow_id=workflow_state["workflow_id"],
            status=workflow_state["status"],
            current_agent=current_step,
            progress=workflow_state.get("progress", 0),
            estimated_completion=datetime.utcnow(),  # Mock time
            steps=steps
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get workflow status: {str(e)}"
        )


@router.post("/{project_id}/approve")
async def approve_checkpoint(
    project_id: UUID,
    request: HITLApprovalRequest,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """Approve a human-in-the-loop checkpoint."""
    try:
        # Get workflow state
        workflow_query = "SELECT * FROM workflow_states WHERE project_id = :project_id"
        workflow_state = await db.fetch_one(workflow_query, {"project_id": project_id})
        
        if not workflow_state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow for project {project_id} not found"
            )
        
        # Update workflow state with approval
        metadata_str = workflow_state.get("metadata", "{}")
        metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str
        hitl_checkpoints = metadata.get("hitl_checkpoints", [])
        
        # Add approval to checkpoints
        hitl_checkpoints.append({
            "checkpoint": request.checkpoint,
            "action": request.action,
            "feedback": request.feedback,
            "approved_at": datetime.utcnow().isoformat(),
            "user_id": "current_user"  # In real implementation, get from auth
        })
        
        metadata["hitl_checkpoints"] = hitl_checkpoints
        
        # Update workflow state
        update_query = """
        UPDATE workflow_states 
        SET metadata = :metadata, updated_at = :updated_at
        WHERE project_id = :project_id
        """
        await db.execute(update_query, {
            "project_id": project_id,
            "metadata": json.dumps(metadata),
            "updated_at": datetime.utcnow()
        })
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="hitl_approval",
            project_id=str(project_id),
            details={"checkpoint": request.checkpoint, "action": request.action}
        )
        
        return {
            "status": "approved" if request.action == "approve" else "rejected",
            "next_step": "A4-Openings" if request.checkpoint == "floor_plans" else "A12-Sheets",
            "workflow_continued": request.action == "approve"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to approve checkpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve checkpoint: {str(e)}"
        )


@router.post("/{project_id}/reject")
async def reject_checkpoint(
    project_id: UUID,
    request: HITLApprovalRequest,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """Reject a human-in-the-loop checkpoint and request changes."""
    try:
        # Similar to approve but with rejection logic
        workflow_query = "SELECT * FROM workflow_states WHERE project_id = :project_id"
        workflow_state = await db.fetch_one(workflow_query, {"project_id": project_id})
        
        if not workflow_state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workflow for project {project_id} not found"
            )
        
        # Update workflow state with rejection
        metadata_str = workflow_state.get("metadata", "{}")
        metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str
        hitl_checkpoints = metadata.get("hitl_checkpoints", [])
        
        hitl_checkpoints.append({
            "checkpoint": request.checkpoint,
            "action": "reject",
            "feedback": request.feedback,
            "changes_requested": request.changes_requested,
            "rejected_at": datetime.utcnow().isoformat(),
            "user_id": "current_user"
        })
        
        metadata["hitl_checkpoints"] = hitl_checkpoints
        
        # Determine restart point based on checkpoint
        restart_from = "A3-FloorPlans" if request.checkpoint == "floor_plans" else "A11-QA"
        
        # Update workflow state
        update_query = """
        UPDATE workflow_states 
        SET metadata = :metadata, current_step = :current_step, updated_at = :updated_at
        WHERE project_id = :project_id
        """
        await db.execute(update_query, {
            "project_id": project_id,
            "metadata": json.dumps(metadata),
            "current_step": restart_from,
            "updated_at": datetime.utcnow()
        })
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="hitl_rejection",
            project_id=str(project_id),
            details={"checkpoint": request.checkpoint, "restart_from": restart_from}
        )
        
        return {
            "status": "rejected",
            "workflow_restarted": True,
            "restart_from": restart_from,
            "estimated_completion": "2024-01-01T15:00:00Z"  # Mock time
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to reject checkpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reject checkpoint: {str(e)}"
        )


@router.post("/{project_id}/documents", tags=["Documents"], response_model=DocumentResponse)
async def upload_document(
    project_id: UUID,
    file: UploadFile = File(...),
    document_type: DocumentType = Form(..., description="Type of document being uploaded"),
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> DocumentResponse:
    """
    Upload a document (survey PDF, zoning document) to a project.
    
    This endpoint enables file uploads for A1-Zoning analysis.
    """
    try:
        # Validate project exists
        project_query = """
        SELECT id, name, status FROM projects WHERE id = :project_id
        """
        project_result = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Validate file type (only PDFs for now)
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported"
            )
        
        # Validate file size (max 10MB)
        file_content = await file.read()
        if len(file_content) > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds 10MB limit"
            )
        
        # Generate unique filename
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"{project_id}_{uuid4()}.{file_extension}"
        
        # Store file in database (for now, store as base64 - in production use MinIO/S3)
        import base64
        file_data = base64.b64encode(file_content).decode('utf-8')
        
        # Insert document record
        document_id = uuid4()
        insert_query = """
        INSERT INTO project_documents (id, project_id, document_type, filename, original_filename, 
                                     file_type, file_size, file_data, uploaded_at)
        VALUES (:id, :project_id, :document_type, :filename, :original_filename, :file_type, :file_size, :file_data, :uploaded_at)
        """
        
        now = datetime.utcnow()
        await db.execute(insert_query, {
            "id": document_id,
            "project_id": project_id,
            "document_type": document_type.value,
            "filename": unique_filename,
            "original_filename": file.filename,
            "file_type": file.content_type or "application/pdf",
            "file_size": len(file_content),
            "file_data": file_data,
            "uploaded_at": now
        })
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="document_upload",
            project_id=str(project_id),
            details={"filename": file.filename, "size": len(file_content), "document_type": document_type.value}
        )
        
        return DocumentResponse(
            document_id=str(document_id),
            filename=file.filename,
            document_type=document_type.value,
            file_type=file.content_type or "application/pdf",
            file_size=len(file_content),
            uploaded_at=now
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload document: {str(e)}"
        )


@router.get("/{project_id}/documents", tags=["Documents"], response_model=DocumentListResponse)
async def list_documents(
    project_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> DocumentListResponse:
    """
    List all documents uploaded to a project.
    """
    try:
        # Validate project exists
        project_query = """
        SELECT id, name FROM projects WHERE id = :project_id
        """
        project_result = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Get documents
        documents_query = """
        SELECT id, document_type, filename, original_filename, file_type, file_size, uploaded_at
        FROM project_documents 
        WHERE project_id = :project_id
        ORDER BY uploaded_at DESC
        """
        
        documents = await db.fetch_all(documents_query, {"project_id": project_id})
        
        document_responses = [
            DocumentResponse(
                document_id=str(doc["id"]),
                filename=doc["original_filename"],
                document_type=doc.get("document_type", "survey_pdf"),
                file_type=doc["file_type"],
                file_size=doc["file_size"],
                uploaded_at=doc["uploaded_at"]
            )
            for doc in documents
        ]
        
        return DocumentListResponse(
            project_id=str(project_id),
            project_name=project_result["name"],
            documents=document_responses,
            total_documents=len(documents)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to list documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list documents: {str(e)}"
        )


@router.delete("/{project_id}/documents/{document_id}", tags=["Documents"])
async def delete_document(
    project_id: UUID,
    document_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """
    Delete a document from a project.
    """
    try:
        # Validate project exists
        project_query = """
        SELECT id, name FROM projects WHERE id = :project_id
        """
        project_result = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Check if document exists and belongs to this project
        document_query = """
        SELECT id, original_filename, document_type FROM project_documents 
        WHERE id = :document_id AND project_id = :project_id
        """
        document = await db.fetch_one(document_query, {
            "document_id": document_id,
            "project_id": project_id
        })
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found or does not belong to this project"
            )
        
        # Delete the document
        delete_query = """
        DELETE FROM project_documents 
        WHERE id = :document_id AND project_id = :project_id
        """
        await db.execute(delete_query, {
            "document_id": document_id,
            "project_id": project_id
        })
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="document_deleted",
            project_id=str(project_id),
            details={
                "document_id": str(document_id),
                "filename": document["original_filename"],
                "document_type": document.get("document_type")
            }
        )
        
        return {
            "status": "success",
            "message": "Document deleted successfully",
            "document_id": str(document_id),
            "project_id": str(project_id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document: {str(e)}"
        )


@router.get("/{project_id}/documents/{document_id}/download", tags=["Documents"])
async def download_document(
    project_id: UUID,
    document_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
) -> Response:
    """
    Download a document file.
    
    Returns the binary file content with proper headers for download.
    """
    try:
        # Validate project exists
        project_query = """
        SELECT id, name FROM projects WHERE id = :project_id
        """
        project_result = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Get document information and file data
        document_query = """
        SELECT id, original_filename, file_type, file_data, file_size 
        FROM project_documents 
        WHERE id = :document_id AND project_id = :project_id
        """
        document = await db.fetch_one(document_query, {
            "document_id": document_id,
            "project_id": project_id
        })
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found or does not belong to this project"
            )
        
        # Decode the base64 file data
        try:
            file_content = base64.b64decode(document["file_data"])
        except Exception as e:
            logger.error(f"Failed to decode file data for document {document_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to decode file data"
            )
        
        # Sanitize filename for HTTP headers (handle Unicode characters)
        sanitized_filename = sanitize_filename(document["original_filename"])
        
        # Set up response headers with sanitized filename
        headers = {
            "Content-Type": document["file_type"] or "application/octet-stream",
            "Content-Disposition": f"attachment; filename=\"{sanitized_filename}\"",
            "Content-Length": str(len(file_content))
        }
        
        # Log the download activity
        log_agent_activity(
            agent_id="API-Gateway",
            activity="document_downloaded",
            project_id=str(project_id),
            details={
                "document_id": str(document_id),
                "original_filename": document["original_filename"],
                "sanitized_filename": sanitized_filename,
                "file_size": document["file_size"],
                "filename_sanitized": sanitized_filename != document["original_filename"]
            }
        )
        
        return Response(
            content=file_content,
            media_type=document["file_type"] or "application/octet-stream",
            headers=headers
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to download document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download document: {str(e)}"
        )


@router.post("/{project_id}/analyze-a1", tags=["A1-Zoning"])
async def analyze_a1_zoning(
    project_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
):
    """
    Trigger A1-Zoning analysis for a project.
    
    This endpoint calls the A1-Zoning service to perform site analysis.
    """
    try:
        # Emit A1 analysis started
        await websocket_manager.emit_agent_started(
            project_id=str(project_id),
            agent_id="A1-Zoning",
            agent_name="A1-Zoning Analysis"
        )
        
        # Validate project exists
        await websocket_manager.emit_workflow_progress(
            project_id=str(project_id),
            progress=10,
            message="Validating project data..."
        )
        
        project_query = """
        SELECT id, name, address, municipality, zoning FROM projects WHERE id = :project_id
        """
        project_result = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_result:
            await websocket_manager.emit_agent_failed(
                project_id=str(project_id),
                agent_id="A1-Zoning",
                agent_name="A1-Zoning Analysis",
                error="Project not found"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Get project documents
        await websocket_manager.emit_workflow_progress(
            project_id=str(project_id),
            progress=20,
            message="Loading project documents..."
        )
        
        documents_query = """
        SELECT id, document_type, original_filename, file_type, file_data FROM project_documents 
        WHERE project_id = :project_id
        """
        documents = await db.fetch_all(documents_query, {"project_id": project_id})
        
        if not documents:
            await websocket_manager.emit_agent_failed(
                project_id=str(project_id),
                agent_id="A1-Zoning",
                agent_name="A1-Zoning Analysis",
                error="No documents uploaded"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No documents uploaded. Please upload survey PDFs and zoning documents first."
            )
        
        # Prepare A1-Zoning request
        await websocket_manager.emit_workflow_progress(
            project_id=str(project_id),
            progress=30,
            message="Processing documents and preparing analysis request..."
        )
        
        import httpx
        import base64
        
        # Use document types to categorize files properly
        survey_pdf_url = None
        zoning_pdf_url = None
        
        for doc in documents:
            doc_type = doc.get("document_type", "survey_pdf")
            if doc_type == "survey_pdf":
                survey_pdf_url = f"data:application/pdf;base64,{doc['file_data']}"
            elif doc_type == "zoning_document":
                zoning_pdf_url = f"data:application/pdf;base64,{doc['file_data']}"
            elif not survey_pdf_url:
                # Fallback to first document if no survey found
                survey_pdf_url = f"data:application/pdf;base64,{doc['file_data']}"
        
        # Prepare request payload matching ZoningRequest model
        a1_request = {
            "project_id": str(project_id),
            "address": project_result["address"],
            "municipality": project_result["municipality"],
            "zoning_classification": project_result.get("zoning"),
            "survey_pdf_url": survey_pdf_url,
            "zoning_pdf_url": zoning_pdf_url,
            "enable_variance_analysis": True,
            "include_environmental_constraints": True,
            "detailed_analysis": True
        }
        
        # Call A1-Zoning service
        await websocket_manager.emit_workflow_progress(
            project_id=str(project_id),
            progress=50,
            message="Calling A1-Zoning service for analysis..."
        )
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    "http://localhost:8001/analyze",
                    json=a1_request
                )
                
                if response.status_code == 200:
                    await websocket_manager.emit_workflow_progress(
                        project_id=str(project_id),
                        progress=80,
                        message="A1-Zoning analysis completed, storing results..."
                    )
                    
                    a1_result = response.json()
                    
                    # Store A1 analysis result in artifacts table
                    artifact_id = uuid4()
                    artifact_query = """
                    INSERT INTO artifacts (id, project_id, agent_id, artifact_type, version, data, status)
                    VALUES (:id, :project_id, :agent_id, :artifact_type, :version, :data, :status)
                    """
                    
                    await db.execute(artifact_query, {
                        "id": artifact_id,
                        "project_id": project_id,
                        "agent_id": "A1-Zoning",
                        "artifact_type": "zoning_analysis",
                        "version": "1.0",
                        "data": json.dumps(a1_result),
                        "status": "completed"
                    })
                    
                    # Update project status
                    update_project_query = """
                    UPDATE projects SET status = 'a1_completed', updated_at = :updated_at
                    WHERE id = :project_id
                    """
                    await db.execute(update_project_query, {
                        "project_id": project_id,
                        "updated_at": datetime.utcnow()
                    })
                    
                    # Emit agent completion success
                    await websocket_manager.emit_agent_completed(
                        project_id=str(project_id),
                        agent_id="A1-Zoning",
                        agent_name="A1-Zoning Analysis",
                        result=a1_result
                    )
                    
                    await websocket_manager.emit_workflow_progress(
                        project_id=str(project_id),
                        progress=100,
                        message="A1-Zoning analysis completed successfully!"
                    )
                    
                    log_agent_activity(
                        agent_id="API-Gateway",
                        activity="a1_analysis_completed",
                        project_id=str(project_id),
                        details={"artifact_id": str(artifact_id), "status": "success"}
                    )
                    
                    return {
                        "status": "completed",
                        "project_id": str(project_id),
                        "artifact_id": str(artifact_id),
                        "analysis_result": a1_result,
                        "message": "A1-Zoning analysis completed successfully"
                    }
                    
                else:
                    error_detail = response.text
                    logger.error(f"A1-Zoning service error: {response.status_code} - {error_detail}")
                    
                    await websocket_manager.emit_agent_failed(
                        project_id=str(project_id),
                        agent_id="A1-Zoning",
                        agent_name="A1-Zoning Analysis",
                        error=f"Service error: {error_detail}"
                    )
                    
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=f"A1-Zoning service error: {error_detail}"
                    )
                    
        except httpx.TimeoutException:
            await websocket_manager.emit_agent_failed(
                project_id=str(project_id),
                agent_id="A1-Zoning",
                agent_name="A1-Zoning Analysis",
                error="Service timeout"
            )
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="A1-Zoning service timeout. Analysis may still be processing."
            )
        except httpx.ConnectError:
            await websocket_manager.emit_agent_failed(
                project_id=str(project_id),
                agent_id="A1-Zoning",
                agent_name="A1-Zoning Analysis",
                error="Service unavailable"
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="A1-Zoning service unavailable. Please ensure the service is running on port 8001."
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to analyze A1-Zoning: {e}")
        await websocket_manager.emit_agent_failed(
            project_id=str(project_id),
            agent_id="A1-Zoning",
            agent_name="A1-Zoning Analysis",
            error=f"Unexpected error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze A1-Zoning: {str(e)}"
        )


@router.get("/{project_id}/a1-results", tags=["A1-Zoning"])
async def get_a1_results(
    project_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
):
    """
    Get A1-Zoning analysis results for a project.
    """
    try:
        # Validate project exists
        project_query = """
        SELECT id, name FROM projects WHERE id = :project_id
        """
        project_result = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Get A1-Zoning artifacts
        artifacts_query = """
        SELECT id, artifact_type, version, data, status, created_at
        FROM artifacts 
        WHERE project_id = :project_id AND agent_id = 'A1-Zoning'
        ORDER BY created_at DESC
        """
        
        artifacts = await db.fetch_all(artifacts_query, {"project_id": project_id})
        
        if not artifacts:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No A1-Zoning analysis found for this project"
            )
        
        # Parse the latest artifact
        latest_artifact = artifacts[0]
        analysis_data = json.loads(latest_artifact["data"]) if isinstance(latest_artifact["data"], str) else latest_artifact["data"]
        
        return {
            "project_id": str(project_id),
            "project_name": project_result["name"],
            "artifact_id": str(latest_artifact["id"]),
            "analysis_version": latest_artifact["version"],
            "status": latest_artifact["status"],
            "completed_at": latest_artifact["created_at"].isoformat(),
            "analysis_result": analysis_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get A1 results: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get A1 results: {str(e)}"
        )


@router.delete("/{project_id}", tags=["Projects"])
async def delete_project(
    project_id: UUID,
    db: DatabaseManager = Depends(get_db_manager),
    auth: AuthManager = Depends(get_auth_manager)
):
    """
    Delete a project and all associated data.
    
    This endpoint performs a cascading delete of:
    - Project documents
    - Workflow states
    - Generated artifacts
    - The project itself
    
    **WARNING**: This operation is irreversible.
    """
    try:
        # Validate project exists
        project_query = """
        SELECT id, name, status FROM projects WHERE id = :project_id
        """
        project_data = await db.fetch_one(project_query, {"project_id": project_id})
        
        if not project_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Check if project is in a state that allows deletion
        # Prevent deletion of projects that are actively processing
        if project_data["status"] in ["processing", "a1_processing"]:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Cannot delete project with status '{project_data['status']}'. Wait for processing to complete or cancel the workflow first."
            )
        
        # Begin transaction for cascading delete
        async with db.get_session() as session:
            # 1. Delete project documents
            delete_documents_query = """
            DELETE FROM project_documents 
            WHERE project_id = :project_id
            """
            documents_result = await session.execute(text(delete_documents_query), {"project_id": project_id})
            documents_deleted = documents_result.rowcount
            
            # 2. Delete workflow states
            delete_workflow_query = """
            DELETE FROM workflow_states 
            WHERE project_id = :project_id
            """
            workflow_result = await session.execute(text(delete_workflow_query), {"project_id": project_id})
            workflow_deleted = workflow_result.rowcount
            
            # 3. Delete generated artifacts
            delete_artifacts_query = """
            DELETE FROM artifacts 
            WHERE project_id = :project_id
            """
            artifacts_result = await session.execute(text(delete_artifacts_query), {"project_id": project_id})
            artifacts_deleted = artifacts_result.rowcount
            
            # 4. Delete the project itself
            delete_project_query = """
            DELETE FROM projects 
            WHERE id = :project_id
            """
            project_result = await session.execute(text(delete_project_query), {"project_id": project_id})
            project_deleted = project_result.rowcount
            
            # Log the deletion
            logger.info(
                f"Project deleted successfully",
                project_id=str(project_id),
                project_name=project_data["name"],
                documents_deleted=documents_deleted,
                workflow_deleted=workflow_deleted,
                artifacts_deleted=artifacts_deleted
            )
        
        return {
            "message": "Project deleted successfully",
            "project_id": str(project_id),
            "project_name": project_data["name"],
            "deleted_components": {
                "documents": documents_deleted,
                "workflow_states": workflow_deleted,
                "artifacts": artifacts_deleted,
                "project": project_deleted
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete project {project_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete project: {str(e)}"
        )
