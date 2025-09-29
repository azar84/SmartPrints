# A1-Zoning Agent

The A1-Zoning Agent is the first agent in the SmartPrints multi-agent workflow system, responsible for analyzing zoning constraints and generating buildable envelopes for architectural projects.

## Overview

The A1-Zoning Agent performs comprehensive zoning analysis including:
- Document parsing (survey PDFs, zoning PDFs, topographic DWG files)
- Zoning classification analysis
- Constraint calculation (setbacks, parking, coverage, height limits)
- Buildable envelope generation
- Validation and quality assurance

## Architecture

The agent follows the SmartPrints agent pattern with four core components:

### 1. Planner (`planner.py`)
LLM-powered component that determines the optimal strategy for:
- Document parsing approach
- Zoning analysis methodology
- Constraint calculation methods
- Envelope generation strategy

### 2. Solver (`solver.py`)
Deterministic component that performs the actual calculations:
- Document parsing and data extraction
- Zoning classification analysis
- Constraint calculation using geometric algorithms
- Buildable envelope generation using Shapely

### 3. Validator (`validator.py`)
Rules-based component that ensures compliance:
- Lot information validation
- Zoning classification validation
- Setback requirements validation
- Parking requirements validation
- Buildable envelope validation
- Coverage and height limits validation

### 4. Service (`service.py`)
Orchestrates the complete workflow and manages state.

## API Endpoints

The agent exposes a FastAPI service with the following endpoints:

- `GET /health` - Health check
- `POST /analyze` - Perform zoning analysis
- `GET /workflow/{request_id}` - Get workflow status
- `POST /workflow/{request_id}/cancel` - Cancel workflow
- `GET /config` - Get agent configuration
- `GET /metrics` - Get performance metrics

## Usage

### Direct Service Usage

```python
from services.agents.a1-zoning.service import ZoningAgentService
from services.agents.a1-zoning.models import ZoningRequest

# Create service
service = ZoningAgentService()

# Create request
request = ZoningRequest(
    project_id=uuid4(),
    address="123 Main St, Anytown, USA",
    municipality="Anytown Planning Department",
    survey_pdf_url="https://example.com/survey.pdf",
    lot_area=1200.0,
    lot_frontage=30.0,
    lot_depth=40.0
)

# Perform analysis
result = await service.analyze_zoning(request)
```

### API Usage

```python
import httpx

# Start analysis
async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8001/analyze",
        json={
            "project_id": str(uuid4()),
            "address": "123 Main St, Anytown, USA",
            "municipality": "Anytown Planning Department",
            "lot_area": 1200.0,
            "lot_frontage": 30.0,
            "lot_depth": 40.0
        }
    )
    
    result = response.json()
```

## Configuration

The agent can be configured using the `ZoningConfiguration` class:

```python
from services.agents.a1-zoning.models import ZoningConfiguration

config = ZoningConfiguration(
    max_processing_time=300,  # seconds
    min_confidence_threshold=0.7,
    enable_ai_analysis=True,
    enable_manual_override=True,
    cache_ttl_hours=24,
    max_cache_size=1000
)
```

## Input Documents

The agent supports parsing various document types:

- **Survey PDF**: Property boundaries, lot dimensions, easements
- **Zoning PDF**: Zoning classification, setback requirements, parking requirements
- **Topographic DWG**: Elevation data, slope analysis, drainage

## Output

The agent returns a `ZoningResponse` containing:

- **SiteConstraints**: Complete zoning analysis results
- **BuildableEnvelopes**: Calculated buildable areas
- **SetbackRequirements**: Required setbacks by type
- **ParkingRequirements**: Parking space requirements
- **ValidationResults**: Compliance validation results
- **ConfidenceScore**: Analysis confidence (0-1)
- **Warnings**: Analysis warnings
- **Recommendations**: Optimization recommendations

## Error Handling

The agent includes comprehensive error handling:

- Document parsing failures with fallback strategies
- Invalid input validation with clear error messages
- Workflow state management with cleanup
- Retry policies for transient failures
- Graceful degradation for missing data

## Testing

Run the test suite:

```bash
pytest tests/test_a1_zoning.py -v
```

The test suite includes:
- Unit tests for each component
- Integration tests for the complete workflow
- API endpoint tests
- Error handling tests

## Example

See `examples/a1_zoning_example.py` for a complete usage example demonstrating both direct service usage and API usage.

## Dependencies

- FastAPI for API endpoints
- Shapely for geometric calculations
- OpenAI/Anthropic for LLM-powered planning
- Pydantic for data validation
- SQLAlchemy for database operations
- Redis for caching and state management

## Performance

Typical performance characteristics:
- Processing time: 30-60 seconds
- Confidence score: 0.7-0.95
- Success rate: >95%
- Memory usage: <500MB per request

## Monitoring

The agent provides comprehensive monitoring:
- Health check endpoint
- Performance metrics
- Error tracking
- Workflow state tracking
- Structured logging with OpenTelemetry
