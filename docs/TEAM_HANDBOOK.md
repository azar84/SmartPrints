# SmartPrints Team Handbook
**Development Standards & Best Practices**

## 👥 **TEAM STRUCTURE**

### **🎨 Frontend Team**
- **Technologies**: Next.js, React, TypeScript, Three.js, Tailwind CSS, React Hot Toast
- **Responsibilities**: UI/UX, CAD visualization, HITL interfaces, WebSocket integration, Document Management, Project Management
- **Current Focus**: Enhanced document management, zoning classification, persistent storage integration

### **🔧 Backend Team** 
- **Technologies**: Python, FastAPI, Pydantic, OR-Tools, OpenAI
- **Responsibilities**: Agent development, API services, data processing
- **Current Focus**: A1-A12 agent implementation, dependency injection fixes

### **🏗️ DevOps Team**
- **Technologies**: Docker, Kubernetes, Prometheus, GitHub Actions
- **Responsibilities**: Infrastructure, deployment, monitoring, CI/CD
- **Current Focus**: Production deployment, observability stack

### **🧪 QA Team**
- **Technologies**: pytest, Locust, automated testing frameworks
- **Responsibilities**: Quality assurance, performance testing, production validation
- **Current Focus**: Test coverage expansion, golden dataset creation

---

## 🏗️ **AGENT DEVELOPMENT PATTERN**

### **4-Component Architecture**
Every agent MUST follow this pattern:
```python
# Standard structure
services/agents/aX_agent_name/
├── __init__.py
├── main.py        # FastAPI service entry
├── models.py      # Pydantic data models  
├── planner.py     # LLM-powered strategy
├── solver.py      # Deterministic algorithms
├── validator.py   # Rules-based validation
└── service.py     # Orchestration layer
```

### **Data Model Template**
```python
from schemas.base import ArtifactSchema

class AgentRequest(BaseModel):
    project_id: UUID
    input_data: Dict[str, Any]

class AgentResponse(ArtifactSchema):
    output_data: Dict[str, Any] 
    confidence_score: float = Field(ge=0.0, le=1.0)
    processing_time: float
    validation_results: List[ValidationResult]
```

### **Performance Requirements**
- **Processing Time**: <2 seconds
- **Memory Usage**: <512MB
- **Test Coverage**: >90% pass rate
- **Confidence Score**: >0.8 for production

---

## 🎨 **FRONTEND STANDARDS**

### **Component Structure**
```typescript
// Standard component template
interface ComponentProps {
  data: DataType;
  onUpdate?: (data: DataType) => void;
  className?: string;
}

export const Component: React.FC<ComponentProps> = ({
  data, 
  onUpdate,
  className
}) => {
  // Hooks
  const [state, setState] = useState<StateType>();
  
  // API calls with React Query
  const { data: apiData, isLoading } = useQuery(
    ['key', data.id],
    () => apiClient.getData(data.id)
  );

  return (
    <div className={clsx('base-styles', className)}>
      {/* Component content */}
    </div>
  );
};
```

### **Design System** [[memory:2316351]]
- **Primary**: #5243E9
- **Accent**: #A020F0  
- **Subtle**: #64748B
- **Font**: Manrope (bold for titles, regular for text)
- **Icons**: Material UI, Lucide, or Heroicons only
- **Backgrounds**: #F6F8FC / #FBFBFB for inputs

### **State Management**
- **Server State**: React Query for API calls
- **Local State**: React Context for global state, localStorage for temporary persistence
- **Forms**: React Hook Form with Zod validation, controlled inputs for dynamic forms
- **Document Storage**: localStorage for document management (mock), preparing for API integration

### **New Frontend Components (October 2025)**

#### **DocumentManager Component**
```typescript
interface DocumentManagerProps {
  projectId: string
  className?: string
}

// Features implemented:
// - Persistent document storage per project
// - Document type classification (survey_pdf, zoning_document, site_plan, elevation, other)
// - CRUD operations (add, list, delete documents)
// - File validation (PDF only, 10MB limit)
// - Storage status tracking
// - Professional UI with drag-and-drop interface
```

#### **Enhanced CreateProjectModal**
```typescript
interface CreateProjectModalProps {
  isOpen: boolean
  onClose: () => void
}

// New features added:
// - Zoning classification dropdown (A1, A2, R1, R2, R3, C1, C2, M1, M2)
// - Custom zoning input capability
// - Dynamic toggle between predefined and custom zoning
// - Enhanced form validation
// - Improved user experience with contextual help
```

#### **EditProjectModal ⭐ New October 2025**
```typescript
interface EditProjectModalProps {
  isOpen: boolean
  onClose: () => void
  project: ProjectDetail
  onUpdate?: (updatedProject: ProjectDetail) => void
}

// Features implemented:
// - Pre-populate form with existing project data
// - Support for editing all project fields (name, address, municipality, zoning, building_type, description)
// - Smart zoning handling (detects custom vs predefined zoning)
// - Dynamic zoning toggle with pre-selection
// - Real-time validation and error handling
// - Optimistic UI updates after successful edit
// - Enhanced user feedback with toast notifications
```

#### **Enhanced A1AnalysisButton**
```typescript
interface A1AnalysisButtonProps {
  projectId: string
  projectZoning?: string
  onAnalysisComplete?: (results: any) => void
  onAnalysisStart?: () => void
  className?: string
}

// Updated functionality:
// - Uses stored project documents instead of requiring re-upload
// - Validates required document types (survey_pdf, zoning_document)
// - Integrates with project zoning context
// - Enhanced status messaging and progress tracking
// - Real-time document change detection
```

#### **Component Patterns for Document Management**
```typescript
// Document type definitions
type DocumentType = 'survey_pdf' | 'zoning_document' | 'site_plan' | 'elevation' | 'other'

// Document interface
interface ProjectDocument {
  id: string
  project_id: string
  document_type: DocumentType
  file_name: string
  file_size: number
  upload_date: string
  file_path?: string
}

// Storage pattern (temporary localStorage, preparing for API)
const storeDocuments = (projectId: string, documents: ProjectDocument[]) => {
  localStorage.setItem(`documents_${projectId}`, JSON.stringify(documents))
}

const getDocuments = (projectId: string): ProjectDocument[] => {
  const stored = localStorage.getItem(`documents_${projectId}`)
  return stored ? JSON.parse(stored) : []
}
```

#### **Zoning Classification System**
```typescript
// Predefined zoning types (matching backend enum)
const ZONING_OPTIONS = [
  { value: 'A1', label: 'A1 - Single Family Residential' },
  { value: 'A2', label: 'A2 - Two Family Residential' },
  { value: 'R1', label: 'R1 - Low Density Residential' },
  { value: 'R2', label: 'R2 - Medium Density Residential' },
  { value: 'R3', label: 'R3 - Multi Family Residential' },
  { value: 'C1', label: 'C1 - Local Commercial' },
  { value: 'C2', label: 'C2 - General Commercial' },
  { value: 'M1', label: 'M1 - Light Industrial' },
  { value: 'M2', label: 'M2 - Heavy Industrial' }
]

// Custom zoning support (frontend ready, backend dependency)
const handleCustomZoning = (customValue: string) => {
  // Note: Backend validation required for custom zoning
  // Current: Only predefined enums accepted by backend
  // Future: String validation for custom municipal zoning codes
}

// Project editing pattern (NEW - October 2025)
const editProject = async (projectId: string, updates: Partial<ProjectData>) => {
  // API call with partial updates
  const updatedProject = await api.projects.update(projectId, updates)
  
  // Optimistic UI update
  onUpdate?.(updatedProject)
  
  // User feedback
  toast.success('Project updated successfully!')
}

// Project deletion pattern (NEW - October 2025)
const deleteProject = async (projectId: string) => {
  // Confirmation modal with project name
  const confirmed = await showDeleteConfirmation(projectName)
  
  if (confirmed) {
    // API call to delete project
    await api.projects.delete(projectId)
    
    // Navigate back to dashboard
    router.push('/')
    
    // User feedback
    toast.success('Project deleted successfully!')
  }
}
```

---

## 🔧 **BACKEND STANDARDS**

### **API Endpoints**
```python
@app.post("/analyze", response_model=AgentResponse)
async def analyze(
    request: AgentRequest,
    service: AgentService = Depends(get_service)
) -> AgentResponse:
    """Main analysis endpoint."""
    return await service.process_request(request)
```

### **Error Handling**
```python
try:
    result = await some_operation()
except SpecificError as e:
    logger.error(f"Operation failed: {e}")
    raise HTTPException(
        status_code=422,
        detail=f"Processing failed: {str(e)}"
    )
```

### **Testing Pattern**
```python
class TestAgent:
    async def test_process_request_success(self):
        request = AgentRequest(project_id=uuid4())
        response = await agent.process_request(request)
        
        assert response.is_valid
        assert response.confidence_score > 0.8
        assert response.processing_time < 2.0
```

---

## 🏗️ **DEVOPS STANDARDS**

### **Docker Configuration**
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
HEALTHCHECK --interval=30s --timeout=10s \
    CMD curl -f http://localhost:8001/health || exit 1

CMD ["python", "main.py"]
```

### **Kubernetes Deployment**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agent-name
spec:
  replicas: 3
  selector:
    matchLabels:
      app: agent-name
  template:
    spec:
      containers:
      - name: agent
        image: smartprints/agent:latest
        ports:
        - containerPort: 8001
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

### **Monitoring**
```python
# Metrics collection
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('agent_requests_total', 'Total requests', ['agent_id'])
REQUEST_DURATION = Histogram('agent_request_duration_seconds', 'Request duration')

@REQUEST_DURATION.time()
def process_request():
    REQUEST_COUNT.labels(agent_id='A1-Zoning').inc()
    # Process request
```

---

## 🧪 **QA STANDARDS**

### **Test Categories**
```python
# Unit tests
class TestComponent:
    def test_function_logic(self):
        result = function_under_test(input_data)
        assert result == expected_output

# Integration tests  
class TestAPIIntegration:
    async def test_endpoint_workflow(self):
        response = await client.post("/analyze", json=request_data)
        assert response.status_code == 200

# Performance tests
def test_performance_requirements():
    start = time.time()
    result = process_large_dataset()
    duration = time.time() - start
    assert duration < 2.0
```

### **Quality Gates**
- **Unit Tests**: >90% pass rate
- **Integration Tests**: All critical paths covered
- **Performance**: <2s processing, <512MB memory
- **Security**: No critical vulnerabilities

---

## 💻 **DEVELOPMENT WORKFLOW**

### **Git Workflow**
```bash
# Feature development
git checkout -b feature/agent-a2-site-layout
# Make changes
git commit -m "feat(a2): implement site layout planner"
git push origin feature/agent-a2-site-layout
# Create pull request
```

### **Commit Messages**
```bash
feat(frontend): add CAD layer visibility controls
fix(backend): resolve dependency injection in routers  
docs(api): update WebSocket event specifications
test(qa): add performance benchmarks for A1-Zoning
```

### **Code Review Checklist**
- [ ] Code follows team standards and patterns
- [ ] Tests written and passing
- [ ] Documentation updated
- [ ] Performance requirements met
- [ ] Security considerations addressed
- [ ] No breaking changes without migration plan

### **Daily Workflow**
```bash
# Morning routine
git pull origin main
make health-check
make test

# Development
make lint      # Format and validate
make test      # Run test suite  
make security  # Security scanning

# End of day
git push origin feature-branch
```

---

## 🔐 **SECURITY PRACTICES**

### **Code Security**
- **Input Validation**: All inputs validated with Pydantic
- **SQL Injection**: Use parameterized queries only
- **Authentication**: JWT tokens with expiration
- **Authorization**: Role-based access controls

### **Infrastructure Security**
- **Secrets**: Environment variables, never in code
- **TLS**: All communication encrypted
- **Network**: Firewall rules and service isolation
- **Container**: Non-root users, minimal base images

### **Data Protection**
- **PII**: Automatic detection and masking
- **Encryption**: AES-256 for data at rest
- **Backup**: Encrypted backups with retention policies
- **Audit**: All operations logged with user context

---

## 📚 **DOCUMENTATION STANDARDS**

### **Code Documentation**
```python
def process_zoning_analysis(request: ZoningRequest) -> ZoningResponse:
    """
    Process comprehensive zoning analysis for building site.
    
    Args:
        request: Zoning analysis request with site information
        
    Returns:
        Complete zoning analysis with buildable envelopes
        
    Raises:
        ValidationError: If site data is invalid
        ProcessingError: If analysis fails
    """
```

### **API Documentation**
- **OpenAPI**: Auto-generated from FastAPI
- **Examples**: Real request/response samples
- **Errors**: All error codes documented
- **Testing**: Interactive docs available

### **Team Documentation**  
- **Keep Updated**: Documentation updated with code changes
- **Be Concise**: Focus on essential information
- **Include Examples**: Code samples and usage patterns
- **Review Regularly**: Quarterly documentation reviews

---

## 🚀 **PERFORMANCE STANDARDS**

### **Application Performance**
- **API Response**: <200ms (95th percentile)
- **Agent Processing**: <2s per analysis
- **Frontend Load**: <3s first contentful paint
- **Database Queries**: <100ms average

### **System Performance**
- **Availability**: 99.9% uptime
- **Throughput**: >100 requests/minute per agent
- **Memory**: <512MB per service
- **CPU**: <80% utilization under normal load

### **Monitoring Requirements**
- **Health Checks**: All services monitored
- **Alerts**: Set for SLA violations
- **Dashboards**: Real-time performance visibility
- **Logs**: Structured logging with correlation IDs

---

## 🎯 **QUALITY STANDARDS**

### **Definition of Done**
- [ ] Feature implemented according to requirements
- [ ] Unit tests written and passing (>90%)
- [ ] Integration tests cover main workflows
- [ ] Code review completed and approved
- [ ] Documentation updated
- [ ] Performance requirements met
- [ ] Security review completed
- [ ] Deployed to staging and validated

### **Code Quality Metrics**
- **Test Coverage**: >80% minimum, >90% preferred
- **Cyclomatic Complexity**: <10 per function
- **Code Duplication**: <3% duplicate code
- **Technical Debt**: Regular refactoring scheduled

---

## 📞 **COMMUNICATION STANDARDS**

### **Team Communication**
- **Daily Standups**: Progress, blockers, help needed
- **Sprint Planning**: Clear goals and acceptance criteria
- **Retrospectives**: Continuous improvement focus
- **Code Reviews**: Constructive feedback and knowledge sharing

### **Documentation Updates**
- **Real-time**: Update docs with code changes
- **Weekly Reviews**: Check for outdated information
- **Version Control**: Track documentation changes
- **Team Notifications**: Alert on major doc updates

---

**Follow these standards to ensure consistent, high-quality development across all SmartPrints teams!** 🚀

*Last Updated: September 28, 2025*
