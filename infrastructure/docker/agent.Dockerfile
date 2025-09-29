# SmartPrints Agent Service Dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    libgeos-dev \
    libspatialindex-dev \
    libgdal-dev \
    gdal-bin \
    libproj-dev \
    libffi-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY services/agents/ ./services/agents/
COPY services/shared/ ./services/shared/
COPY schemas/ ./schemas/

# Create non-root user
RUN groupadd -r smartprints && useradd -r -g smartprints smartprints
RUN chown -R smartprints:smartprints /app
USER smartprints

# Expose port (agents run on different ports)
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Run the agent service
ARG AGENT_NAME
ENV AGENT_NAME=${AGENT_NAME}
CMD ["bash", "-c", "python -m services.agents.${AGENT_NAME//-/_}.main"]
