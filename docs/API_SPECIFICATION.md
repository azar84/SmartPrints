# SmartPrints API Specification
**REST API & WebSocket Documentation**

## 🌐 **BASE CONFIGURATION**

### **API Gateway**
- **Base URL**: `http://localhost:8000` (development)
- **Production**: `https://api.smartprints.com`
- **API Version**: v1
- **Documentation**: `/docs` (OpenAPI/Swagger)

### **Authentication**
```bash
# Headers
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

### **Frontend Integration Notes (Updated October 2025)**

#### **Enhanced Project Creation with Zoning**
Frontend now includes zoning classification in project creation flow:
```typescript
// Frontend integration for CreateProjectModal
const createProject = async (data: {
  name: string
  address: string
  municipality: string
  zoning: string  // NEW: Required zoning field
  building_type?: string
  description?: string
}) => {
  const response = await apiClient.post('/projects/', data)
  return response.data
}
```

#### **Document Management Integration**
Frontend implements persistent document management per project:
```typescript
// DocumentManager component integration patterns
interface ProjectDocument {
  id: string
  project_id: string
  document_type: 'survey_pdf' | 'zoning_document' | 'site_plan' | 'elevation' | 'other'
  file_name: string
  file_size: number
  upload_date: string
}

// Current: localStorage mock, preparing for API integration
// Future: Direct API calls to document endpoints
```

#### **Enhanced A1 Analysis Integration**
A1AnalysisButton now uses stored project context:
```typescript
// Enhanced A1 analysis call
const analyzeA1Zoning = async (projectId: string) => {
  // No longer requires document upload - uses stored documents
  // Validates required documents exist before API call
  // Integrates with project zoning context
  const response = await apiClient.post(`/projects/${projectId}/analyze-a1`)
  return response.data
}
```

---

## 🔐 **AUTHENTICATION ENDPOINTS**

### **POST /auth/login**
```json
{
  "request": {
    "email": "user@example.com", 
    "password": "password123"
  },
  "response": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "role": "architect"
    }
  }
}
```

### **GET /auth/me**
```json
{
  "response": {
    "id": "uuid",
    "email": "user@example.com", 
    "role": "architect",
    "created_at": "2025-01-01T00:00:00Z"
  }
}
```

---

## 📂 **PROJECT ENDPOINTS**

### **GET /projects**
List all user projects
```json
{
  "response": {
    "projects": [
      {
        "id": "uuid",
        "name": "Residential Project #1",
        "address": "123 Main St, City, State",
        "status": "completed",
        "created_at": "2025-01-01T00:00:00Z",
        "updated_at": "2025-01-02T00:00:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
}
```

### **GET /projects/zoning-types**
Get list of supported zoning classifications
```json
{
  "response": {
    "zoning_types": [
      {"value": "A1", "label": "A1 - Low Density Residential"},
      {"value": "A2", "label": "A2 - Medium Density Residential"},
      {"value": "R1", "label": "R1 - Single Family Residential"},
      {"value": "PUD", "label": "PUD - Planned Unit Development"},
      {"value": "MXD", "label": "MXD - Mixed Use Development"}
    ],
    "supports_custom": true,
    "custom_validation": {
      "max_length": 20,
      "format": "Letters, numbers, hyphens, periods, and slashes only"
    }
  }
}
```

### **POST /projects**
Create new project
```json
{
  "request": {
    "name": "My New Project",
    "address": "456 Oak Ave, Town, State",
    "municipality": "Town Planning Department",
    "zoning": "A1"
  },
  "response": {
    "id": "uuid",
    "name": "My New Project", 
    "address": "456 Oak Ave, Town, State",
    "municipality": "Town Planning Department",
    "zoning": "A1",
    "status": "draft",
    "progress": 0,
    "workflow_id": "wf_uuid",
    "agents_completed": 0,
    "total_agents": 12,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  }
}
```

**Frontend Integration (CreateProjectModal):**
```typescript
// Enhanced form handling with zoning support
const [showCustomZoning, setShowCustomZoning] = useState(false)
const [customZoning, setCustomZoning] = useState('')

// Dynamic zoning validation and submission
const handleSubmit = async (formData) => {
  const finalZoning = showCustomZoning ? customZoning : formData.zoning
  
  try {
    const project = await api.projects.create({
      ...formData,
      zoning: finalZoning
    })
    // Project created successfully with zoning
  } catch (error) {
    // Handle custom zoning validation errors
    if (error.message.includes('Custom zoning')) {
      setShowCustomZoning(false) // Fall back to predefined options
    }
  }
}
```

**Frontend Integration (EditProjectModal ⭐ New):**
```typescript
// Edit project with smart form pre-population
const editProject = async (projectId: string, updates: ProjectUpdate) => {
  try {
    const updatedProject = await api.projects.update(projectId, {
      name: updates.name,
      address: updates.address,
      municipality: updates.municipality,
      zoning: updates.zoning,
      building_type: updates.building_type,
      description: updates.description
    })
    
    // Update local state optimistically
    setProject(updatedProject)
    toast.success('Project updated successfully!')
    
  } catch (error) {
    // Handle validation errors (e.g., custom zoning not supported)
    toast.error(error.message || 'Failed to update project')
  }
}
```

**Frontend Integration (Delete Project ⭐ New):**
```typescript
// Delete project with confirmation modal
const deleteProject = async (projectId: string, projectName: string) => {
  try {
    // Show confirmation modal with project name
    const confirmed = await showDeleteConfirmation(projectName)
    
    if (confirmed) {
      // API call to delete project
      await api.projects.delete(projectId)
      
      // Navigate back to dashboard
      router.push('/')
      
      // User feedback
      toast.success('Project deleted successfully!')
    }
  } catch (error) {
    // Handle deletion errors
    toast.error(error.message || 'Failed to delete project')
  }
}
```

### **PUT /projects/{id}**
Update existing project (partial updates supported)
```json
{
  "request": {
    "name": "Updated Project Name",
    "zoning": "PUD",
    "municipality": "New Municipality"
  },
  "response": {
    "id": "uuid",
    "name": "Updated Project Name", 
    "address": "456 Oak Ave, Town, State",
    "municipality": "New Municipality",
    "zoning": "PUD",
    "status": "draft",
    "progress": 15,
    "workflow_id": "wf_uuid",
    "agents_completed": 1,
    "total_agents": 12,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T12:00:00Z"
  }
}
```

### **GET /projects/{id}**
Get project details
```json
{
  "response": {
    "id": "uuid",
    "name": "Project Name",
    "address": "123 Address",
    "municipality": "City Planning Department",
    "zoning": "R1",
    "status": "in_progress", 
    "progress": 25.0,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T06:00:00Z",
    "workflow_id": "wf_uuid",
    "agents_completed": 1,
    "total_agents": 12,
    "workflow_state": {
      "current_step": "A2-SiteLayout",
      "status": "running",
      "progress": 25,
      "completed_agents": ["A1-Zoning"],
      "failed_agents": [],
      "hitl_checkpoints": []
    },
    "artifacts": {
      "zoning_analysis": "artifact_uuid"
    },
    "hitl_checkpoints": []
  }
}
```

### **DELETE /projects/{id}**
Delete project and all associated data
```json
{
  "request": {
    "project_id": "uuid"
  },
  "response": {
    "message": "Project deleted successfully",
    "project_id": "uuid",
    "project_name": "Project Name",
    "deleted_components": {
      "documents": 3,
      "workflow_states": 1,
      "artifacts": 5,
      "project": 1
    }
  },
  "error_cases": {
    "404": "Project not found",
    "409": "Cannot delete project with status 'processing'. Wait for processing to complete first."
  }
}
```

**⚠️ WARNING**: This operation is irreversible and will delete:
- All project documents
- Workflow states and history
- Generated artifacts from all agents
- The project record itself

**Business Rules**:
- Projects with status `processing` or `a1_processing` cannot be deleted
- All related data is cascading deleted in a single transaction
- Operation is logged for audit purposes

### **POST /projects/{id}/start**
Start workflow for project
```json
{
  "request": {
    "files": [
      {
        "type": "survey_pdf",
        "file_id": "uuid"
      }
    ],
    "options": {
      "skip_hitl_gates": false,
      "agents_to_run": ["A1", "A2", "A3"]
    }
  },
  "response": {
    "workflow_id": "uuid",
    "status": "started",
    "estimated_completion": "2025-01-01T01:00:00Z"
  }
}
```

### **POST /projects/{id}/documents**
Upload documents to project
```json
{
  "request": {
    "multipart/form-data": {
      "file": "survey.pdf (binary)",
      "document_type": "survey_pdf (form field)"
    }
  },
  "response": {
    "document_id": "uuid",
    "filename": "survey.pdf",
    "document_type": "survey_pdf",
    "file_type": "application/pdf",
    "file_size": 1024000,
    "uploaded_at": "2025-01-01T00:00:00Z"
  }
}
```

**Request Format:**
- Content-Type: `multipart/form-data`
- `file`: Binary file data (PDF only, max 10MB)
- `document_type`: Form field with values: `survey_pdf`, `zoning_document`, `site_plan`, `elevation`, `other`

### **GET /projects/{id}/documents/{document_id}/download**
Download document file
```json
{
  "request": {
    "project_id": "uuid (path parameter)",
    "document_id": "uuid (path parameter)"
  },
  "response": {
    "content_type": "application/pdf",
    "content_disposition": "attachment; filename=\"original_filename.pdf\"",
    "content_length": "file_size_in_bytes",
    "body": "binary_file_content"
  },
  "error_cases": {
    "404": "Project not found or document not found",
    "422": "Invalid UUID format"
  }
}
```

**Response Headers:**
- `Content-Type`: MIME type of the file (e.g., `application/pdf`)
- `Content-Disposition`: `attachment; filename="sanitized_filename.ext"`
- `Content-Length`: Size of the file in bytes

**Binary Response:**
- Returns the actual file content as binary data
- Properly decoded from base64 storage
- Maintains original file integrity

**Filename Sanitization:**
- Unicode characters are automatically converted to ASCII equivalents
- Special characters (`<>:"/\|?*`) are replaced with underscores
- Multiple spaces are replaced with single underscores
- File extensions are preserved when safe
- Fallback to "download" if sanitization fails

**Examples:**
- `résumé.pdf` → `resume.pdf`
- `测试文档.pdf` → `pdf.pdf` (Unicode removed, extension preserved)
- `file with spaces.pdf` → `file_with_spaces.pdf`

**Frontend Integration (DocumentManager):**
```typescript
// Document upload with type selection and validation
const uploadDocument = async (file: File, documentType: DocumentType) => {
  // Frontend validation
  if (file.type !== 'application/pdf') {
    toast.error('Only PDF files are supported')
    return
  }
  
  if (file.size > 10 * 1024 * 1024) {
    toast.error('File size must be less than 10MB')
    return
  }
  
  // Upload with progress tracking
  const formData = new FormData()
  formData.append('file', file)
  formData.append('document_type', documentType)
  
  const response = await api.files.upload(file, projectId, documentType)
  // Document stored with type classification for agent context
}
```

### **GET /projects/{id}/documents**
List project documents
```json
{
  "response": {
    "project_id": "uuid",
    "project_name": "Project Name",
    "documents": [
      {
        "document_id": "uuid",
        "filename": "survey.pdf",
        "document_type": "survey_pdf",
        "file_type": "application/pdf",
        "file_size": 1024000,
        "uploaded_at": "2025-01-01T00:00:00Z"
      }
    ],
    "total_documents": 1
  }
}
```

### **DELETE /projects/{id}/documents/{document_id}**
Delete project document
```json
{
  "response": {
    "status": "success",
    "message": "Document deleted successfully",
    "document_id": "uuid",
    "project_id": "uuid"
  }
}
```

### **POST /projects/{id}/analyze-a1**
Trigger A1-Zoning analysis using stored documents and zoning
```json
{
  "request": {},
  "response": {
    "status": "completed",
    "project_id": "uuid",
    "artifact_id": "uuid",
    "analysis_result": {
      "site_constraints": {
        "setbacks": {
          "front": 25,
          "rear": 20,
          "side_left": 10,
          "side_right": 10
        },
        "max_coverage": 0.4,
        "max_height": 35,
        "zoning_classification": "R1",
        "buildable_envelope": {
          "coordinates": [[0,0], [100,0], [100,100], [0,100]]
        }
      },
      "confidence_score": 0.95,
      "processing_time": 1.2
    },
    "message": "A1-Zoning analysis completed successfully"
  }
}
```

**Frontend Integration (A1AnalysisButton):**
```typescript
// Enhanced A1 analysis with document and zoning validation
const startAnalysis = async () => {
  // Load and validate stored documents
  const projectDocuments = getDocuments(projectId)
  const requiredTypes = ['survey_pdf', 'zoning_document']
  
  // Validate required documents exist
  const hasRequiredDocs = requiredTypes.every(type => 
    projectDocuments.some(doc => doc.document_type === type)
  )
  
  if (!hasRequiredDocs) {
    toast.error('Please upload both Survey PDF and Zoning Document')
    return
  }
  
  // Validate project has zoning classification
  if (!projectZoning) {
    toast.error('Project zoning classification is required')
    return
  }
  
  // Start analysis using stored context
  const results = await api.projects.analyzeA1Zoning(projectId)
  // Results include enhanced context from stored documents and zoning
}
```

### **GET /projects/{id}/a1-results**
Get A1-Zoning analysis results
```json
{
  "response": {
    "project_id": "uuid",
    "project_name": "Project Name",
    "artifact_id": "uuid",
    "analysis_version": "1.0",
    "status": "completed",
    "completed_at": "2025-01-01T00:00:00Z",
    "analysis_result": {
      "site_constraints": {
        "setbacks": {"front": 25, "rear": 20},
        "max_coverage": 0.4,
        "zoning_classification": "R1"
      }
    }
  }
}
```

---

## 🤖 **AGENT ENDPOINTS**

### **GET /agents**
List available agents
```json
{
  "response": {
    "agents": [
      {
        "id": "A1-Zoning",
        "name": "Zoning Analysis Agent",
        "status": "healthy",
        "version": "1.0.0",
        "capabilities": ["document_parsing", "zoning_analysis"],
        "endpoint": "http://localhost:8001"
      }
    ]
  }
}
```

### **POST /agents/{agent_id}/analyze**
Direct agent analysis
```json
{
  "request": {
    "project_id": "uuid",
    "input_data": {
      "address": "123 Main St",
      "municipality": "City Planning"
    },
    "configuration": {
      "confidence_threshold": 0.8
    }
  },
  "response": {
    "id": "uuid",
    "agent_id": "A1-Zoning",
    "project_id": "uuid", 
    "output_data": {
      "site_constraints": {
        "max_coverage": 0.4,
        "setbacks": {"front": 25, "rear": 20}
      }
    },
    "confidence_score": 0.95,
    "processing_time": 1.2,
    "is_valid": true,
    "validation_results": []
  }
}
```

### **GET /agents/{agent_id}/health**
Agent health check
```json
{
  "response": {
    "status": "healthy",
    "agent_id": "A1-Zoning", 
    "version": "1.0.0",
    "uptime": 3600,
    "last_request": "2025-01-01T00:00:00Z",
    "services": {
      "database": "healthy",
      "storage": "healthy", 
      "dependencies": "healthy"
    }
  }
}
```

---

## 📁 **FILE ENDPOINTS**

### **POST /files/upload**
Upload files for analysis
```bash
curl -X POST "http://localhost:8000/files/upload" \
  -H "Authorization: Bearer <token>" \
  -F "file=@survey.pdf" \
  -F "file_type=survey_pdf" \
  -F "project_id=uuid"
```

```json
{
  "response": {
    "file_id": "uuid",
    "filename": "survey.pdf",
    "size": 1024000,
    "file_type": "survey_pdf", 
    "upload_url": "/files/uuid",
    "status": "uploaded"
  }
}
```

### **GET /files/{file_id}**
Download file
```bash
curl -X GET "http://localhost:8000/files/{file_id}" \
  -H "Authorization: Bearer <token>" \
  -o downloaded_file.pdf
```

---

## 🔄 **WORKFLOW ENDPOINTS**

### **GET /workflows/{workflow_id}/status**
Get workflow status
```json
{
  "response": {
    "id": "uuid",
    "project_id": "uuid",
    "status": "running",
    "current_stage": "floor_plans", 
    "progress": 45.0,
    "started_at": "2025-01-01T00:00:00Z",
    "estimated_completion": "2025-01-01T02:00:00Z",
    "completed_agents": [
      {
        "agent_id": "A1-Zoning",
        "completed_at": "2025-01-01T00:30:00Z", 
        "processing_time": 1.2,
        "confidence_score": 0.95
      }
    ],
    "current_agent": {
      "agent_id": "A3-FloorPlans",
      "started_at": "2025-01-01T01:00:00Z",
      "progress": 25.0
    },
    "next_hitl_gate": "floor_plan_approval"
  }
}
```

### **POST /workflows/{workflow_id}/approve** 
HITL approval
```json
{
  "request": {
    "checkpoint": "floor_plan_approval",
    "approved": true,
    "feedback": "Please adjust kitchen layout",
    "changes": {
      "kitchen_position": "northwest_corner"
    }
  },
  "response": {
    "status": "approved",
    "workflow_resumed": true,
    "next_agents": ["A4-Openings", "A5-Kitchen"]
  }
}
```

---

## 🔌 **WEBSOCKET CONNECTIONS**

### **Connection**
```javascript
// General updates
const ws = new WebSocket('ws://localhost:8000/ws');

// Project-specific updates  
const projectWs = new WebSocket('ws://localhost:8000/ws/project/uuid');
```

### **Event Types**
```json
// Workflow progress
{
  "type": "workflow.progress",
  "data": {
    "project_id": "uuid",
    "workflow_id": "uuid", 
    "progress": 45.0,
    "current_agent": "A3-FloorPlans"
  }
}

// Agent completed
{
  "type": "agent.completed", 
  "data": {
    "agent_id": "A1-Zoning",
    "project_id": "uuid",
    "processing_time": 1.2,
    "confidence_score": 0.95,
    "artifact_url": "/artifacts/uuid"
  }
}

// HITL checkpoint
{
  "type": "workflow.checkpoint",
  "data": {
    "checkpoint": "floor_plan_approval", 
    "project_id": "uuid",
    "approval_required": true,
    "preview_url": "/previews/uuid"
  }
}

// Workflow completed
{
  "type": "workflow.completed",
  "data": {
    "project_id": "uuid",
    "workflow_id": "uuid",
    "total_time": 7200,
    "final_deliverables": "/deliverables/uuid"
  }
}
```

---

## ❌ **ERROR RESPONSES**

### **Standard Error Format**
```json
{
  "error": {
    "code": 400,
    "message": "Validation failed",
    "details": "Address field is required",
    "field": "address",
    "request_id": "uuid"
  }
}
```

### **Common HTTP Status Codes**
- **200**: Success
- **201**: Created successfully  
- **400**: Bad request (validation error)
- **401**: Unauthorized (invalid/expired token)
- **403**: Forbidden (insufficient permissions)
- **404**: Resource not found
- **422**: Unprocessable entity (schema validation error)
- **429**: Rate limit exceeded
- **500**: Internal server error
- **503**: Service unavailable

---

## 📊 **PAGINATION & FILTERING**

### **Query Parameters**
```bash
GET /projects?page=1&per_page=20&status=completed&sort=created_at&order=desc
```

### **Response Format**
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 20, 
    "total": 100,
    "total_pages": 5,
    "has_next": true,
    "has_prev": false
  }
}
```

---

## 🧪 **TESTING THE API**

### **Using curl**
```bash
# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password"}'

# Create project
curl -X POST http://localhost:8000/projects \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Project", "address": "123 Test St"}'
```

### **Using JavaScript**
```javascript
// API client setup
const apiClient = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
});

// Create project
const project = await apiClient.post('/projects', {
  name: 'My Project',
  address: '123 Main St'
});
```

---

## 📈 **RATE LIMITING**

- **Default**: 100 requests per minute per IP
- **Authenticated**: 1000 requests per minute per user
- **Headers**: `X-RateLimit-Remaining`, `X-RateLimit-Reset`

---

**For interactive API testing, visit: http://localhost:8000/docs**

*Last Updated: September 28, 2025*
