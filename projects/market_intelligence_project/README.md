# Market Intelligence MCP Server

A comprehensive Market Intelligence MCP server providing specialized tools for trend analysis, competitor tracking, and niche identification for dropshipping businesses.

## Features

### Business-Functional Tools
- **Market Trend Analysis**: Real-time market trend identification and analysis
- **Competitor Tracking**: Monitor competitor strategies and market positioning
- **Niche Identification**: AI-powered market niche discovery and opportunity assessment
- **Market Sizing**: Market potential assessment and growth analysis
- **Sentiment Analysis**: Market sentiment analysis and insights

### Technical Tools
- **Database Queries**: Direct market data access and analysis
- **Data Synchronization**: Competitor data and trend data synchronization
- **Performance Monitoring**: System health and performance metrics

## Architecture

Built using:
- **FastMCP 2.x**: High-performance MCP server framework
- **FastAPI**: ASGI web framework for API endpoints
- **PostgreSQL**: Relational data storage for market data
- **ClickHouse**: Analytics database for trend analysis
- **Redis**: Caching layer for performance optimization
- **Polylith**: Monorepo architecture for maintainable code

## Quick Start

### Development Setup

1. Install dependencies:
```bash
cd projects/market_intelligence_project
pip install -e .
```

2. Set environment variables:
```bash
export DATABASE_URL="postgresql://user:password@localhost:5432/market_intelligence"
export CLICKHOUSE_URL="clickhouse://localhost:9000"
export REDIS_URL="redis://localhost:6379"
```

3. Run the server:
```bash
python -m bases.mcp.market_intelligence.core
```

### Docker Deployment

```bash
docker build -t market-intelligence-server .
docker run -p 8000:8000 market-intelligence-server
```

## API Documentation

Once running, visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

## Configuration

The server can be configured using environment variables:

- `DATABASE_URL`: PostgreSQL connection string
- `CLICKHOUSE_URL`: ClickHouse connection string
- `REDIS_URL`: Redis connection string
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `ENVIRONMENT`: Environment (development, staging, production)

## Testing

Run the test suite:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=bases --cov=components --cov-report=html
```

## Monitoring

The server provides comprehensive monitoring:

- **Health Checks**: `/health` and `/ready` endpoints
- **Metrics**: Prometheus-compatible metrics at `/metrics`
- **Logging**: Structured JSON logging with correlation IDs
- **Alerting**: Configurable alerting thresholds

## Security

- JWT token authentication
- Role-based access control (RBAC)
- Data encryption at rest and in transit
- GDPR/CCPA compliance for market data
- Rate limiting and request validation
