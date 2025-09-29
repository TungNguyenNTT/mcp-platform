# Dropshipping Automation Server

A comprehensive MCP server for dropshipping business automation, providing end-to-end workflow automation, multi-platform integration, and business process optimization.

## 🚀 Features

### Business-Functional Tools
- **Workflow Automation**: End-to-end workflow automation and orchestration
- **Platform Integration**: Multi-platform e-commerce integration tools
- **Process Optimization**: AI-powered business process optimization recommendations
- **Exception Handling**: Automated exception handling and resolution
- **Performance Monitoring**: Real-time automation performance monitoring and alerts

### Technical Tools
- **Workflow Execution**: Workflow execution engine with scheduling
- **Platform Data Sync**: Platform data synchronization and management
- **Automation Rules**: Dynamic automation rule management and updates
- **Analytics Processing**: Process automation analytics and reporting

## 🏗️ Architecture

Built on FastMCP 2.x with:
- **Polylith Architecture**: Modular components for maintainability
- **Dual Database Support**: PostgreSQL for transactional data, ClickHouse for analytics
- **Redis Caching**: High-performance caching layer
- **Comprehensive Monitoring**: Prometheus metrics, structured logging, and alerting
- **Resilience Patterns**: Circuit breakers, retry logic, and graceful degradation

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 14+
- ClickHouse 22+
- Redis 6+
- Docker (for containerized deployment)
- Kubernetes (for production deployment)

## 🚀 Quick Start

### Local Development

```bash
# Clone the repository
git clone <repository-url>
cd mcp-platform/projects/dropshipping_automation_project

# Install dependencies
pip install -e .

# Set up environment variables
cp .env.example .env
# Edit .env with your database and Redis configurations

# Run database migrations
python -m components.mcp.dropshipping_automation.database.migrate

# Start the server
python -m bases.mcp.dropshipping_automation.core
```

### Docker Development

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build and run individually
docker build -t dropshipping-automation-server .
docker run -p 8000:8000 dropshipping-automation-server
```

### Kubernetes Production

```bash
# Deploy to Kubernetes
./scripts/deploy.sh

# Or manually
kubectl apply -k k8s/

# Check deployment status
kubectl get pods -n dropshipping-automation
kubectl get services -n dropshipping-automation
```

## ⚙️ Configuration

The server supports environment-based configuration:

### Database Configuration
- `DATABASE_URL`: PostgreSQL connection string
- `CLICKHOUSE_URL`: ClickHouse connection string
- `REDIS_URL`: Redis connection string

### Application Configuration
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARN, ERROR)
- `ENVIRONMENT`: Environment (development, staging, production)
- `SERVER_HOST`: Server host (default: 0.0.0.0)
- `SERVER_PORT`: Server port (default: 8000)

### Workflow Configuration
- `MAX_WORKFLOW_RETRIES`: Maximum workflow retry attempts
- `WORKFLOW_TIMEOUT_SECONDS`: Workflow execution timeout

### Platform Integration Configuration
- `SYNC_FREQUENCY_MINUTES`: Platform sync frequency
- `MAX_SYNC_RETRIES`: Maximum sync retry attempts

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`
- **Metrics**: `http://localhost:8000/metrics`

### MCP Tools

#### Business-Functional Tools
- `automate_dropshipping_workflow()`: End-to-end workflow automation
- `integrate_ecommerce_platforms()`: Multi-platform integration
- `optimize_business_processes()`: Process optimization recommendations
- `handle_exceptions()`: Exception handling and resolution
- `monitor_automation_performance()`: Performance monitoring and alerts

#### Technical Tools
- `execute_workflow()`: Workflow execution engine
- `sync_platform_data()`: Platform data synchronization
- `update_automation_rules()`: Automation rule management
- `process_automation_analytics()`: Process automation analytics

## 🧪 Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=bases --cov=components --cov-report=html

# Run specific test categories
pytest -m unit
pytest -m integration
pytest -m e2e

# Run tests for specific components
pytest test/bases/mcp/dropshipping_automation/
pytest test/components/mcp/dropshipping_automation/
```

### Code Quality

```bash
# Format code
black bases/ components/ test/

# Sort imports
isort bases/ components/ test/

# Lint code
ruff check bases/ components/ test/

# Type checking
mypy bases/ components/
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run pre-commit on all files
pre-commit run --all-files
```

## 📊 Monitoring

The server provides comprehensive monitoring:

### Metrics
- **Prometheus Metrics**: Available at `/metrics`
- **Custom Metrics**: Workflow execution, platform sync, process optimization
- **System Metrics**: CPU, memory, disk usage

### Health Checks
- **Liveness Probe**: `/health` - Overall system health
- **Readiness Probe**: `/ready` - Service readiness
- **Database Health**: PostgreSQL and ClickHouse connection status

### Logging
- **Structured Logging**: JSON format with correlation IDs
- **Log Levels**: DEBUG, INFO, WARN, ERROR
- **Log Rotation**: Automatic log rotation and retention

### Alerting
- **Prometheus Alerts**: High error rates, response times, resource usage
- **Custom Alerts**: Workflow failures, sync issues, optimization opportunities

## 🚀 Deployment

### Docker Deployment

```bash
# Build image
docker build -t dropshipping-automation-server:latest .

# Run container
docker run -d \
  --name dropshipping-automation \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@host:5432/db \
  -e REDIS_URL=redis://host:6379/0 \
  dropshipping-automation-server:latest
```

### Kubernetes Deployment

```bash
# Deploy with script
./scripts/deploy.sh

# Or manually
kubectl apply -k k8s/

# Check status
kubectl get all -n dropshipping-automation
```

### Production Considerations

- **Resource Limits**: Set appropriate CPU and memory limits
- **Horizontal Scaling**: Use HPA for automatic scaling
- **High Availability**: Deploy multiple replicas across zones
- **Security**: Use secrets for sensitive data, enable TLS
- **Monitoring**: Set up comprehensive monitoring and alerting

## 🔧 Troubleshooting

### Common Issues

1. **Database Connection Issues**
   ```bash
   # Check database connectivity
   kubectl exec -n dropshipping-automation deployment/dropshipping-automation-server -- \
     python -c "from components.mcp.dropshipping_automation.database import DatabaseManager; print('DB OK')"
   ```

2. **High Memory Usage**
   ```bash
   # Check memory usage
   kubectl top pods -n dropshipping-automation
   
   # Check logs for memory leaks
   kubectl logs -n dropshipping-automation deployment/dropshipping-automation-server
   ```

3. **Workflow Failures**
   ```bash
   # Check workflow execution logs
   kubectl logs -n dropshipping-automation deployment/dropshipping-automation-server | grep workflow
   ```

### Debug Mode

```bash
# Enable debug logging
kubectl set env deployment/dropshipping-automation-server LOG_LEVEL=DEBUG -n dropshipping-automation

# Check debug logs
kubectl logs -n dropshipping-automation deployment/dropshipping-automation-server -f
```

## 📈 Performance

### Benchmarks
- **Response Time**: < 100ms for critical operations
- **Throughput**: 1000+ requests per second
- **Concurrent Workflows**: 100+ simultaneous workflows
- **Platform Syncs**: 50+ concurrent platform synchronizations

### Optimization Tips
- **Database Indexing**: Ensure proper database indexes
- **Caching**: Use Redis caching for frequently accessed data
- **Connection Pooling**: Optimize database connection pools
- **Resource Allocation**: Monitor and adjust resource limits

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Support

- **Documentation**: Check this README and inline code documentation
- **Issues**: Report issues on GitHub
- **Discussions**: Use GitHub Discussions for questions
- **Email**: Contact the development team

## 🔄 Changelog

### v1.0.0 (2024-12-19)
- Initial release
- Complete workflow automation system
- Multi-platform integration support
- Process optimization engine
- Exception handling framework
- Performance monitoring and alerting
- Comprehensive test suite
- Kubernetes deployment configuration
