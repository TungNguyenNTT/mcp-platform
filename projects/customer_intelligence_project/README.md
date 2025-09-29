# Customer Intelligence Server

A comprehensive Customer Intelligence MCP server providing specialized tools for customer profiling, sentiment analysis, and behavioral analysis for dropshipping businesses.

## Features

### Business-Functional Tools
- **Customer 360 View**: Complete customer profile and history
- **Sentiment Analysis**: Customer sentiment analysis and insights
- **Customer Segmentation**: Advanced customer segmentation and targeting
- **Behavior Prediction**: ML-based customer behavior prediction
- **Support Automation**: Automated support ticket generation

### Technical Tools
- **Customer Data Access**: Direct customer data retrieval and management
- **Profile Updates**: Customer profile updates and synchronization
- **Feedback Processing**: Customer feedback data synchronization

## Architecture

Built using the Polylith architecture pattern:
- **Components**: Pure business logic in `components/mcp/customer_intelligence/`
- **Base**: MCP server entry point in `bases/mcp/customer_intelligence/`
- **Project**: Deployment configuration in `projects/customer_intelligence_project/`

## Technology Stack

- **FastMCP 2.x**: High-performance MCP server framework
- **FastAPI**: ASGI web framework for API endpoints
- **PostgreSQL**: Relational database for customer data
- **ClickHouse**: Analytics database for customer behavior tracking
- **Redis**: Caching and real-time data processing
- **Pydantic**: Data validation and serialization
- **Structlog**: Structured logging
- **Prometheus**: Metrics collection and monitoring

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- ClickHouse 23+
- Redis 6+

### Installation

```bash
# Install dependencies
pip install -e .

# Set up environment variables
cp .env.example .env
# Edit .env with your database and Redis configurations

# Run the server
customer-intelligence-server
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose up --build
```

## API Documentation

Once running, visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

## Configuration

The server can be configured via environment variables:

```bash
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=customer_intelligence
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# ClickHouse Configuration
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=8123
CLICKHOUSE_DB=customer_analytics

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Server Configuration
LOG_LEVEL=INFO
ENVIRONMENT=development
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=bases --cov=components --cov-report=html

# Run specific test types
pytest -m unit
pytest -m integration
pytest -m e2e
```

### Code Quality

```bash
# Format code
black .
isort .

# Lint code
ruff check .

# Type checking
mypy .
```

## Monitoring

The server includes comprehensive monitoring:

- **Health Checks**: Database, cache, and service health
- **Metrics**: Response times, error rates, business metrics
- **Logging**: Structured JSON logging with correlation IDs
- **Alerting**: Configurable alerting thresholds

## Security

- **Data Privacy**: GDPR/CCPA compliant customer data handling
- **Encryption**: AES-256 for data at rest, TLS 1.3 for data in transit
- **Authentication**: JWT token-based authentication
- **Authorization**: Role-based access control (RBAC)

## License

MIT License - see LICENSE file for details.
