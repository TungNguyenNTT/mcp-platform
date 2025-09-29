# Product Intelligence MCP Server

A comprehensive Product Intelligence MCP (Model Context Protocol) server built on FastMCP 2.x with ASGI (Uvicorn) deployment. This server provides specialized tools for product research, analysis, and selection with AI-powered insights.

## Features

### 🚀 Core Capabilities
- **Product Research**: Complete product information with market context
- **Performance Analysis**: Advanced analytics and performance metrics
- **Opportunity Identification**: AI-powered product opportunity discovery
- **Product Comparison**: Side-by-side product analysis
- **Success Prediction**: ML-based product success forecasting
- **Real-time Metrics**: Live product performance tracking
- **Data Synchronization**: Cross-system data management

### 🛠 Technical Features
- **FastMCP 2.x**: Modern MCP server framework
- **ASGI Deployment**: Production-ready Uvicorn server
- **Database Integration**: PostgreSQL + ClickHouse + Redis
- **Caching Layer**: Intelligent Redis-based caching
- **Query Optimization**: Prepared statements and query caching
- **Error Handling**: Circuit breakers and retry mechanisms
- **Monitoring**: Comprehensive metrics and health checks
- **Kubernetes Ready**: Full K8s deployment configuration

### 📊 Business Tools
- `get_product_details` - Complete product information
- `analyze_product_performance` - Performance metrics analysis
- `find_product_opportunities` - AI-powered opportunity discovery
- `compare_products` - Side-by-side product comparison
- `predict_product_success` - ML-based success prediction

### 🔧 Technical Tools
- `query_product_database` - Direct database access
- `update_product_metrics` - Real-time metric updates
- `sync_product_data` - Data synchronization

### 📈 Monitoring Tools
- `get_metrics_summary` - Comprehensive metrics overview
- `get_health_status` - System health monitoring
- `get_alerts` - Active alerts and thresholds
- `get_system_status` - Complete system status
- `get_performance_recommendations` - Performance optimization suggestions

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18.0+ (for MCP Inspector testing)
- Docker and Docker Compose
- Kubernetes cluster (for production)
- PostgreSQL 13+
- ClickHouse 22+
- Redis 6+

### Installation

```bash
# Clone repository
git clone <repository-url>
cd mcp-platform

# Install dependencies
uv sync

# Set up environment
cp projects/product_intelligence_project/config/development.env.example \
   projects/product_intelligence_project/config/development.env

# Edit configuration
nano projects/product_intelligence_project/config/development.env
```

### Local Development

```bash
# Start infrastructure
docker-compose up -d

# Run application
uv run uvicorn bases.mcp.product_intelligence.core:create_app \
  --host 0.0.0.0 --port 8000 --reload

# Test deployment
curl http://localhost:8000/health
```

## Testing

### Quick Testing
```bash
# Run all tests
uv run python test/run_tests.py

# Run specific test types
uv run python test/run_tests.py unit --coverage
uv run python test/run_tests.py integration
uv run python test/run_tests.py servers
uv run python test/run_tests.py manual
```

### Comprehensive Testing
For complete testing documentation, see:
- [Comprehensive Testing Guide](../../docs/testing/COMPREHENSIVE_TESTING_GUIDE.md)
- [Testing Standards](../../docs/testing/COMPREHENSIVE_TESTING_STANDARDS.md)
- [Development Checklist](../../docs/testing/MCP_DEVELOPMENT_TESTING_CHECKLIST.md)

### Manual Testing
- [MCP Inspector Testing](../../docs/testing/COMPREHENSIVE_MANUAL_TESTING_STANDARDS.md)
- [LangGraph Agent Testing](../../docs/testing/MANUAL_TESTING_EXAMPLES.md)

### MCP Inspector Testing

The easiest way to test the MCP server is using the MCP Inspector, a web-based tool for interactive testing.

#### 1. Start the MCP Server

```bash
# Development/Testing
uv run python test/servers/product_intelligence/manual/start_server.py

# Production
uv run python projects/product_intelligence_project/start_mcp_server.py
```

The server will be available at `http://localhost:8000` with MCP endpoint at `http://localhost:8000/mcp`.

#### 2. Launch MCP Inspector

In a new terminal:

```bash
# Install and run MCP Inspector
npx @modelcontextprotocol/inspector
```

This will open the MCP Inspector in your browser.

#### 3. Connect to the Server

In the MCP Inspector interface:

1. **Transport Type**: Select "Streamable HTTP"
2. **Server URL**: Enter `http://localhost:8000/mcp`
3. **Click "Connect"**

#### 4. Test the Tools

Once connected, you can:

- **View Available Tools**: Browse all 13 MCP tools
- **Test Tool Execution**: Run tools with different parameters
- **Monitor Logs**: View server logs and responses
- **Debug Issues**: Identify and fix problems

For comprehensive testing procedures, see:
- [Comprehensive Manual Testing Standards](../../docs/testing/COMPREHENSIVE_MANUAL_TESTING_STANDARDS.md)
- [Manual Testing Examples](../../docs/testing/MANUAL_TESTING_EXAMPLES.md)

### Docker Deployment

```bash
# Build image
docker build -t product-intelligence-mcp:latest .

# Run container
docker run -d \
  --name product-intelligence \
  --env-file config/development.env \
  -p 8000:8000 \
  product-intelligence-mcp:latest
```

### Kubernetes Deployment

```bash
# Deploy to development
./scripts/deploy.sh --environment development

# Deploy to production
./scripts/deploy.sh --environment production --namespace production
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection URL | Required |
| `CLICKHOUSE_URL` | ClickHouse connection URL | Required |
| `REDIS_URL` | Redis connection URL | Required |
| `JWT_SECRET_KEY` | JWT secret for authentication | Required |
| `ENVIRONMENT` | Environment (dev/staging/prod) | development |
| `LOG_LEVEL` | Logging level | INFO |

### Feature Flags

- `FEATURE_ENABLE_NEW_ANALYTICS_DASHBOARD` - Enable new analytics dashboard
- `FEATURE_ENABLE_AI_RECOMMENDATIONS_V2` - Enable AI recommendations v2
- `FEATURE_ENABLE_DARK_MODE` - Enable dark mode UI

## API Usage

### Basic Example

```python
import httpx
import asyncio

async def get_product_info(product_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://product-intelligence.example.com/mcp/tools/get_product_details",
            headers={"Authorization": "Bearer <token>"},
            json={"product_id": product_id}
        )
        return response.json()

# Usage
product = await get_product_info("PROD-123")
print(f"Product: {product['name']}")
print(f"Price: ${product['price']}")
print(f"Conversion Rate: {product['conversion_rate']:.2%}")
```

### Advanced Example

```python
async def analyze_product_opportunities(category: str):
    # Find opportunities
    opportunities = await client.call_tool("find_product_opportunities", {
        "category": category,
        "min_price": 50.0,
        "max_price": 500.0,
        "limit": 10
    })
    
    # Analyze each opportunity
    analyzed = []
    for opportunity in opportunities["opportunities"]:
        # Get detailed analysis
        analysis = await client.call_tool("analyze_product_performance", {
            "product_id": opportunity["name"],
            "time_period": "30d"
        })
        
        # Predict success
        prediction = await client.call_tool("predict_product_success", {
            "product_data": opportunity
        })
        
        analyzed.append({
            "opportunity": opportunity,
            "analysis": analysis,
            "prediction": prediction
        })
    
    return analyzed
```

## Architecture

### System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   MCP Client    │    │   Load Balancer │    │   MCP Server    │
│                 │◄──►│                 │◄──►│   (FastMCP)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
                       ┌───────────────────────────────┼───────────────────────────────┐
                       │                               │                               │
                       ▼                               ▼                               ▼
              ┌─────────────────┐            ┌─────────────────┐            ┌─────────────────┐
              │   PostgreSQL    │            │   ClickHouse    │            │     Redis       │
              │  (Operational)  │            │   (Analytics)   │            │    (Cache)      │
              └─────────────────┘            └─────────────────┘            └─────────────────┘
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Server (FastMCP)                        │
├─────────────────────────────────────────────────────────────────┤
│  Business Tools  │  Technical Tools  │  Monitoring Tools      │
├─────────────────────────────────────────────────────────────────┤
│              Product Intelligence Service                       │
├─────────────────────────────────────────────────────────────────┤
│  Analytics  │  Database  │  Cache  │  Metrics  │  Resilience  │
│  Engine     │  Manager   │  Layer  │  Service  │  Manager     │
└─────────────────────────────────────────────────────────────────┘
```

## Performance

### Benchmarks

- **Response Time**: < 100ms for critical operations
- **Throughput**: 1000+ requests per second
- **Cache Hit Rate**: 80%+ for frequently accessed data
- **Database Query Time**: < 50ms average
- **Memory Usage**: < 512MB per instance

### Optimization Features

- **Query Optimization**: Prepared statements and query caching
- **Intelligent Caching**: Redis-based with TTL and invalidation
- **Connection Pooling**: Optimized database connections
- **Async Processing**: Non-blocking I/O operations
- **Resource Management**: Automatic scaling and cleanup

## Monitoring

### Health Checks

- `GET /health` - Basic health check
- `GET /health/ready` - Readiness probe
- `GET /health/live` - Liveness probe

### Metrics

- `GET /metrics` - Prometheus metrics (port 9090)

### Key Metrics

- Response times (P50, P95, P99)
- Error rates and types
- Database performance
- Cache hit/miss ratios
- Business metrics

## Security

### Authentication

- JWT token-based authentication
- Role-based access control (RBAC)
- API key management

### Network Security

- TLS 1.3 for data in transit
- Network policies for pod communication
- Ingress controller with SSL termination

### Data Security

- AES-256 encryption for data at rest
- Secure secret management
- Input validation and sanitization

## Deployment

### Environments

- **Development**: Local Docker containers with debug logging
- **Staging**: Kubernetes cluster with production-like data
- **Production**: Multi-zone deployment with full monitoring

### Scaling

- **Horizontal**: Kubernetes HPA (2-10 replicas)
- **Vertical**: Kubernetes VPA (200m-2000m CPU, 200Mi-4Gi memory)
- **Database**: Connection pooling and read replicas

### High Availability

- **Pod Disruption Budget**: Minimum 2 pods available
- **Health Checks**: Automatic pod replacement
- **Circuit Breakers**: Graceful degradation
- **Retry Logic**: Exponential backoff

## Development

### Project Structure

```
projects/product_intelligence_project/
├── bases/mcp/product_intelligence/     # MCP server base
├── components/mcp/product_intelligence/ # Business logic
├── config/                             # Environment configs
├── docs/                              # Documentation
├── k8s/                               # Kubernetes manifests
├── scripts/                           # Deployment scripts
├── test/                              # Test files
├── Dockerfile                         # Container config
└── pyproject.toml                     # Dependencies
```

### Testing

```bash
# Run all tests
uv run pytest test/ -v

# Run with coverage
uv run pytest test/ --cov=bases --cov=components --cov-report=html

# Run specific test
uv run pytest test/bases/mcp/product_intelligence/test_core.py -v
```

### Code Quality

```bash
# Lint code
uv run ruff check .

# Format code
uv run ruff format .

# Type checking
uv run mypy bases/ components/
```

## Documentation

- [API Documentation](docs/api-documentation.md) - Complete API reference
- [Deployment Guide](docs/deployment-guide.md) - Deployment instructions
- [Usage Examples](docs/usage-examples.md) - Code examples and tutorials
- [Environment Configuration](docs/environment-configuration.md) - Configuration guide

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/your-org/product-intelligence-mcp/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/product-intelligence-mcp/discussions)

## Changelog

### Version 1.0.0
- Initial release with 13 MCP tools
- Business-functional and technical tools
- Comprehensive monitoring and observability
- Redis caching and query optimization
- Error handling and resilience patterns
- Kubernetes deployment configuration
- Complete documentation and examples

---

**Built with ❤️ using FastMCP 2.x, PostgreSQL, ClickHouse, Redis, and Kubernetes**