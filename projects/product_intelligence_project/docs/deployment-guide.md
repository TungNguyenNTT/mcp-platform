# Product Intelligence MCP Server Deployment Guide

## Overview

This guide covers deploying the Product Intelligence MCP Server using Docker and Kubernetes. The server is built on FastMCP 2.x with ASGI (Uvicorn) deployment and supports multiple environments.

## Prerequisites

### Required Software

- **Docker**: Version 20.10+ for containerization
- **Kubernetes**: Version 1.20+ for orchestration
- **kubectl**: Version 1.20+ for cluster management
- **Python**: Version 3.11+ for local development
- **uv**: Modern Python package manager

### Required Services

- **PostgreSQL**: Version 13+ for operational data
- **ClickHouse**: Version 22+ for analytics data
- **Redis**: Version 6+ for caching
- **Kubernetes Cluster**: With ingress controller

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd mcp-platform
uv sync
```

### 2. Configure Environment

```bash
# Copy environment template
cp projects/product_intelligence_project/config/development.env.example \
   projects/product_intelligence_project/config/development.env

# Edit configuration
nano projects/product_intelligence_project/config/development.env
```

### 3. Pre-Deployment Testing

Before deploying to any environment, ensure all tests pass:

```bash
# Run complete test suite
uv run python test/run_tests.py

# Verify test coverage
uv run python test/run_tests.py unit --coverage

# Run integration tests
uv run python test/run_tests.py integration

# Run performance tests
uv run python test/run_tests.py performance
```

For detailed testing procedures, see:
- [Comprehensive Testing Guide](../../../docs/testing/COMPREHENSIVE_TESTING_GUIDE.md)
- [Testing Standards](../../../docs/testing/COMPREHENSIVE_TESTING_STANDARDS.md)

### 4. Deploy to Kubernetes

```bash
cd projects/product_intelligence_project

# Deploy to development
./scripts/deploy.sh --environment development

# Deploy to production
./scripts/deploy.sh --environment production --namespace production
```

## Detailed Deployment

### Local Development

#### 1. Environment Setup

```bash
# Create virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv sync

# Set environment variables
export ENV_FILE=projects/product_intelligence_project/config/development.env
```

#### 2. Database Setup

```bash
# Start PostgreSQL
docker run -d \
  --name postgres-dev \
  -e POSTGRES_DB=product_intelligence \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  postgres:15

# Start ClickHouse
docker run -d \
  --name clickhouse-dev \
  -e CLICKHOUSE_DB=product_analytics \
  -p 8123:8123 \
  clickhouse/clickhouse-server:latest

# Start Redis
docker run -d \
  --name redis-dev \
  -p 6379:6379 \
  redis:7-alpine
```

#### 3. Run Application

```bash
# Run with Uvicorn
uv run uvicorn bases.mcp.product_intelligence.core:create_app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload

# Or run with Python
uv run python -m bases.mcp.product_intelligence.core
```

#### 4. Test Deployment

```bash
# Health check
curl http://localhost:8000/health

# MCP tools
curl -X POST http://localhost:8000/mcp/tools/get_product_details \
  -H "Content-Type: application/json" \
  -d '{"product_id": "test-123"}'
```

### Docker Deployment

#### 1. Build Image

```bash
cd projects/product_intelligence_project

# Build Docker image
docker build -t product-intelligence-mcp:latest .

# Tag for registry
docker tag product-intelligence-mcp:latest \
  your-registry.com/product-intelligence-mcp:v1.0.0
```

#### 2. Run Container

```bash
# Run with environment file
docker run -d \
  --name product-intelligence \
  --env-file config/development.env \
  -p 8000:8000 \
  product-intelligence-mcp:latest

# Run with environment variables
docker run -d \
  --name product-intelligence \
  -e DATABASE_URL="postgresql+asyncpg://user:password@host:5432/db" \
  -e CLICKHOUSE_URL="clickhouse://user:password@host:8123/db" \
  -e REDIS_URL="redis://host:6379/0" \
  -e JWT_SECRET_KEY="your-secret-key" \
  -p 8000:8000 \
  product-intelligence-mcp:latest
```

#### 3. Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  product-intelligence:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENV_FILE=config/development.env
    depends_on:
      - postgres
      - clickhouse
      - redis
    networks:
      - product-intelligence

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: product_intelligence
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - product-intelligence

  clickhouse:
    image: clickhouse/clickhouse-server:latest
    ports:
      - "8123:8123"
    volumes:
      - clickhouse_data:/var/lib/clickhouse
    networks:
      - product-intelligence

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - product-intelligence

volumes:
  postgres_data:
  clickhouse_data:
  redis_data:

networks:
  product-intelligence:
    driver: bridge
```

Run with Docker Compose:

```bash
docker-compose up -d
```

### Kubernetes Deployment

#### 1. Prerequisites

Ensure your Kubernetes cluster has:
- Ingress controller (nginx, traefik, etc.)
- Storage class for persistent volumes
- Resource quotas configured

#### 2. Deploy Infrastructure

```bash
# Create namespace
kubectl create namespace product-intelligence

# Deploy PostgreSQL
kubectl apply -f k8s/postgres.yaml -n product-intelligence

# Deploy ClickHouse
kubectl apply -f k8s/clickhouse.yaml -n product-intelligence

# Deploy Redis
kubectl apply -f k8s/redis.yaml -n product-intelligence
```

#### 3. Deploy Application

```bash
# Deploy configuration
kubectl apply -f k8s/configmap.yaml -n product-intelligence
kubectl apply -f k8s/secrets.yaml -n product-intelligence
kubectl apply -f k8s/feature-flags.yaml -n product-intelligence

# Deploy RBAC
kubectl apply -f k8s/rbac.yaml -n product-intelligence

# Deploy application
kubectl apply -f k8s/deployment.yaml -n product-intelligence
kubectl apply -f k8s/service.yaml -n product-intelligence

# Deploy autoscaling
kubectl apply -f k8s/hpa.yaml -n product-intelligence
kubectl apply -f k8s/vpa.yaml -n product-intelligence

# Deploy networking
kubectl apply -f k8s/network-policy.yaml -n product-intelligence
kubectl apply -f k8s/ingress.yaml -n product-intelligence
```

#### 4. Verify Deployment

```bash
# Check pods
kubectl get pods -n product-intelligence

# Check services
kubectl get services -n product-intelligence

# Check ingress
kubectl get ingress -n product-intelligence

# Check logs
kubectl logs -f deployment/product-intelligence-server -n product-intelligence
```

## Environment-Specific Deployment

### Development Environment

```bash
# Deploy with development configuration
./scripts/deploy.sh --environment development --namespace dev

# Port forward for local access
kubectl port-forward service/product-intelligence-service 8000:8000 -n dev
```

### Staging Environment

```bash
# Deploy with staging configuration
./scripts/deploy.sh --environment staging --namespace staging

# Run smoke tests
./scripts/test-deployment.sh --environment staging
```

### Production Environment

```bash
# Deploy with production configuration
./scripts/deploy.sh --environment production --namespace production

# Verify deployment
kubectl get all -n production
kubectl get ingress -n production
```

## Configuration Management

### Environment Variables

Each environment has its own configuration file:

- `config/development.env` - Development settings
- `config/staging.env` - Staging settings
- `config/production.env` - Production settings

### Kubernetes ConfigMaps

```bash
# Create ConfigMap from environment file
kubectl create configmap product-intelligence-config \
  --from-env-file=config/production.env \
  -n production

# Update ConfigMap
kubectl patch configmap product-intelligence-config \
  --patch '{"data":{"LOG_LEVEL":"INFO"}}' \
  -n production

# Restart deployment to apply changes
kubectl rollout restart deployment/product-intelligence-server -n production
```

### Secrets Management

```bash
# Create secret
kubectl create secret generic product-intelligence-secrets \
  --from-literal=JWT_SECRET_KEY="your-secret-key" \
  --from-literal=DATABASE_PASSWORD="password" \
  -n production

# Update secret
kubectl patch secret product-intelligence-secrets \
  --patch '{"data":{"JWT_SECRET_KEY":"'$(echo -n "new-secret-key" | base64)'"}}' \
  -n production
```

## Monitoring and Observability

### Health Checks

```bash
# Basic health check
curl https://product-intelligence.example.com/health

# Detailed health status
curl https://product-intelligence.example.com/health/ready
curl https://product-intelligence.example.com/health/live
```

### Metrics

```bash
# Prometheus metrics
curl https://product-intelligence.example.com/metrics

# Application metrics
kubectl port-forward service/product-intelligence-service 9090:9090 -n production
curl http://localhost:9090/metrics
```

### Logging

```bash
# View application logs
kubectl logs -f deployment/product-intelligence-server -n production

# View logs with filtering
kubectl logs deployment/product-intelligence-server -n production | grep ERROR

# View logs from specific time
kubectl logs deployment/product-intelligence-server -n production --since=1h
```

## Scaling and Performance

### Horizontal Scaling

```bash
# Scale deployment
kubectl scale deployment product-intelligence-server --replicas=5 -n production

# Check HPA status
kubectl get hpa product-intelligence-hpa -n production

# Check VPA status
kubectl get vpa product-intelligence-vpa -n production
```

### Vertical Scaling

```bash
# Update resource limits
kubectl patch deployment product-intelligence-server \
  --patch '{"spec":{"template":{"spec":{"containers":[{"name":"product-intelligence","resources":{"limits":{"memory":"2Gi","cpu":"2000m"}}}]}}}}' \
  -n production
```

### Performance Tuning

```bash
# Check resource usage
kubectl top pods -n production

# Check database performance
kubectl exec -it deployment/product-intelligence-server -- \
  python -c "from components.mcp.product_intelligence.database import DatabaseManager; print(DatabaseManager().get_query_stats())"

# Check cache performance
kubectl exec -it deployment/product-intelligence-server -- \
  python -c "from components.mcp.product_intelligence.cache import CacheManager; print(CacheManager().get_stats())"
```

## Troubleshooting

### Common Issues

#### 1. Pod Startup Failures

```bash
# Check pod status
kubectl describe pod <pod-name> -n production

# Check logs
kubectl logs <pod-name> -n production

# Check events
kubectl get events -n production --sort-by='.lastTimestamp'
```

#### 2. Database Connection Issues

```bash
# Test database connectivity
kubectl exec -it deployment/product-intelligence-server -- \
  python -c "import asyncio; from components.mcp.product_intelligence.database import DatabaseManager, DatabaseConfig; asyncio.run(DatabaseManager(DatabaseConfig()).initialize())"

# Check database pods
kubectl get pods -l app=postgres -n production
kubectl get pods -l app=clickhouse -n production
```

#### 3. Cache Connection Issues

```bash
# Test Redis connectivity
kubectl exec -it deployment/product-intelligence-server -- \
  python -c "import asyncio; from components.mcp.product_intelligence.cache import CacheManager, CacheConfig; asyncio.run(CacheManager(CacheConfig()).initialize())"

# Check Redis pod
kubectl get pods -l app=redis -n production
```

#### 4. Performance Issues

```bash
# Check resource usage
kubectl top pods -n production

# Check HPA status
kubectl describe hpa product-intelligence-hpa -n production

# Check VPA status
kubectl describe vpa product-intelligence-vpa -n production
```

### Debug Commands

```bash
# Get all resources
kubectl get all -n production

# Describe deployment
kubectl describe deployment product-intelligence-server -n production

# Check ConfigMaps and Secrets
kubectl get configmaps,secrets -n production

# Check ingress
kubectl describe ingress product-intelligence-ingress -n production

# Check network policies
kubectl get networkpolicies -n production
```

## Backup and Recovery

### Database Backup

```bash
# Backup PostgreSQL
kubectl exec -it postgres-pod -- pg_dump -U postgres product_intelligence > backup.sql

# Backup ClickHouse
kubectl exec -it clickhouse-pod -- clickhouse-client --query "BACKUP DATABASE product_analytics TO Disk('backups', 'backup_$(date +%Y%m%d_%H%M%S)')"
```

### Configuration Backup

```bash
# Backup ConfigMaps
kubectl get configmap product-intelligence-config -o yaml > config-backup.yaml

# Backup Secrets
kubectl get secret product-intelligence-secrets -o yaml > secrets-backup.yaml
```

### Recovery

```bash
# Restore from backup
kubectl apply -f config-backup.yaml
kubectl apply -f secrets-backup.yaml

# Restart deployment
kubectl rollout restart deployment/product-intelligence-server -n production
```

## Security Considerations

### Network Security

```bash
# Check network policies
kubectl get networkpolicies -n production

# Test network connectivity
kubectl exec -it deployment/product-intelligence-server -- \
  curl -I https://postgres-service:5432
```

### RBAC

```bash
# Check RBAC
kubectl get roles,rolebindings -n production

# Check service account
kubectl get serviceaccount product-intelligence-sa -n production
```

### Secrets Management

```bash
# Check secrets
kubectl get secrets -n production

# Verify secret values
kubectl get secret product-intelligence-secrets -o jsonpath='{.data.JWT_SECRET_KEY}' | base64 -d
```

## Maintenance

### Updates

```bash
# Update deployment
kubectl set image deployment/product-intelligence-server \
  product-intelligence=your-registry.com/product-intelligence-mcp:v1.1.0 \
  -n production

# Check rollout status
kubectl rollout status deployment/product-intelligence-server -n production

# Rollback if needed
kubectl rollout undo deployment/product-intelligence-server -n production
```

### Cleanup

```bash
# Delete deployment
kubectl delete -f k8s/ -n production

# Delete namespace
kubectl delete namespace production
```

## Best Practices

1. **Use specific image tags** instead of `latest`
2. **Implement proper resource limits** and requests
3. **Use ConfigMaps and Secrets** for configuration
4. **Enable monitoring and logging** from day one
5. **Implement proper health checks** and probes
6. **Use network policies** for security
7. **Regular backup** of data and configuration
8. **Test deployments** in staging first
9. **Use rolling updates** for zero-downtime deployments
10. **Monitor resource usage** and scale accordingly
