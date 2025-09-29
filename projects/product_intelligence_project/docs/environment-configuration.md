# Environment Configuration Guide

This document describes how to configure the Product Intelligence MCP Server for different environments.

## Overview

The Product Intelligence MCP Server supports three deployment environments:
- **Development**: Local development with debug logging and test data
- **Staging**: Pre-production environment with production-like data
- **Production**: Live environment with full monitoring and security

## Configuration Files

### Environment-Specific Configuration

Each environment has its own configuration file in the `config/` directory:

- `config/development.env` - Development environment settings
- `config/staging.env` - Staging environment settings  
- `config/production.env` - Production environment settings

### Kubernetes Configuration

The Kubernetes configuration is managed through YAML manifests in the `k8s/` directory:

- `configmap.yaml` - Non-sensitive configuration
- `secrets.yaml` - Sensitive data (passwords, API keys)
- `feature-flags.yaml` - Feature toggle configuration
- `deployment.yaml` - Application deployment
- `service.yaml` - Service definition
- `hpa.yaml` - Horizontal Pod Autoscaler
- `vpa.yaml` - Vertical Pod Autoscaler
- `pdb.yaml` - Pod Disruption Budget
- `rbac.yaml` - Role-Based Access Control
- `network-policy.yaml` - Network security policies
- `ingress.yaml` - Ingress configuration

## Environment Variables

### Required Variables

All environments must have these variables defined:

```bash
# Database Configuration
DATABASE_URL="postgresql+asyncpg://user:password@host:port/database"
CLICKHOUSE_URL="clickhouse://user:password@host:port/database"
REDIS_URL="redis://host:port/db"

# Security
JWT_SECRET_KEY="your-secret-key"

# Environment
ENVIRONMENT="development|staging|production"
LOG_LEVEL="DEBUG|INFO|WARNING|ERROR"
```

### Optional Variables

```bash
# Performance Tuning
DB_POOL_MIN_SIZE=5
DB_POOL_MAX_SIZE=20
CACHE_TTL_SECONDS=300

# Monitoring
METRICS_RETENTION_HOURS=24
ALERT_EMAIL_RECIPIENTS="admin@example.com"

# Feature Flags
FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD=true
FEATURE_ENABLE_AI_RECOMMENDATIONS_V2=false
```

## Environment-Specific Settings

### Development Environment

```bash
ENVIRONMENT=development
LOG_LEVEL=DEBUG
DATABASE_URL="postgresql+asyncpg://user:password@localhost:5432/dev_db"
CLICKHOUSE_URL="clickhouse://user:password@localhost:8123/dev_analytics"
REDIS_URL="redis://localhost:6379/0"
JWT_SECRET_KEY="dev-secret-key"
FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD=true
FEATURE_ENABLE_AI_RECOMMENDATIONS_V2=false
```

**Characteristics:**
- Debug logging enabled
- Local database connections
- All features enabled for testing
- Relaxed security settings

### Staging Environment

```bash
ENVIRONMENT=staging
LOG_LEVEL=INFO
DATABASE_URL="postgresql+asyncpg://user:password@staging-db:5432/staging_db"
CLICKHOUSE_URL="clickhouse://user:password@staging-ch:8123/staging_analytics"
REDIS_URL="redis://staging-redis:6379/0"
JWT_SECRET_KEY="staging-secret-key"
FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD=true
FEATURE_ENABLE_AI_RECOMMENDATIONS_V2=true
```

**Characteristics:**
- Production-like configuration
- Staging database instances
- Feature flags for gradual rollout
- Performance monitoring enabled

### Production Environment

```bash
ENVIRONMENT=production
LOG_LEVEL=WARNING
DATABASE_URL="postgresql+asyncpg://user:password@prod-db:5432/prod_db"
CLICKHOUSE_URL="clickhouse://user:password@prod-ch:8123/prod_analytics"
REDIS_URL="redis://prod-redis:6379/0"
JWT_SECRET_KEY="prod-secret-key-very-secret"
FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD=false
FEATURE_ENABLE_AI_RECOMMENDATIONS_V2=true
```

**Characteristics:**
- Minimal logging for performance
- Production database instances
- Conservative feature flag settings
- Full security and monitoring

## Kubernetes Configuration

### Resource Limits

The deployment includes resource requests and limits:

```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "500m"
  limits:
    memory: "1Gi"
    cpu: "1000m"
```

### Autoscaling

#### Horizontal Pod Autoscaler (HPA)

- **Min replicas**: 2
- **Max replicas**: 10
- **CPU target**: 70%
- **Memory target**: 80%
- **Custom metrics**: HTTP requests per second

#### Vertical Pod Autoscaler (VPA)

- **Mode**: Auto
- **Min CPU**: 200m
- **Max CPU**: 2000m
- **Min Memory**: 200Mi
- **Max Memory**: 4Gi

### Security

#### Pod Disruption Budget

- **Min available**: 2 pods
- Ensures service availability during updates

#### Network Policies

- Ingress allowed from ingress controller
- Egress allowed to databases (PostgreSQL, ClickHouse, Redis)
- Restricts unnecessary network access

#### RBAC

- ServiceAccount with minimal required permissions
- Role-based access to pods, services, and configmaps
- No cluster-admin privileges

## Configuration Management

### Using the Management Script

The `scripts/manage-config.sh` script provides easy configuration management:

```bash
# Apply configuration
./scripts/manage-config.sh --environment development --action apply

# Validate configuration
./scripts/manage-config.sh --environment staging --action validate

# Show configuration diff
./scripts/manage-config.sh --environment production --action diff --dry-run

# Delete configuration
./scripts/manage-config.sh --environment development --action delete
```

### Manual Configuration

#### 1. Create Environment ConfigMap

```bash
kubectl create configmap product-intelligence-config \
  --from-env-file=config/production.env \
  -n production
```

#### 2. Apply Kubernetes Manifests

```bash
kubectl apply -f k8s/ -n production
```

#### 3. Verify Deployment

```bash
kubectl get pods -l app=product-intelligence-server -n production
kubectl get services -l app=product-intelligence-server -n production
kubectl get ingress -l app=product-intelligence-server -n production
```

## Feature Flags

Feature flags allow gradual rollout of new features:

### Available Flags

- `FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD`: Enable new analytics dashboard
- `FEATURE_ENABLE_AI_RECOMMENDATIONS_V2`: Enable AI recommendations v2
- `FEATURE_ENABLE_DARK_MODE`: Enable dark mode UI

### Managing Feature Flags

Feature flags are managed through Kubernetes ConfigMaps:

```bash
# Update feature flags
kubectl patch configmap product-intelligence-feature-flags \
  --patch '{"data":{"FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD":"true"}}' \
  -n production

# Restart deployment to apply changes
kubectl rollout restart deployment/product-intelligence-server -n production
```

## Monitoring and Observability

### Metrics

The application exposes Prometheus metrics on port 9090:

- HTTP request metrics
- Database query performance
- Cache hit/miss ratios
- Business metrics

### Health Checks

Health check endpoints:

- `/health` - Basic health check
- `/health/ready` - Readiness probe
- `/health/live` - Liveness probe

### Logging

Structured JSON logging with:

- Correlation IDs for request tracing
- Environment-specific log levels
- Performance metrics
- Error tracking

## Troubleshooting

### Common Issues

#### 1. Database Connection Failures

```bash
# Check database connectivity
kubectl exec -it deployment/product-intelligence-server -- \
  python -c "import asyncio; from components.mcp.product_intelligence.database import DatabaseManager, DatabaseConfig; asyncio.run(DatabaseManager(DatabaseConfig()).initialize())"
```

#### 2. Cache Connection Issues

```bash
# Check Redis connectivity
kubectl exec -it deployment/product-intelligence-server -- \
  python -c "import asyncio; from components.mcp.product_intelligence.cache import CacheManager, CacheConfig; asyncio.run(CacheManager(CacheConfig()).initialize())"
```

#### 3. Configuration Issues

```bash
# Validate configuration
./scripts/manage-config.sh --environment production --action validate

# Check ConfigMap contents
kubectl get configmap product-intelligence-config -o yaml
```

#### 4. Performance Issues

```bash
# Check resource usage
kubectl top pods -l app=product-intelligence-server

# Check HPA status
kubectl get hpa product-intelligence-hpa

# Check VPA status
kubectl get vpa product-intelligence-vpa
```

### Log Analysis

```bash
# View application logs
kubectl logs -f deployment/product-intelligence-server -n production

# View logs with filtering
kubectl logs deployment/product-intelligence-server -n production | grep ERROR

# View logs from specific time
kubectl logs deployment/product-intelligence-server -n production --since=1h
```

## Security Considerations

### Secrets Management

- Use Kubernetes Secrets for sensitive data
- Rotate secrets regularly
- Use external secret management systems in production

### Network Security

- Implement network policies
- Use TLS for all communications
- Restrict ingress and egress traffic

### Access Control

- Use RBAC for fine-grained permissions
- Implement service accounts
- Regular access reviews

## Best Practices

1. **Environment Parity**: Keep environments as similar as possible
2. **Configuration as Code**: Store all configuration in version control
3. **Secrets Management**: Never store secrets in plain text
4. **Monitoring**: Implement comprehensive monitoring and alerting
5. **Testing**: Test configuration changes in staging first
6. **Documentation**: Keep configuration documentation up to date
7. **Backup**: Regular backup of configuration and data
8. **Updates**: Regular updates of dependencies and base images
