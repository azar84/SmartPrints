# SmartPrints System Architecture
**Multi-Agent Architectural Automation Platform**

## 🏗️ **HIGH-LEVEL ARCHITECTURE**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API Gateway   │    │   Agent Services│
│   (Next.js)     │◄──►│   (FastAPI)     │◄──►│   (A1-A12)      │
│   Port: 3000    │    │   Port: 8000    │    │   Ports: 8001+  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Orchestration │    │   Data Layer    │
                       │   (Temporal)    │    │   (PostgreSQL,  │
                       │   Port: 7233    │    │    Redis, S3)   │
                       └─────────────────┘    └─────────────────┘
```

## 🔄 **AGENT WORKFLOW PIPELINE**

```
Input (Address + Survey)
    ↓
A1 (Zoning) → SiteConstraints
    ↓
A2 (Site Layout) → SitePlan
    ↓
A3 (Floor Plans) → PlanSolution
    ↓
[HITL Gate - User Approval]
    ↓
A4 (Openings) + A5 (Kitchen) → Specialized Packages
    ↓
A6-A8 (Baths/Stairs/MEP) → A9 (Structure) → A10 (Elevations)
    ↓
A11 (QA) → [HITL Gate] → A12 (Sheet Set) → Final Deliverables
```

---

## 🧩 **CORE COMPONENTS**

### **Frontend Layer**
- **Technology**: Next.js 14, React 18, TypeScript
- **Features**: CAD viewer (Three.js), HITL interfaces, real-time updates
- **Styling**: Tailwind CSS with brand compliance
- **State**: React Query for server state, React Context for local state

### **API Gateway**
- **Technology**: FastAPI with async/await
- **Responsibilities**: Request routing, authentication, rate limiting
- **Features**: OpenAPI docs, WebSocket support, error handling
- **Communication**: REST APIs + WebSocket for real-time updates

### **Agent Services (A1-A12)**
Each agent follows the **4-component architecture**:

```
┌─────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│  Planner    │→  │   Solver    │→  │  Validator  │→  │   Service   │
│   (LLM)     │   │ (Algorithm) │   │   (Rules)   │   │    (API)    │
└─────────────┘   └─────────────┘   └─────────────┘   └─────────────┘
```

### **Data Layer**
- **PostgreSQL**: Project data, versioned artifacts, user information
- **Redis**: Caching, session management, task queuing  
- **MinIO/S3**: File storage for CAD files, PDFs, large artifacts
- **Qdrant**: Vector storage for AI/ML knowledge retrieval

### **Orchestration**
- **Temporal**: Durable workflows, HITL checkpoint management
- **Features**: Retry policies, error handling, state persistence
- **Workflows**: Agent pipeline orchestration, compensation patterns

---

## 🔌 **COMMUNICATION PATTERNS**

### **Frontend ↔ API Gateway**
```typescript
// REST API
POST /projects         // Create project
GET  /projects/{id}    // Get project details
POST /agents/analyze   // Start agent analysis

// WebSocket (Real-time)
ws://localhost:8000/ws/project/{id}
- workflow.progress
- workflow.completed  
- agent.started
- agent.completed
```

### **API Gateway ↔ Agents**
```python
# Standard Agent Interface
POST /analyze          # Main analysis endpoint
GET  /health          # Health check  
GET  /metrics         # Performance metrics
GET  /workflow/{id}/status  # Workflow status
```

### **Agent ↔ Agent (Data Contracts)**
```python
# Sequential Pipeline
A1: ZoningRequest → SiteConstraints
A2: SiteConstraints → SitePlan  
A3: SitePlan → PlanSolution
A4: PlanSolution → OpeningsPackage
# ... continues through A12
```

---

## 🗃️ **DATA SCHEMAS**

### **Base Schema Pattern**
```python
class ArtifactSchema(BaseModel):
    id: UUID
    agent_id: str
    project_id: UUID
    version: str
    created_at: datetime
    metadata: Dict[str, Any]
    validation_results: List[ValidationResult]
```

### **Key Data Contracts**
- **SiteConstraints**: Buildable envelopes, setbacks, zoning limits
- **PlanSolution**: Room layouts, circulation, dimensions
- **OpeningsPackage**: Doors and windows with code compliance
- **QAReport**: Validation results and compliance checking

---

## ⚡ **PERFORMANCE REQUIREMENTS**

### **Agent Performance**
- **Processing Time**: <2 seconds per agent
- **Memory Usage**: <512MB per agent
- **Throughput**: >100 requests/minute
- **Accuracy**: ≥95% for deterministic operations

### **System Performance**  
- **API Response Time**: <200ms (95th percentile)
- **Frontend Load Time**: <3s first contentful paint
- **System Availability**: 99.9% uptime
- **Database Queries**: <100ms average response

---

## 🔐 **SECURITY ARCHITECTURE**

### **Authentication & Authorization**
- **JWT Tokens**: Stateless authentication
- **Role-Based Access**: Admin, Architect, Viewer roles
- **API Keys**: Service-to-service communication

### **Data Protection**
- **Encryption**: AES-256 at rest, TLS 1.3 in transit
- **Input Validation**: Pydantic schemas with strict validation
- **Audit Logging**: All operations tracked with user context

### **Network Security**
- **API Gateway**: Single entry point with rate limiting
- **Service Isolation**: Docker networks and firewalls
- **Secrets Management**: Environment-based configuration

---

## 📈 **SCALING STRATEGY**

### **Horizontal Scaling**
- **Stateless Services**: All agents can scale independently
- **Database Sharding**: By project ID for large deployments  
- **Load Balancing**: Nginx/HAProxy for traffic distribution
- **CDN**: Static assets and file delivery

### **Performance Optimization**
- **Caching**: Multi-layer (Redis, CDN, browser)
- **Async Processing**: Non-blocking I/O operations
- **Connection Pooling**: Database and Redis connections
- **Background Jobs**: Long-running tasks via task queues

---

## 🏗️ **DEPLOYMENT ARCHITECTURE**

### **Development Environment**
```bash
# Docker Compose
- Frontend: localhost:3000
- API Gateway: localhost:8000  
- A1-Zoning: localhost:8001
- PostgreSQL: localhost:5433
- Redis: localhost:6380
- MinIO: localhost:9000
```

### **Production Environment**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Load          │    │   Kubernetes    │    │   Managed       │
│   Balancer      │◄──►│   Cluster       │◄──►│   Services      │
│   (ALB/GCP LB)  │    │   (EKS/GKE)     │    │   (RDS/Redis)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Infrastructure as Code**
- **Kubernetes**: Container orchestration and scaling
- **Terraform**: Infrastructure provisioning
- **Docker**: Container packaging and deployment
- **Helm**: Kubernetes package management

---

## 📊 **MONITORING & OBSERVABILITY**

### **Metrics Collection**
- **Application**: Request count, response time, error rate
- **Business**: Workflow completion, agent success rate
- **Infrastructure**: CPU, memory, disk, network usage

### **Logging Strategy**
- **Structured**: JSON format with correlation IDs
- **Centralized**: ELK stack or cloud logging
- **Retention**: 30 days dev, 90 days production

### **Alerting**
- **Critical**: Service down, high error rate, SLA violations
- **Warning**: High resource usage, slow response times
- **Monitoring**: Prometheus + Grafana + PagerDuty

---

## 🔮 **FUTURE ARCHITECTURE CONSIDERATIONS**

### **Technology Evolution**
- **WebAssembly**: CAD processing in browser
- **Edge Computing**: Reduce latency for complex calculations
- **GraphQL**: More efficient frontend data fetching
- **gRPC**: High-performance service communication

### **AI/ML Integration**
- **Model Serving**: TensorFlow Serving or MLflow
- **Vector Databases**: Enhanced Qdrant integration
- **Real-time Learning**: Continuous model improvement
- **Edge AI**: Local model inference capabilities

---

**This architecture provides a scalable, maintainable foundation for the SmartPrints platform while supporting rapid development and deployment of new agent services.**

*Last Updated: September 28, 2025*
