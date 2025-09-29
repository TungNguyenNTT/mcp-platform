#!/bin/bash

# Product Intelligence MCP Server Deployment Script
# This script handles deployment to different environments

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="development"
NAMESPACE="default"
DRY_RUN=false
FORCE=false
SKIP_BUILD=false
SKIP_TESTS=false

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to show usage
usage() {
    cat << EOF
Usage: $0 [OPTIONS]

Deploy Product Intelligence MCP Server to Kubernetes

OPTIONS:
    -e, --environment ENV    Target environment (development|staging|production)
    -n, --namespace NS       Kubernetes namespace (default: default)
    -d, --dry-run           Show what would be deployed without applying
    -f, --force             Force deployment even if validation fails
    --skip-build            Skip Docker image build
    --skip-tests            Skip running tests before deployment
    -h, --help              Show this help message

EXAMPLES:
    $0 --environment development
    $0 --environment production --namespace prod --dry-run
    $0 --environment staging --force
EOF
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -e|--environment)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -n|--namespace)
            NAMESPACE="$2"
            shift 2
            ;;
        -d|--dry-run)
            DRY_RUN=true
            shift
            ;;
        -f|--force)
            FORCE=true
            shift
            ;;
        --skip-build)
            SKIP_BUILD=true
            shift
            ;;
        --skip-tests)
            SKIP_TESTS=true
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            usage
            exit 1
            ;;
    esac
done

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(development|staging|production)$ ]]; then
    print_error "Invalid environment: $ENVIRONMENT"
    print_error "Must be one of: development, staging, production"
    exit 1
fi

print_info "Starting deployment to $ENVIRONMENT environment in namespace $NAMESPACE"

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    print_error "kubectl is not installed or not in PATH"
    exit 1
fi

# Check if we can connect to Kubernetes
if ! kubectl cluster-info &> /dev/null; then
    print_error "Cannot connect to Kubernetes cluster"
    exit 1
fi

# Create namespace if it doesn't exist
if ! kubectl get namespace "$NAMESPACE" &> /dev/null; then
    print_info "Creating namespace: $NAMESPACE"
    if [ "$DRY_RUN" = false ]; then
        kubectl create namespace "$NAMESPACE"
        print_success "Namespace $NAMESPACE created"
    else
        print_info "Would create namespace: $NAMESPACE"
    fi
fi

# Run tests if not skipped
if [ "$SKIP_TESTS" = false ]; then
    print_info "Running tests..."
    if [ "$DRY_RUN" = false ]; then
        if ! python -m pytest test/ -v; then
            if [ "$FORCE" = false ]; then
                print_error "Tests failed. Use --force to deploy anyway."
                exit 1
            else
                print_warning "Tests failed but continuing due to --force flag"
            fi
        else
            print_success "All tests passed"
        fi
    else
        print_info "Would run tests"
    fi
fi

# Build Docker image if not skipped
if [ "$SKIP_BUILD" = false ]; then
    print_info "Building Docker image..."
    if [ "$DRY_RUN" = false ]; then
        docker build -t product-intelligence-mcp:latest .
        print_success "Docker image built successfully"
    else
        print_info "Would build Docker image"
    fi
fi

# Apply Kubernetes manifests
print_info "Applying Kubernetes manifests..."

# Set kubectl context
KUBECTL_CMD="kubectl apply -f k8s/ -n $NAMESPACE"

if [ "$DRY_RUN" = true ]; then
    KUBECTL_CMD="kubectl apply -f k8s/ -n $NAMESPACE --dry-run=client"
fi

# Apply manifests in order
manifests=(
    "rbac.yaml"
    "configmap.yaml"
    "secrets.yaml"
    "feature-flags.yaml"
    "network-policy.yaml"
    "deployment.yaml"
    "vpa.yaml"
    "pdb.yaml"
    "ingress.yaml"
)

for manifest in "${manifests[@]}"; do
    if [ -f "k8s/$manifest" ]; then
        print_info "Applying $manifest..."
        if [ "$DRY_RUN" = false ]; then
            if kubectl apply -f "k8s/$manifest" -n "$NAMESPACE"; then
                print_success "$manifest applied successfully"
            else
                print_error "Failed to apply $manifest"
                exit 1
            fi
        else
            print_info "Would apply $manifest"
        fi
    else
        print_warning "Manifest $manifest not found, skipping"
    fi
done

# Wait for deployment to be ready
if [ "$DRY_RUN" = false ]; then
    print_info "Waiting for deployment to be ready..."
    if kubectl wait --for=condition=available --timeout=300s deployment/product-intelligence-server -n "$NAMESPACE"; then
        print_success "Deployment is ready"
    else
        print_error "Deployment failed to become ready"
        print_info "Checking pod status..."
        kubectl get pods -n "$NAMESPACE" -l app=product-intelligence-server
        exit 1
    fi
else
    print_info "Would wait for deployment to be ready"
fi

# Show deployment status
print_info "Deployment status:"
kubectl get pods -n "$NAMESPACE" -l app=product-intelligence-server

# Show service information
print_info "Service information:"
kubectl get service -n "$NAMESPACE" -l app=product-intelligence-server

# Show ingress information
print_info "Ingress information:"
kubectl get ingress -n "$NAMESPACE" -l app=product-intelligence-server

print_success "Deployment completed successfully!"

# Show useful commands
print_info "Useful commands:"
echo "  View logs: kubectl logs -f deployment/product-intelligence-server -n $NAMESPACE"
echo "  Port forward: kubectl port-forward service/product-intelligence-service 8000:8000 -n $NAMESPACE"
echo "  Check status: kubectl get all -l app=product-intelligence-server -n $NAMESPACE"
echo "  Delete deployment: kubectl delete -f k8s/ -n $NAMESPACE"
