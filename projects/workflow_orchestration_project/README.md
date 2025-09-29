# Workflow Orchestration MCP Server

A comprehensive workflow orchestration MCP server for dropshipping business process automation, providing Temporal and Kestra integration for complex, long-running business processes.

## 🚀 Features

### Core Capabilities
- **Workflow Orchestration**: Create, manage, and execute complex business workflows
- **Temporal Integration**: Advanced workflow orchestration with Temporal
- **Kestra Integration**: Visual workflow orchestration with Kestra
- **Dependency Management**: Sophisticated workflow dependency resolution
- **Workflow Monitoring**: Real-time monitoring and debugging capabilities
- **Schedule Management**: Cron-based workflow scheduling
- **Performance Analytics**: Comprehensive workflow performance metrics

### Business-Functional Tools
- `create_workflow()`: Create and configure new workflows
- `execute_workflow()`: Execute workflows with Temporal and Kestra
- `manage_workflow_dependencies()`: Manage workflow dependencies and scheduling
- `monitor_workflow_execution()`: Monitor workflow execution and performance
- `debug_workflow_issues()`: Debug workflow issues and failures

### Technical Tools
- `query_workflow_data()`: Query workflow data and execution history
- `update_workflow_config()`: Update workflow configurations
- `sync_workflow_metrics()`: Synchronize workflow performance metrics
- `process_workflow_analytics()`: Process workflow orchestration analytics

## 🏗️ Architecture

### Technology Stack
- **FastMCP 2.x**: High-performance MCP server framework
- **FastAPI**: Modern, fast web framework for building APIs
- **Temporal**: Workflow orchestration platform
- **Kestra**: Visual workflow orchestration
- **PostgreSQL**: Primary database for workflow data
- **ClickHouse**: Analytics database for performance metrics
- **Redis**: Caching and real-time data processing
- **Uvicorn**: ASGI server for production deployment
- **Docker**: Containerization for consistent deployment
- **Kubernetes**: Orchestration and scaling

## 📊 Database Schema

### PostgreSQL (Workflow Data)
- `workflow_definitions`: Workflow definitions and configurations
- `workflow_executions`: Workflow execution records and results
- `workflow_dependencies`: Workflow dependency relationships
- `workflow_schedules`: Workflow scheduling configurations
- `workflow_monitoring`: Workflow monitoring and debugging data

### ClickHouse (Analytics Data)
- `workflow_execution_analytics`: High-volume execution analytics
- `workflow_dependency_analytics`: Dependency resolution analytics
- `workflow_schedule_analytics`: Schedule performance analytics

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- ClickHouse 22+
- Redis 6+
- Temporal Server
- Kestra Server
- Docker (optional)
- Kubernetes (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd mcp-platform
   ```

2. **Install dependencies**
   ```bash
   cd projects/workflow_orchestration_project
   pip install -e .
   ```

3. **Set up databases**
   ```bash
   # PostgreSQL
   psql -U postgres -c "CREATE DATABASE workflow_orchestration;"
   psql -U postgres -d workflow_orchestration -f database/postgresql_schema.sql
   
   # ClickHouse
   clickhouse-client --query "CREATE DATABASE analytics;"
   clickhouse-client -d analytics < database/clickhouse_schema.sql
   ```

4. **Configure environment**
   ```bash
   cp config/development.env.example config/development.env
   # Edit config/development.env with your database credentials
   ```

5. **Run the server**
   ```bash
   python src/main.py
   ```

### Docker Deployment

1. **Build the image**
   ```bash
   docker build -t workflow-orchestration-server .
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

### Kubernetes Deployment

1. **Apply Kubernetes manifests**
   ```bash
   kubectl apply -f k8s/
   ```

## 🔧 Configuration

### Environment Variables

```bash
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=workflow_orchestration
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=8123
CLICKHOUSE_DB=analytics
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# Temporal Configuration
TEMPORAL_HOST=localhost
TEMPORAL_PORT=7233
TEMPORAL_NAMESPACE=default

# Kestra Configuration
KESTRA_URL=http://localhost:8080
KESTRA_USERNAME=admin
KESTRA_PASSWORD=admin

# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
LOG_LEVEL=INFO
```

## 📈 Monitoring and Observability

### Key Metrics
- **Workflow Execution Metrics**: Success rates, execution times, failure rates
- **Dependency Resolution**: Dependency resolution times and accuracy
- **Schedule Performance**: Schedule adherence and execution frequency
- **System Performance**: Response times, error rates, resource utilization

### Alerting
- Workflow execution failures
- Dependency resolution failures
- Schedule failures
- Performance degradation
- System errors

## 🧪 Testing

### Run Tests
```bash
# Unit tests
pytest test/ -m unit

# Integration tests
pytest test/ -m integration

# End-to-end tests
pytest test/ -m e2e

# All tests with coverage
pytest test/ --cov=bases --cov=components --cov-report=html
```

### Test Categories
- **Unit Tests**: Individual component testing (< 1 second)
- **Integration Tests**: Database and service integration (< 10 seconds)
- **End-to-End Tests**: Full workflow testing (< 60 seconds)

## 📚 API Documentation

### MCP Tools

#### Business-Functional Tools

**create_workflow**
```python
async def create_workflow(
    workflow_name: str,
    workflow_type: str,
    workflow_description: str,
    workflow_config: Dict[str, Any],
    temporal_workflow_id: Optional[str] = None,
    kestra_flow_id: Optional[str] = None
) -> Dict[str, Any]
```

**execute_workflow**
```python
async def execute_workflow(
    workflow_id: str,
    execution_data: Dict[str, Any],
    priority: int = 0
) -> Dict[str, Any]
```

**manage_workflow_dependencies**
```python
async def manage_workflow_dependencies(
    workflow_id: str,
    dependencies: List[Dict[str, Any]]
) -> Dict[str, Any]
```

**monitor_workflow_execution**
```python
async def monitor_workflow_execution(
    execution_id: str,
    include_metrics: bool = True
) -> Dict[str, Any]
```

**debug_workflow_issues**
```python
async def debug_workflow_issues(
    workflow_id: str,
    execution_id: Optional[str] = None
) -> Dict[str, Any]
```

#### Technical Tools

**query_workflow_data**
```python
async def query_workflow_data(
    query_type: str,
    filters: Dict[str, Any],
    limit: int = 100
) -> Dict[str, Any]
```

**update_workflow_config**
```python
async def update_workflow_config(
    workflow_id: str,
    config_updates: Dict[str, Any]
) -> Dict[str, Any]
```

**sync_workflow_metrics**
```python
async def sync_workflow_metrics(
    workflow_id: str,
    execution_id: str
) -> Dict[str, Any]
```

**process_workflow_analytics**
```python
async def process_workflow_analytics(
    analytics_type: str,
    time_period: str = "30d"
) -> Dict[str, Any]
```

## 🔒 Security

### Authentication
- JWT token-based authentication
- Role-based access control (RBAC)
- API key authentication for service-to-service communication

### Data Protection
- AES-256 encryption for data at rest
- TLS 1.3 for data in transit
- Workflow data anonymization for analytics
- Secure credential management

## 🚀 Performance

### Response Times
- Sub-100ms response times for critical operations
- Real-time workflow monitoring
- High-throughput workflow execution

### Scalability
- Horizontal scaling with Kubernetes
- Database connection pooling
- Redis caching for performance
- Load balancing support

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## 🔄 Changelog

### v1.0.0
- Initial release
- Workflow orchestration with Temporal and Kestra
- Comprehensive monitoring and analytics
- Production-ready deployment configuration
