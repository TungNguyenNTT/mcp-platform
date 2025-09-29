#!/bin/bash

# Product Intelligence MCP Server Configuration Management Script
# This script manages environment-specific configurations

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
ACTION="apply"
DRY_RUN=false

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

Manage Product Intelligence MCP Server configuration

OPTIONS:
    -e, --environment ENV    Target environment (development|staging|production)
    -n, --namespace NS       Kubernetes namespace (default: default)
    -a, --action ACTION      Action to perform (apply|delete|validate|diff)
    -d, --dry-run           Show what would be done without applying
    -h, --help              Show this help message

EXAMPLES:
    $0 --environment development --action apply
    $0 --environment production --action validate --dry-run
    $0 --environment staging --action delete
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
        -a|--action)
            ACTION="$2"
            shift 2
            ;;
        -d|--dry-run)
            DRY_RUN=true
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

# Validate action
if [[ ! "$ACTION" =~ ^(apply|delete|validate|diff)$ ]]; then
    print_error "Invalid action: $ACTION"
    print_error "Must be one of: apply, delete, validate, diff"
    exit 1
fi

print_info "Managing configuration for $ENVIRONMENT environment in namespace $NAMESPACE"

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

# Function to apply configuration
apply_config() {
    print_info "Applying configuration for $ENVIRONMENT environment..."
    
    # Apply environment-specific configmap
    if [ -f "config/${ENVIRONMENT}.env" ]; then
        print_info "Creating ConfigMap from ${ENVIRONMENT}.env..."
        if [ "$DRY_RUN" = false ]; then
            kubectl create configmap product-intelligence-config \
                --from-env-file="config/${ENVIRONMENT}.env" \
                -n "$NAMESPACE" \
                --dry-run=client -o yaml | kubectl apply -f -
            print_success "ConfigMap created/updated"
        else
            print_info "Would create ConfigMap from ${ENVIRONMENT}.env"
        fi
    else
        print_warning "Environment file config/${ENVIRONMENT}.env not found"
    fi
    
    # Apply all k8s manifests
    manifests=(
        "rbac.yaml"
        "configmap.yaml"
        "secrets.yaml"
        "feature-flags.yaml"
        "service.yaml"
        "deployment.yaml"
        "hpa.yaml"
        "vpa.yaml"
        "pdb.yaml"
        "network-policy.yaml"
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
}

# Function to delete configuration
delete_config() {
    print_info "Deleting configuration for $ENVIRONMENT environment..."
    
    manifests=(
        "ingress.yaml"
        "network-policy.yaml"
        "pdb.yaml"
        "vpa.yaml"
        "hpa.yaml"
        "deployment.yaml"
        "service.yaml"
        "feature-flags.yaml"
        "secrets.yaml"
        "configmap.yaml"
        "rbac.yaml"
    )
    
    for manifest in "${manifests[@]}"; do
        if [ -f "k8s/$manifest" ]; then
            print_info "Deleting $manifest..."
            if [ "$DRY_RUN" = false ]; then
                if kubectl delete -f "k8s/$manifest" -n "$NAMESPACE" --ignore-not-found=true; then
                    print_success "$manifest deleted successfully"
                else
                    print_warning "Failed to delete $manifest (may not exist)"
                fi
            else
                print_info "Would delete $manifest"
            fi
        else
            print_warning "Manifest $manifest not found, skipping"
        fi
    done
    
    # Delete environment-specific configmap
    if [ "$DRY_RUN" = false ]; then
        if kubectl delete configmap product-intelligence-config -n "$NAMESPACE" --ignore-not-found=true; then
            print_success "Environment ConfigMap deleted"
        else
            print_warning "Environment ConfigMap not found"
        fi
    else
        print_info "Would delete environment ConfigMap"
    fi
}

# Function to validate configuration
validate_config() {
    print_info "Validating configuration for $ENVIRONMENT environment..."
    
    # Validate environment file
    if [ -f "config/${ENVIRONMENT}.env" ]; then
        print_info "Validating environment file: config/${ENVIRONMENT}.env"
        if [ "$DRY_RUN" = false ]; then
            # Check for required variables
            required_vars=("DATABASE_URL" "CLICKHOUSE_URL" "REDIS_URL" "JWT_SECRET_KEY")
            missing_vars=()
            
            for var in "${required_vars[@]}"; do
                if ! grep -q "^${var}=" "config/${ENVIRONMENT}.env"; then
                    missing_vars+=("$var")
                fi
            done
            
            if [ ${#missing_vars[@]} -eq 0 ]; then
                print_success "Environment file validation passed"
            else
                print_error "Missing required variables: ${missing_vars[*]}"
                exit 1
            fi
        else
            print_info "Would validate environment file"
        fi
    else
        print_error "Environment file config/${ENVIRONMENT}.env not found"
        exit 1
    fi
    
    # Validate Kubernetes manifests
    manifests=(
        "rbac.yaml"
        "configmap.yaml"
        "secrets.yaml"
        "feature-flags.yaml"
        "service.yaml"
        "deployment.yaml"
        "hpa.yaml"
        "vpa.yaml"
        "pdb.yaml"
        "network-policy.yaml"
        "ingress.yaml"
    )
    
    for manifest in "${manifests[@]}"; do
        if [ -f "k8s/$manifest" ]; then
            print_info "Validating $manifest..."
            if [ "$DRY_RUN" = false ]; then
                if kubectl apply -f "k8s/$manifest" -n "$NAMESPACE" --dry-run=client; then
                    print_success "$manifest validation passed"
                else
                    print_error "$manifest validation failed"
                    exit 1
                fi
            else
                print_info "Would validate $manifest"
            fi
        else
            print_warning "Manifest $manifest not found, skipping"
        fi
    done
    
    print_success "Configuration validation completed"
}

# Function to show configuration diff
show_diff() {
    print_info "Showing configuration diff for $ENVIRONMENT environment..."
    
    # Show diff for environment-specific configmap
    if [ -f "config/${ENVIRONMENT}.env" ]; then
        print_info "Environment ConfigMap diff:"
        if [ "$DRY_RUN" = false ]; then
            kubectl create configmap product-intelligence-config \
                --from-env-file="config/${ENVIRONMENT}.env" \
                -n "$NAMESPACE" \
                --dry-run=client -o yaml | kubectl diff -f - || true
        else
            print_info "Would show ConfigMap diff"
        fi
    fi
    
    # Show diff for all manifests
    manifests=(
        "rbac.yaml"
        "configmap.yaml"
        "secrets.yaml"
        "feature-flags.yaml"
        "service.yaml"
        "deployment.yaml"
        "hpa.yaml"
        "vpa.yaml"
        "pdb.yaml"
        "network-policy.yaml"
        "ingress.yaml"
    )
    
    for manifest in "${manifests[@]}"; do
        if [ -f "k8s/$manifest" ]; then
            print_info "Diff for $manifest:"
            if [ "$DRY_RUN" = false ]; then
                kubectl diff -f "k8s/$manifest" -n "$NAMESPACE" || true
            else
                print_info "Would show diff for $manifest"
            fi
        fi
    done
}

# Execute action
case $ACTION in
    apply)
        apply_config
        ;;
    delete)
        delete_config
        ;;
    validate)
        validate_config
        ;;
    diff)
        show_diff
        ;;
esac

print_success "Configuration management completed!"
