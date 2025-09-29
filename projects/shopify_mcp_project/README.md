# Shopify MCP Server

A comprehensive Model Context Protocol (MCP) server for Shopify e-commerce platform integration, providing business-functional and technical tools for managing products, orders, customers, inventory, and webhooks.

## Features

### Business-Functional Tools
- **Product Management**: Create, update, retrieve, and delete products in Shopify stores
- **Order Processing**: Process orders, handle fulfillment, and manage order status
- **Customer Management**: Manage customer data, search customers, and handle customer operations
- **Inventory Management**: Sync inventory levels, update stock, and track product variants
- **Webhook Management**: Setup and manage webhooks for real-time event notifications

### Technical Tools
- **Data Querying**: Execute custom SQL queries on Shopify data
- **Configuration Management**: Update store configurations and settings
- **Metrics Synchronization**: Sync performance metrics and analytics data
- **Analytics Processing**: Process business analytics and generate insights
- **Health Monitoring**: Monitor system health and performance

## Architecture

The Shopify MCP Server follows a Polylith architecture pattern:

- **Base**: `bases/mcp/shopify/` - MCP server implementation
- **Components**: `components/mcp/shopify/` - Business logic components
- **Project**: `projects/shopify_mcp_project/` - Deployment configuration

### Database Integration
- **PostgreSQL**: Relational data storage for Shopify stores, products, orders, customers
- **ClickHouse**: Analytics data storage for performance metrics and business intelligence
- **Redis**: Caching and real-time data processing

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- ClickHouse 23.8+
- Redis 7+

### Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd mcp-platform
   ```

2. **Install dependencies**:
   ```bash
   cd projects/shopify_mcp_project
   pip install -e .
   ```

3. **Set up environment variables**:
   ```bash
   export DATABASE_URL="postgresql://shopify:password@localhost:5432/shopify_db"
   export CLICKHOUSE_URL="http://localhost:8123"
   export REDIS_URL="redis://localhost:6379"
   export LOG_LEVEL="INFO"
   ```

4. **Initialize databases**:
   ```bash
   # PostgreSQL
   psql -U shopify -d shopify_db -f sql/init.sql
   
   # ClickHouse
   clickhouse-client < sql/clickhouse_init.sql
   ```

5. **Run the server**:
   ```bash
   python -m bases.mcp.shopify.core
   ```

## Docker Deployment

### Using Docker Compose

1. **Start all services**:
   ```bash
   docker-compose up -d
   ```

2. **Check service status**:
   ```bash
   docker-compose ps
   ```

3. **View logs**:
   ```bash
   docker-compose logs shopify-mcp-server
   ```

### Services Included
- **shopify-mcp-server**: Main MCP server (port 8001)
- **postgres**: PostgreSQL database (port 5433)
- **clickhouse**: ClickHouse analytics database (port 8124)
- **redis**: Redis cache (port 6380)
- **prometheus**: Metrics collection (port 9090)
- **grafana**: Monitoring dashboard (port 3001)

## API Usage

### MCP Tools

#### Product Management
```python
# Create a product
await create_shopify_product(
    store_id="store-uuid",
    product_data={
        "title": "Test Product",
        "description": "Product description",
        "price": "19.99",
        "sku": "TEST-001"
    }
)

# Update a product
await update_shopify_product(
    store_id="store-uuid",
    product_id=12345,
    product_data={"title": "Updated Product"}
)

# Get a product
await get_shopify_product(
    store_id="store-uuid",
    product_id=12345
)

# Delete a product
await delete_shopify_product(
    store_id="store-uuid",
    product_id=12345
)
```

#### Order Processing
```python
# Process orders
await process_shopify_orders(
    store_id="store-uuid",
    operation="update",
    order_id=12345,
    order_data={"status": "fulfilled"}
)
```

#### Customer Management
```python
# Manage customers
await manage_shopify_customers(
    store_id="store-uuid",
    operation="create",
    customer_data={
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com"
    }
)
```

#### Inventory Management
```python
# Sync inventory
await sync_shopify_inventory(
    store_id="store-uuid",
    inventory_data={"product_ids": [12345, 67890]}
)
```

#### Webhook Management
```python
# Setup webhooks
await setup_shopify_webhooks(
    store_id="store-uuid",
    operation="create",
    webhook_data={
        "topic": "orders/create",
        "address": "https://example.com/webhook",
        "format": "json"
    }
)
```

### Technical Tools

#### Data Querying
```python
# Query Shopify data
await query_shopify_data(
    query="SELECT * FROM shopify_products WHERE status = 'active'",
    store_id="store-uuid",
    limit=100
)
```

#### Metrics Synchronization
```python
# Sync metrics
await sync_shopify_metrics(
    store_id="store-uuid",
    start_date="2024-01-01",
    end_date="2024-01-31",
    metric_types=["sales", "orders"],
    aggregation_level="daily"
)
```

#### Analytics Processing
```python
# Process analytics
await process_shopify_analytics(
    analysis_type="sales_trends",
    store_id="store-uuid",
    start_date="2024-01-01",
    end_date="2024-01-31",
    include_forecast=True
)
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://shopify:password@localhost:5432/shopify_db` |
| `CLICKHOUSE_URL` | ClickHouse connection string | `http://localhost:8123` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `ENVIRONMENT` | Environment name | `development` |

### Database Configuration

The server uses a multi-database architecture:

- **PostgreSQL**: Stores relational data (stores, products, orders, customers, webhooks)
- **ClickHouse**: Stores analytics data (metrics, performance data, business intelligence)
- **Redis**: Provides caching and real-time data processing

## Monitoring

### Health Checks

- **Health Status**: `GET /health` - Overall system health
- **Metrics**: `GET /metrics` - Performance metrics
- **System Status**: `GET /status` - Complete system status

### Monitoring Stack

- **Prometheus**: Metrics collection and storage
- **Grafana**: Monitoring dashboards and visualization
- **Structured Logging**: JSON-formatted logs with correlation IDs

### Key Metrics

- Response times (P50, P95, P99)
- Error rates and success rates
- Database performance
- Cache hit/miss ratios
- Business metrics (orders, revenue, customers)

## Testing

### Run Tests

```bash
# Unit tests
pytest test/bases/mcp/shopify/
pytest test/components/mcp/shopify/

# Integration tests
pytest test/integration/shopify/

# All tests with coverage
pytest --cov=components.mcp.shopify --cov=bases.mcp.shopify
```

### Test Categories

- **Unit Tests**: Individual component testing
- **Integration Tests**: Database and service integration
- **End-to-End Tests**: Complete workflow testing
- **Performance Tests**: Load and stress testing

## Development

### Project Structure

```
projects/shopify_mcp_project/
├── pyproject.toml          # Project dependencies
├── Dockerfile              # Container configuration
├── docker-compose.yml      # Multi-service deployment
├── sql/
│   ├── init.sql           # PostgreSQL schema
│   └── clickhouse_init.sql # ClickHouse schema
├── monitoring/
│   ├── prometheus.yml     # Prometheus configuration
│   └── grafana/           # Grafana dashboards
└── README.md              # This file
```

### Adding New Features

1. **Business Logic**: Add to `components/mcp/shopify/`
2. **MCP Tools**: Add to `bases/mcp/shopify/core.py`
3. **Database Schema**: Update SQL files in `sql/`
4. **Tests**: Add corresponding test files
5. **Documentation**: Update this README

## Security

### Authentication
- JWT token-based authentication
- Role-based access control (RBAC)
- API key management

### Data Protection
- AES-256 encryption for data at rest
- TLS 1.3 for data in transit
- Secure credential storage
- Webhook signature verification

### Privacy
- Data anonymization for analytics
- GDPR compliance features
- Audit logging and tracking

## Performance

### Optimization Features
- Connection pooling for databases
- Redis caching layer
- Async/await patterns
- Rate limiting and retry mechanisms
- Circuit breaker pattern

### Performance Targets
- Sub-100ms response times for critical operations
- 99.9% uptime SLA
- Horizontal scaling support
- Auto-scaling based on load

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check database URLs and credentials
   - Verify database services are running
   - Check network connectivity

2. **Shopify API Errors**
   - Verify store credentials and access tokens
   - Check API rate limits
   - Validate webhook URLs

3. **Performance Issues**
   - Monitor database query performance
   - Check Redis cache hit rates
   - Review application logs

### Logs

```bash
# View application logs
docker-compose logs shopify-mcp-server

# View database logs
docker-compose logs postgres
docker-compose logs clickhouse

# View monitoring logs
docker-compose logs prometheus
docker-compose logs grafana
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the troubleshooting guide
- Contact the development team
