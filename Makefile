# SmartPrints - Production Build System

.PHONY: help install setup-dev up down test lint clean deploy-prod

# Default target
help:
	@echo "SmartPrints - Production Build System"
	@echo ""
	@echo "Available targets:"
	@echo "  install      - Install all dependencies"
	@echo "  setup-dev    - Set up development environment"
	@echo "  up          - Start all services locally"
	@echo "  down        - Stop all services"
	@echo "  test        - Run all tests"
	@echo "  lint        - Run linting and formatting"
	@echo "  clean       - Clean build artifacts"
	@echo "  deploy-prod - Deploy to production"

# Install dependencies
install:
	@echo "Installing dependencies..."
	python -m pip install --upgrade pip
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	cd frontend && npm install
	cd infrastructure && helm repo add temporalio https://charts.temporal.io

# Set up development environment
setup-dev:
	@echo "Setting up development environment..."
	cp .env.example .env
	docker-compose -f docker-compose.dev.yml up -d postgres redis
	sleep 5
	python scripts/setup_db.py
	@echo "Development environment ready!"

# Start all services
up:
	@echo "Starting all services..."
	docker-compose up -d
	cd frontend && npm run dev &

# Stop all services
down:
	@echo "Stopping all services..."
	docker-compose down
	pkill -f "npm run dev"

# Run tests
test:
	@echo "Running tests..."
	python -m pytest tests/ -v --cov=services --cov-report=html
	cd frontend && npm test

# Run linting
lint:
	@echo "Running linting..."
	black services/ tests/
	isort services/ tests/
	flake8 services/ tests/
	mypy services/
	cd frontend && npm run lint

# Clean build artifacts
clean:
	@echo "Cleaning build artifacts..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .coverage htmlcov/ .pytest_cache/
	cd frontend && rm -rf .next/ node_modules/.cache/

# Deploy to production
deploy-prod:
	@echo "Deploying to production..."
	cd infrastructure && \
	kubectl apply -f namespace.yaml && \
	kubectl apply -f configmaps/ && \
	kubectl apply -f secrets/ && \
	kubectl apply -f services/ && \
	kubectl apply -f deployments/ && \
	kubectl apply -f ingress/
