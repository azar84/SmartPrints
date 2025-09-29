# Getting Started with SmartPrints
**Quick Setup Guide for New Developers**

## 🚀 **QUICK START (5 MINUTES)**

### **1. Prerequisites**
```bash
# Required
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Git
```

### **2. Environment Setup**
```bash
# Clone and setup
git clone <repository-url>
cd SmartPrints

# Install dependencies
make install

# Setup development environment
make setup-dev

# Start all services
make up
```

### **3. Verify Services**
- **Frontend**: http://localhost:3000
- **API Gateway**: http://localhost:8000
- **A1-Zoning Agent**: http://localhost:8001
- **Health Check**: `curl http://localhost:8000/health`

---

## 🏗️ **ARCHITECTURE OVERVIEW**

```
Frontend (3000) ↔ API Gateway (8000) ↔ A1-Zoning Agent (8001)
                           ↓
                  Database + Redis + Storage
```

### **Core Services**
- **Frontend**: Next.js with CAD viewer
- **API Gateway**: FastAPI with routing
- **A1-Zoning**: Production-ready agent (92% test coverage)
- **Database**: PostgreSQL (port 5433)
- **Cache**: Redis (port 6380)
- **Storage**: MinIO (port 9000)

---

## 👥 **TEAM STRUCTURE & ROLES**

### **Frontend Team**
- **Focus**: React/Next.js, CAD visualization, HITL interfaces
- **Current Status**: 87.5% sprint completion
- **Key Technologies**: Three.js, Tailwind CSS, React Query

### **Backend Team**  
- **Focus**: Agent development, API services, data processing
- **Current Status**: 50% sprint completion
- **Key Technologies**: FastAPI, Pydantic, OR-Tools

### **DevOps Team**
- **Focus**: Infrastructure, deployment, monitoring
- **Current Status**: 37.5% sprint completion  
- **Key Technologies**: Docker, Kubernetes, Prometheus

### **QA Team**
- **Focus**: Testing, validation, quality assurance
- **Current Status**: 67% sprint completion
- **Key Technologies**: pytest, Locust, automated testing

---

## 💻 **DEVELOPMENT WORKFLOW**

### **Daily Workflow**
```bash
# 1. Pull latest changes
git pull origin main

# 2. Check service health
make health

# 3. Run tests
make test

# 4. Start development
make up
```

### **Making Changes**
```bash
# 1. Create feature branch
git checkout -b feature/your-feature

# 2. Make changes and test
make test

# 3. Commit and push
git commit -m "feat: your description"
git push origin feature/your-feature

# 4. Create pull request
```

### **Code Quality**
```bash
# Format and lint
make lint

# Type checking
make type-check

# Full validation
make validate
```

---

## 🔧 **COMMON TASKS**

### **Backend Development**
```bash
# Test specific agent
pytest tests/agents/a1_zoning/ -v

# Run A1-Zoning service
cd services/agents/a1_zoning && python main.py

# Check agent health
curl http://localhost:8001/health
```

### **Frontend Development**
```bash
# Start frontend dev server
cd frontend && npm run dev

# Run frontend tests
cd frontend && npm test

# Build for production
cd frontend && npm run build
```

### **DevOps Tasks**
```bash
# View service logs
docker-compose logs -f api-gateway

# Restart services
make down && make up

# Check resource usage
docker stats
```

---

## 🐛 **COMMON ISSUES & SOLUTIONS**

### **Services Won't Start**
```bash
# Check port conflicts
lsof -i :3000 -i :8000 -i :8001

# Reset environment
make clean && make setup-dev
```

### **Database Connection Issues**
```bash
# Check database status
docker-compose ps postgres

# Reset database
docker-compose down -v
make setup-dev
```

### **Permission Issues**
```bash
# Fix Docker permissions
sudo chmod 666 /var/run/docker.sock

# Reset file permissions
sudo chown -R $USER:$USER .
```

---

## 📚 **NEXT STEPS**

### **For New Team Members**
1. **Read**: [TEAM_HANDBOOK.md](./TEAM_HANDBOOK.md) for detailed standards
2. **Review**: [task.md](./task.md) for current sprint assignments  
3. **Understand**: [ARCHITECTURE.md](./ARCHITECTURE.md) for system design

### **For API Integration**
1. **Reference**: [API_SPECIFICATION.md](./API_SPECIFICATION.md)
2. **Test**: Use Postman or curl with examples
3. **Debug**: Check logs and health endpoints

### **For Testing**
1. **Follow**: [TESTING_GUIDE.md](./TESTING_GUIDE.md)
2. **Run**: Complete test suite with `make test`
3. **Monitor**: KPIs and performance metrics

---

## 🆘 **GETTING HELP**

### **Team Contacts**
- **Frontend Issues**: Frontend Team Lead
- **Backend Issues**: Backend Team Lead  
- **Infrastructure Issues**: DevOps Team Lead
- **Testing Issues**: QA Team Lead

### **Resources**
- **Slack**: #smartprints-dev
- **Issues**: GitHub Issues
- **Docs**: This documentation directory

---

**Welcome to the SmartPrints team! 🚀**

*Last Updated: September 28, 2025*
