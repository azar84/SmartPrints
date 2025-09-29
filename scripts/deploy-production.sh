#!/bin/bash

# SmartPrints Production Deployment Script
# Deploys A1-Zoning Agent to production Kubernetes cluster

set -e

echo "🚀 Starting SmartPrints Production Deployment"
echo "=============================================="

# Configuration
NAMESPACE="smartprints"
AGENT_NAME="a1-zoning-agent"
IMAGE_TAG="${IMAGE_TAG:-latest}"
REGISTRY="${REGISTRY:-smartprints}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if kubectl is installed
    if ! command -v kubectl &> /dev/null; then
        print_error "kubectl is not installed. Please install kubectl first."
        exit 1
    fi
    
    # Check if kubectl can connect to cluster
    if ! kubectl cluster-info &> /dev/null; then
        print_error "Cannot connect to Kubernetes cluster. Please check your kubeconfig."
        exit 1
    fi
    
    # Check if docker is running (for image building)
    if ! docker info &> /dev/null; then
        print_warning "Docker is not running. Skipping image build."
    fi
    
    print_status "Prerequisites check completed ✅"
}

# Create namespace if it doesn't exist
create_namespace() {
    print_status "Creating namespace: $NAMESPACE"
    
    if kubectl get namespace $NAMESPACE &> /dev/null; then
        print_status "Namespace $NAMESPACE already exists"
    else
        kubectl create namespace $NAMESPACE
        print_status "Namespace $NAMESPACE created ✅"
    fi
}

# Build and push Docker image
build_and_push_image() {
    print_status "Building Docker image for A1-Zoning Agent..."
    
    # Build the image
    docker build -f infrastructure/docker/agent.Dockerfile \
        -t $REGISTRY/$AGENT_NAME:$IMAGE_TAG \
        -t $REGISTRY/$AGENT_NAME:latest \
        .
    
    print_status "Docker image built successfully ✅"
    
    # Push to registry (if registry is configured)
    if [[ "$REGISTRY" != "smartprints" ]]; then
        print_status "Pushing image to registry: $REGISTRY"
        docker push $REGISTRY/$AGENT_NAME:$IMAGE_TAG
        docker push $REGISTRY/$AGENT_NAME:latest
        print_status "Image pushed to registry ✅"
    else
        print_warning "Using local registry. Make sure your cluster can access the image."
    fi
}

# Deploy Kubernetes resources
deploy_k8s_resources() {
    print_status "Deploying Kubernetes resources..."
    
    # Apply RBAC
    kubectl apply -f infrastructure/kubernetes/rbac/smartprints-rbac.yaml
    
    # Apply secrets
    kubectl apply -f infrastructure/kubernetes/secrets/smartprints-secrets.yaml
    
    # Apply configmaps
    kubectl apply -f infrastructure/kubernetes/configmaps/smartprints-config.yaml
    
    # Apply A1-Zoning deployment
    kubectl apply -f infrastructure/kubernetes/deployments/a1-zoning.yaml
    
    print_status "Kubernetes resources deployed ✅"
}

# Wait for deployment to be ready
wait_for_deployment() {
    print_status "Waiting for A1-Zoning Agent deployment to be ready..."
    
    kubectl wait --for=condition=available \
        --timeout=300s \
        deployment/$AGENT_NAME \
        -n $NAMESPACE
    
    print_status "A1-Zoning Agent deployment is ready ✅"
}

# Verify deployment
verify_deployment() {
    print_status "Verifying deployment..."
    
    # Check pod status
    kubectl get pods -n $NAMESPACE -l app=$AGENT_NAME
    
    # Check service
    kubectl get service -n $NAMESPACE -l app=$AGENT_NAME
    
    # Check HPA
    kubectl get hpa -n $NAMESPACE -l app=$AGENT_NAME
    
    # Test health endpoint
    POD_NAME=$(kubectl get pods -n $NAMESPACE -l app=$AGENT_NAME -o jsonpath='{.items[0].metadata.name}')
    if kubectl exec -n $NAMESPACE $POD_NAME -- curl -f http://localhost:8001/health; then
        print_status "Health check passed ✅"
    else
        print_warning "Health check failed. Check pod logs."
    fi
    
    print_status "Deployment verification completed ✅"
}

# Show deployment status
show_status() {
    print_status "Deployment Status Summary:"
    echo "================================"
    
    echo "Namespace: $NAMESPACE"
    echo "Agent: $AGENT_NAME"
    echo "Image: $REGISTRY/$AGENT_NAME:$IMAGE_TAG"
    echo ""
    
    echo "Pods:"
    kubectl get pods -n $NAMESPACE -l app=$AGENT_NAME
    echo ""
    
    echo "Services:"
    kubectl get services -n $NAMESPACE -l app=$AGENT_NAME
    echo ""
    
    echo "HPA:"
    kubectl get hpa -n $NAMESPACE -l app=$AGENT_NAME
    echo ""
    
    print_status "A1-Zoning Agent is now running in production! 🎉"
}

# Main deployment function
main() {
    echo "Starting A1-Zoning Agent Production Deployment"
    echo "=============================================="
    echo "Namespace: $NAMESPACE"
    echo "Agent: $AGENT_NAME"
    echo "Image: $REGISTRY/$AGENT_NAME:$IMAGE_TAG"
    echo ""
    
    check_prerequisites
    create_namespace
    build_and_push_image
    deploy_k8s_resources
    wait_for_deployment
    verify_deployment
    show_status
    
    print_status "Production deployment completed successfully! 🚀"
}

# Run main function
main "$@"
