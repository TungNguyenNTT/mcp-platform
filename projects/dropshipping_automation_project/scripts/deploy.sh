#!/bin/bash

# Dropshipping Automation Server Deployment Script
# This script deploys the dropshipping automation server to Kubernetes

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="dropshipping-automation"
APP_NAME="dropshipping-automation-server"
IMAGE_TAG="${IMAGE_TAG:-latest}"
ENVIRONMENT="${ENVIRONMENT:-production}"

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check if kubectl is installed
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not installed or not in PATH"
        exit 1
    fi
    
    # Check if kustomize is installed
    if ! command -v kustomize &> /dev/null; then
        log_warning "kustomize is not installed, using kubectl kustomize"
    fi
    
    # Check kubectl connection
    if ! kubectl cluster-info &> /dev/null; then
        log_error "Cannot connect to Kubernetes cluster"
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

build_image() {
    log_info "Building Docker image..."
    
    # Build the Docker image
    docker build -t ${APP_NAME}:${IMAGE_TAG} .
    
    if [ $? -eq 0 ]; then
        log_success "Docker image built successfully"
    else
        log_error "Failed to build Docker image"
        exit 1
    fi
}

push_image() {
    if [ "${PUSH_IMAGE}" = "true" ]; then
        log_info "Pushing Docker image to registry..."
        
        # Tag image for registry
        docker tag ${APP_NAME}:${IMAGE_TAG} ${REGISTRY}/${APP_NAME}:${IMAGE_TAG}
        
        # Push image
        docker push ${REGISTRY}/${APP_NAME}:${IMAGE_TAG}
        
        if [ $? -eq 0 ]; then
            log_success "Docker image pushed successfully"
        else
            log_error "Failed to push Docker image"
            exit 1
        fi
    else
        log_info "Skipping image push (PUSH_IMAGE not set to true)"
    fi
}

deploy_to_kubernetes() {
    log_info "Deploying to Kubernetes..."
    
    # Create namespace if it doesn't exist
    kubectl create namespace ${NAMESPACE} --dry-run=client -o yaml | kubectl apply -f -
    
    # Apply Kubernetes manifests
    if command -v kustomize &> /dev/null; then
        kustomize build k8s/ | kubectl apply -f -
    else
        kubectl apply -k k8s/
    fi
    
    if [ $? -eq 0 ]; then
        log_success "Kubernetes deployment applied successfully"
    else
        log_error "Failed to apply Kubernetes deployment"
        exit 1
    fi
}

wait_for_deployment() {
    log_info "Waiting for deployment to be ready..."
    
    # Wait for deployment to be ready
    kubectl wait --for=condition=available --timeout=300s deployment/${APP_NAME} -n ${NAMESPACE}
    
    if [ $? -eq 0 ]; then
        log_success "Deployment is ready"
    else
        log_error "Deployment failed to become ready"
        exit 1
    fi
}

verify_deployment() {
    log_info "Verifying deployment..."
    
    # Check pod status
    kubectl get pods -n ${NAMESPACE} -l app=${APP_NAME}
    
    # Check service status
    kubectl get services -n ${NAMESPACE} -l app=${APP_NAME}
    
    # Check ingress status
    kubectl get ingress -n ${NAMESPACE}
    
    # Test health endpoint
    log_info "Testing health endpoint..."
    POD_NAME=$(kubectl get pods -n ${NAMESPACE} -l app=${APP_NAME} -o jsonpath='{.items[0].metadata.name}')
    kubectl exec -n ${NAMESPACE} ${POD_NAME} -- curl -f http://localhost:8000/health
    
    if [ $? -eq 0 ]; then
        log_success "Health check passed"
    else
        log_warning "Health check failed"
    fi
}

show_deployment_info() {
    log_info "Deployment Information:"
    echo "  Namespace: ${NAMESPACE}"
    echo "  App Name: ${APP_NAME}"
    echo "  Image Tag: ${IMAGE_TAG}"
    echo "  Environment: ${ENVIRONMENT}"
    echo ""
    
    log_info "Useful Commands:"
    echo "  View pods: kubectl get pods -n ${NAMESPACE}"
    echo "  View logs: kubectl logs -n ${NAMESPACE} -l app=${APP_NAME}"
    echo "  Port forward: kubectl port-forward -n ${NAMESPACE} service/${APP_NAME}-service 8000:8000"
    echo "  Delete deployment: kubectl delete -k k8s/"
}

cleanup() {
    if [ "${CLEANUP}" = "true" ]; then
        log_info "Cleaning up deployment..."
        kubectl delete -k k8s/
        log_success "Cleanup completed"
    fi
}

# Main execution
main() {
    log_info "Starting Dropshipping Automation Server deployment..."
    log_info "Environment: ${ENVIRONMENT}"
    log_info "Image Tag: ${IMAGE_TAG}"
    
    check_prerequisites
    
    if [ "${SKIP_BUILD}" != "true" ]; then
        build_image
        push_image
    else
        log_info "Skipping image build (SKIP_BUILD=true)"
    fi
    
    deploy_to_kubernetes
    wait_for_deployment
    verify_deployment
    show_deployment_info
    
    log_success "Deployment completed successfully!"
}

# Handle script arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-build)
            SKIP_BUILD="true"
            shift
            ;;
        --push-image)
            PUSH_IMAGE="true"
            shift
            ;;
        --registry)
            REGISTRY="$2"
            shift 2
            ;;
        --image-tag)
            IMAGE_TAG="$2"
            shift 2
            ;;
        --environment)
            ENVIRONMENT="$2"
            shift 2
            ;;
        --cleanup)
            CLEANUP="true"
            shift
            ;;
        --help)
            echo "Usage: $0 [OPTIONS]"
            echo "Options:"
            echo "  --skip-build      Skip Docker image build"
            echo "  --push-image      Push image to registry"
            echo "  --registry        Docker registry URL"
            echo "  --image-tag       Docker image tag (default: latest)"
            echo "  --environment     Deployment environment (default: production)"
            echo "  --cleanup         Clean up deployment after completion"
            echo "  --help            Show this help message"
            exit 0
            ;;
        *)
            log_error "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Run main function
main
