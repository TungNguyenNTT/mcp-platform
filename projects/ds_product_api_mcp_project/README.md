# DS Product API MCP Server

A comprehensive Model Context Protocol (MCP) server that provides complete integration with the DS Product API, wrapping all 100+ endpoints across 8 controllers for dropshipping business operations.

## Features

### 🚀 Complete API Coverage
- **Product Center Controller**: 78 endpoints for product management, AI optimization, and multi-channel distribution
- **Source Product Controller**: 15 endpoints for product sourcing and validation
- **Keywords Controller**: 7 endpoints for keyword discovery and recommendations
- **Service Center Controller**: 4 endpoints for service request management
- **Survey Controller**: 3 endpoints for feedback and surveys
- **Snapshot Controller**: 3 endpoints for product state management
- **Campaign Controller**: 2 endpoints for campaign management
- **Product Interaction Controller**: 1 endpoint for interaction tracking

### 🤖 AI-Powered Features
- Content optimization using OpenAI and Anthropic models
- Image optimization and enhancement
- AI-powered pricing strategies
- Meta description generation
- Bulk AI operations for efficiency

### 🔄 Multi-Channel Integration
- Shopify, TikTok, Facebook, Google integrations
- Real-time synchronization across platforms
- Channel-specific optimization
- Bulk operations for multiple channels

### 📊 Advanced Analytics
- Elasticsearch integration for product search
- ClickHouse for analytical queries
- Real-time performance metrics
- Comprehensive monitoring and observability

## Quick Start

### Prerequisites
- Python 3.11+
- Docker and Docker Compose
- PostgreSQL 15+
- Redis 7+
- Elasticsearch 8.11+
- ClickHouse 23.8+

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/mcp-platform/ds-product-api-mcp.git
cd ds-product-api-mcp
```

2. **Install dependencies**
```bash
pip install -e .[prod,monitoring]
```

3. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Start with Docker Compose**
```bash
cd projects/ds_product_api_mcp_project
docker-compose up -d
```

### Configuration

Create a `.env` file with the following variables:

```env
# Server Configuration
DS_PRODUCT_API_MCP_HOST=0.0.0.0
DS_PRODUCT_API_MCP_PORT=8000
DS_PRODUCT_API_MCP_WORKERS=4
DS_PRODUCT_API_MCP_LOG_LEVEL=info

# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/ds_product_api
REDIS_URL=redis://localhost:6379/0

# Search and Analytics
ELASTICSEARCH_URL=http://localhost:9200
CLICKHOUSE_URL=http://localhost:8123

# AI Services
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Monitoring
SENTRY_DSN=your_sentry_dsn
PROMETHEUS_ENDPOINT=http://localhost:9090
```

## Usage

### MCP Tools

The server provides comprehensive MCP tools organized by functionality:

#### Product Management
- `import_product_from_source()` - Import products from various sources
- `map_product_group()` - Map source products to product groups
- `update_product_package()` - Update product details
- `bulk_update_products()` - Bulk update operations

#### AI Optimization
- `ai_optimize_content()` - AI-powered content optimization
- `ai_optimize_image()` - Image optimization and enhancement
- `ai_setup_selling_price()` - Intelligent pricing strategies

#### Multi-Channel Operations
- `update_multi_channel()` - Update products across channels
- `search_elastic_products()` - Advanced product search
- `get_source_product()` - Source product information

#### Analytics and Monitoring
- `get_ds_api_health_status()` - System health monitoring
- `get_ds_api_performance_metrics()` - Performance analytics
- `query_ds_api_data()` - Data querying capabilities

### Example Usage

```python
from fastmcp import FastMCP

# Initialize MCP client
mcp = FastMCP("DS Product API Client")

# Import products from AliExpress
result = await mcp.call_tool("import_product_from_source", {
    "source": "aliexpress",
    "product_ids": ["12345", "67890"],
    "workplace_id": "workplace_123"
})

# AI optimize product content
optimized = await mcp.call_tool("ai_optimize_content", {
    "product_id": "product_123",
    "content_type": "all",
    "optimization_goals": ["seo", "conversion"]
})

# Update across multiple channels
channel_update = await mcp.call_tool("update_multi_channel", {
    "product_package_id": "package_123",
    "channel_updates": {
        "shopify": {"price": 29.99, "title": "New Title"},
        "tiktok": {"price": 27.99, "description": "TikTok Description"}
    }
})
```

## API Endpoints

The server exposes a FastAPI application with the following endpoints:

- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics
- `GET /docs` - API documentation
- `POST /mcp/tools/{tool_name}` - MCP tool execution

## Development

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
```

### Code Quality

```bash
# Format code
black bases/ components/

# Sort imports
isort bases/ components/

# Type checking
mypy bases/ components/

# Linting
flake8 bases/ components/
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

## Architecture

### Project Structure
```
ds-product-api-mcp/
├── bases/mcp/ds_product_api/          # MCP server implementation
│   ├── __init__.py
│   └── core.py
├── components/mcp/ds_product_api/     # Business logic components
│   ├── __init__.py
│   ├── core.py                       # Main service logic
│   ├── database.py                   # Database management
│   ├── cache.py                      # Cache management
│   └── models.py                     # Data models
└── projects/ds_product_api_mcp_project/  # Project configuration
    ├── pyproject.toml
    ├── Dockerfile
    ├── docker-compose.yml
    └── README.md
```

### Technology Stack
- **FastMCP 2.x**: MCP server framework
- **FastAPI**: Web framework
- **PostgreSQL**: Primary database
- **Redis**: Caching layer
- **Elasticsearch**: Search engine
- **ClickHouse**: Analytics database
- **OpenAI/Anthropic**: AI services
- **Prometheus/Grafana**: Monitoring
- **Docker**: Containerization

## Monitoring and Observability

### Metrics
- Response time percentiles (P50, P95, P99)
- Error rates by endpoint
- Throughput and request rates
- Database and cache performance
- AI service usage and costs

### Logging
- Structured JSON logging
- Correlation IDs for request tracking
- Error aggregation and alerting
- Performance monitoring

### Health Checks
- Database connectivity
- Cache availability
- External API status
- AI service health

## Security

### Authentication
- JWT token-based authentication
- Role-based access control (RBAC)
- API key management

### Data Protection
- AES-256 encryption for data at rest
- TLS 1.3 for data in transit
- Data anonymization for analytics
- GDPR compliance features

### API Security
- Rate limiting per endpoint
- Input validation and sanitization
- SQL injection prevention
- XSS protection

## Performance

### Optimization Features
- Connection pooling for databases
- Redis caching with TTL
- Async/await throughout
- Bulk operations support
- Query optimization

### Scalability
- Horizontal scaling with load balancers
- Database read replicas
- Cache clustering
- Microservices architecture

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run quality checks
6. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- Documentation: [https://docs.mcp-platform.com/ds-product-api-mcp](https://docs.mcp-platform.com/ds-product-api-mcp)
- Issues: [https://github.com/mcp-platform/ds-product-api-mcp/issues](https://github.com/mcp-platform/ds-product-api-mcp/issues)
- Discussions: [https://github.com/mcp-platform/ds-product-api-mcp/discussions](https://github.com/mcp-platform/ds-product-api-mcp/discussions)

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes and version history.
