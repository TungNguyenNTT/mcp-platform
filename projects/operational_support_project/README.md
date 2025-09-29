# Operational Support Server

A comprehensive MCP server providing operational support tools for logistics, inventory management, and fulfillment in dropshipping businesses.

## Features

### Business-Functional Tools
- **Inventory Management**: Real-time inventory tracking, optimization, and alerts
- **Logistics Optimization**: Shipping and fulfillment process optimization
- **Supplier Management**: Supplier relationship and performance management
- **Order Fulfillment**: Automated order processing and fulfillment
- **Quality Control**: Product quality monitoring and control

### Technical Tools
- **Database Operations**: Direct access to operational data
- **Data Synchronization**: Cross-system data synchronization
- **Metrics Management**: Real-time operational metrics

## Quick Start

### Installation

```bash
# Install dependencies
pip install -e .

# Or with development dependencies
pip install -e ".[dev]"
```

### Running the Server

```bash
# Run the MCP server
operational-support-server

# Or run directly
python -m bases.mcp.operational_support.core
```

### Environment Configuration

Create a `.env` file with the following variables:

```env
# Database Configuration
POSTGRES_URL=postgresql://user:password@localhost:5432/operational_db
CLICKHOUSE_URL=http://localhost:8123/operational_analytics
REDIS_URL=redis://localhost:6379/0

# Server Configuration
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# Security
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
```

## API Documentation

The server provides comprehensive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Architecture

### Database Schema

#### PostgreSQL (Operational Data)
- `inventory` - Product inventory tracking
- `suppliers` - Supplier information and performance
- `orders` - Order management and fulfillment
- `quality_control` - Quality inspection records

#### ClickHouse (Analytics)
- `inventory_analytics` - Inventory performance analytics
- `order_fulfillment_analytics` - Order fulfillment metrics
- `supplier_performance_analytics` - Supplier performance tracking

### Components

- **Core Service**: Main business logic implementation
- **Database Layer**: Data access and management
- **Cache Layer**: Redis-based caching for performance
- **Monitoring**: Metrics collection and health checks
- **Resilience**: Error handling and circuit breakers

## Testing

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

## Deployment

### Docker

```bash
# Build image
docker build -t operational-support-server .

# Run container
docker run -p 8000:8000 operational-support-server
```

### Kubernetes

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/
```

## Monitoring

The server provides comprehensive monitoring capabilities:

- **Health Checks**: `/health`, `/ready`, `/metrics`
- **Performance Metrics**: Response times, error rates, throughput
- **Business Metrics**: Inventory levels, order fulfillment rates, supplier performance
- **Alerting**: Configurable thresholds and notifications

## License

MIT License - see LICENSE file for details.
