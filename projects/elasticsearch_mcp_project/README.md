# Elasticsearch MCP Server

A comprehensive Model Context Protocol (MCP) server for Elasticsearch integration, providing advanced search operations, analytics, data indexing, and real-time monitoring capabilities.

## Features

### Business-Functional Tools
- **Product Search**: Advanced product search with filters, sorting, and faceted results
- **Customer Search**: Complex customer data queries with behavioral analysis
- **Order Search**: Order search with date ranges and status filters
- **Sales Analytics**: Comprehensive sales data analysis and aggregations
- **System Health Monitoring**: Real-time Elasticsearch cluster health monitoring
- **Index Optimization**: Performance optimization for Elasticsearch indexes
- **Backup & Restore**: Automated backup and restore operations for indices

### Technical Tools
- **Direct Query Execution**: Execute Elasticsearch queries directly
- **Configuration Management**: Update Elasticsearch configurations and settings
- **Metrics Synchronization**: Sync performance metrics from Elasticsearch
- **Analytics Processing**: Process and transform analytics data
- **Health Status**: Get comprehensive health status of all components
- **Performance Metrics**: Detailed performance metrics and analysis
- **System Status**: Complete system status and monitoring information

## Architecture

The Elasticsearch MCP Server follows a modular architecture with the following components:

### Core Components
- **Search Engine Service**: Handles all search operations and query building
- **Index Management Service**: Manages index operations, optimization, backup, and restore
- **Analytics Service**: Performs data analytics, aggregations, and insights generation
- **Monitoring Service**: Monitors system health, metrics collection, and alerting
- **Performance Service**: Performance monitoring, optimization, and bottleneck analysis

### Supporting Components
- **Database Manager**: Handles PostgreSQL operations for metadata storage
- **Cache Manager**: Redis-based caching for improved performance
- **Resilience Manager**: Error handling, retry logic, and circuit breakers

## Quick Start

### Prerequisites
- Python 3.11+
- Docker and Docker Compose
- Elasticsearch 8.x
- PostgreSQL 15+
- Redis 7+
- ClickHouse (optional, for analytics)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd mcp-platform
   ```

2. **Navigate to the project directory**:
   ```bash
   cd projects/elasticsearch_mcp_project
   ```

3. **Start the services**:
   ```bash
   docker-compose up -d
   ```

4. **Install dependencies**:
   ```bash
   pip install -e .
   ```

5. **Run the server**:
   ```bash
   python -m bases.mcp.elasticsearch.core
   ```

### Configuration

The server can be configured using environment variables:

```bash
# Elasticsearch Configuration
ELASTICSEARCH_URL=http://localhost:9200
ELASTICSEARCH_USERNAME=elastic
ELASTICSEARCH_PASSWORD=changeme

# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/elasticsearch_mcp

# Cache Configuration
REDIS_URL=redis://localhost:6379/0

# Server Configuration
ENVIRONMENT=development
LOG_LEVEL=INFO
```

## Usage Examples

### Search Products
```python
# Search for products with filters
result = await search_products(
    query="laptop",
    index_name="products",
    filters={"category": "electronics", "price_range": "500-1000"},
    size=20
)
```

### Analyze Sales Data
```python
# Perform sales analytics
result = await analyze_sales_data(
    index_name="orders",
    aggregation_type="date_histogram",
    time_period="30d",
    metrics=["sum", "avg", "count"]
)
```

### Monitor System Health
```python
# Monitor cluster health
result = await monitor_system_health(
    cluster_name="production",
    include_node_stats=True,
    include_index_stats=True
)
```

### Optimize Indexes
```python
# Optimize indexes for performance
result = await optimize_indexes(
    index_names=["products", "orders"],
    optimization_type="force_merge",
    max_num_segments=1
)
```

## API Documentation

### Business-Functional Tools

#### `search_products(query, index_name, filters, sort_by, size, from_)`
Search products with advanced filters and sorting.

**Parameters:**
- `query` (str): Search query string
- `index_name` (str): Elasticsearch index name (default: "products")
- `filters` (dict, optional): Additional filters to apply
- `sort_by` (str, optional): Field to sort by
- `size` (int): Number of results to return (default: 20)
- `from_` (int): Starting offset for pagination (default: 0)

**Returns:** Search results with relevance scores, aggregations, and pagination info.

#### `analyze_sales_data(index_name, aggregation_type, time_period, group_by, metrics)`
Perform sales analytics and aggregations.

**Parameters:**
- `index_name` (str): Elasticsearch index name (default: "orders")
- `aggregation_type` (str): Type of aggregation (default: "date_histogram")
- `time_period` (str): Time period for aggregation (default: "1d")
- `group_by` (list, optional): Fields to group by
- `metrics` (list): Metrics to calculate (default: ["sum", "avg", "count"])

**Returns:** Analytics results with aggregations, insights, and performance metrics.

### Technical Tools

#### `query_elasticsearch_data(query, index_name, query_type, limit)`
Query Elasticsearch data and status directly.

**Parameters:**
- `query` (str): Elasticsearch query to execute
- `index_name` (str): Index to query
- `query_type` (str): Type of query - search, count, explain (default: "search")
- `limit` (int): Maximum number of results (default: 100)

**Returns:** Query results with execution metadata and performance metrics.

## Monitoring and Observability

The server includes comprehensive monitoring capabilities:

### Metrics
- **Response Time Metrics**: P50, P95, P99 response times for each MCP tool
- **Error Rates**: 4xx and 5xx error rates by endpoint and error type
- **Database Performance**: Query execution times, connection pool utilization
- **Cache Performance**: Hit/miss ratios, cache eviction rates
- **Elasticsearch Metrics**: API response times, query performance, cluster health

### Health Checks
- **System Health**: Overall system health status
- **Component Health**: Individual component health (database, cache, Elasticsearch)
- **Cluster Health**: Elasticsearch cluster health and node status
- **Performance Health**: Performance metrics and bottleneck detection

### Alerting
- **Critical Alerts**: Response time > 200ms, Error rate > 5%, Elasticsearch API failures
- **Warning Alerts**: Response time > 100ms, Error rate > 2%, Cache hit rate < 80%
- **Info Alerts**: High request volume, New error patterns detected

## Development

### Running Tests
```bash
# Run all tests
pytest

# Run specific test categories
pytest test/unit/
pytest test/integration/
pytest test/performance/

# Run with coverage
pytest --cov=bases --cov=components --cov-report=html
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

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Deployment

### Docker Deployment
```bash
# Build image
docker build -t elasticsearch-mcp-server .

# Run container
docker run -p 8000:8000 \
  -e ELASTICSEARCH_URL=http://elasticsearch:9200 \
  -e DATABASE_URL=postgresql://postgres:password@postgres:5432/elasticsearch_mcp \
  elasticsearch-mcp-server
```

### Kubernetes Deployment
```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -l app=elasticsearch-mcp-server

# View logs
kubectl logs -l app=elasticsearch-mcp-server
```

## Performance Optimization

### Caching Strategy
- **Query Results**: Cache search results for 5 minutes
- **Analytics Results**: Cache analytics results for 10 minutes
- **Health Status**: Cache health status for 30 seconds
- **Configuration**: Cache configuration data for 1 hour

### Database Optimization
- **Connection Pooling**: Configured for high concurrency
- **Query Optimization**: Indexed queries and prepared statements
- **Batch Operations**: Batch insert/update operations for better performance

### Elasticsearch Optimization
- **Index Optimization**: Regular force merge operations
- **Query Optimization**: Optimized search queries and analyzers
- **Cluster Monitoring**: Proactive cluster health monitoring

## Security

### Authentication
- **API Keys**: Elasticsearch API key authentication
- **Basic Auth**: Username/password authentication
- **JWT Tokens**: Token-based authentication for API access

### Data Protection
- **Encryption**: TLS 1.3 for data in transit
- **Data Anonymization**: Anonymized data for analytics
- **Access Control**: Role-based access control (RBAC)

### Audit Logging
- **Query Logging**: All Elasticsearch queries are logged
- **Access Logging**: API access and authentication events
- **Error Logging**: Comprehensive error logging with correlation IDs

## Troubleshooting

### Common Issues

#### Connection Issues
```bash
# Check Elasticsearch connectivity
curl -X GET "localhost:9200/_cluster/health?pretty"

# Check database connectivity
psql -h localhost -U postgres -d elasticsearch_mcp -c "SELECT 1;"

# Check Redis connectivity
redis-cli ping
```

#### Performance Issues
```bash
# Check system metrics
curl -X GET "localhost:8000/metrics"

# Check health status
curl -X GET "localhost:8000/health"

# Check performance recommendations
curl -X GET "localhost:8000/performance-recommendations"
```

### Logs
```bash
# View application logs
docker logs elasticsearch-mcp-server

# View Elasticsearch logs
docker logs elasticsearch-mcp-elasticsearch

# View database logs
docker logs elasticsearch-mcp-postgres
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation
- Review the troubleshooting guide

## Changelog

### Version 1.0.0
- Initial release
- Core search functionality
- Analytics and monitoring
- Index management
- Performance optimization
- Comprehensive testing suite
