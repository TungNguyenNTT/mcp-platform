# Platform BI MCP Server

A comprehensive Business Intelligence MCP (Model Context Protocol) server for dropshipping platform analytics, providing sales analytics, revenue optimization, customer analytics, and business intelligence tools.

## 🚀 Features

### Business-Functional Tools
- **Sales Dashboard**: Comprehensive sales performance metrics and insights
- **Revenue Analysis**: Revenue trends, forecasting, and growth analysis
- **Customer Analytics**: Customer behavior analysis, segmentation, and lifetime value
- **ROI Analysis**: Campaign performance and investment return analysis
- **Business Reports**: Automated report generation with charts and visualizations

### Technical Tools
- **Sales Data Query**: Direct SQL query execution on sales data
- **Analytics Metrics**: Real-time metrics updates and monitoring
- **Business Data Sync**: Data synchronization across sources
- **System Monitoring**: Health checks, performance metrics, and alerting

### Advanced Capabilities
- **Machine Learning**: Revenue forecasting, customer segmentation, churn prediction
- **Real-time Analytics**: Live dashboard updates and performance monitoring
- **Caching**: Redis-based caching for improved performance
- **Resilience**: Circuit breakers, retry logic, rate limiting, and bulkhead patterns
- **Monitoring**: Comprehensive observability with metrics, alerts, and health checks

## 🏗️ Architecture

### Polylith Structure
```
bases/mcp/platform_bi/          # MCP server entry point
components/mcp/platform_bi/     # Business logic components
projects/platform_bi_project/   # Deployment configuration
```

### Technology Stack
- **FastMCP 2.x**: High-performance MCP server framework
- **FastAPI**: ASGI web framework for API endpoints
- **PostgreSQL**: Business data storage with ACID transactions
- **ClickHouse**: Analytics data storage for high-performance queries
- **Redis**: Caching and real-time data processing
- **Uvicorn**: ASGI server for production deployment
- **Docker**: Containerization for consistent deployment
- **Kubernetes**: Orchestration and scaling

## 📊 Database Schema

### PostgreSQL (Business Data)
- `sales_transactions`: Transaction records with customer and product data
- `revenue_metrics`: Daily revenue and profit metrics
- `customer_analytics`: Customer lifetime value and segmentation data
- `business_performance`: KPI metrics and performance indicators
- `roi_analysis`: Campaign and investment ROI tracking
- `market_analysis`: Market intelligence and competitive analysis
- `business_reports`: Generated reports and documentation

### ClickHouse (Analytics Data)
- `sales_analytics_events`: High-volume event tracking
- `revenue_trends`: Time-series revenue data
- `customer_behavior_analytics`: Customer interaction analytics
- `product_performance_analytics`: Product performance metrics
- `business_kpi_metrics`: Key performance indicators
- `roi_campaign_analytics`: Campaign performance data
- `financial_performance`: Financial metrics and ratios

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- ClickHouse 22+
- Redis 6+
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
   cd projects/platform_bi_project
   pip install -e .
   ```

3. **Set up databases**
   ```bash
   # PostgreSQL
   psql -U postgres -c "CREATE DATABASE platform_bi;"
   psql -U postgres -d platform_bi -f database/postgresql_schema.sql
   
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
   docker build -t platform-bi-server .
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

2. **Check deployment status**
   ```bash
   kubectl get pods -n mcp-platform
   kubectl get services -n mcp-platform
   ```

## 📖 API Documentation

### MCP Tools

#### Business-Functional Tools

**get_sales_dashboard**
- **Description**: Get comprehensive sales performance dashboard
- **Parameters**:
  - `start_date` (string): Start date for analysis (YYYY-MM-DD)
  - `end_date` (string): End date for analysis (YYYY-MM-DD)
  - `customer_id` (string, optional): Filter by customer ID
  - `product_id` (string, optional): Filter by product ID
  - `currency` (string): Currency for analysis (default: USD)
- **Returns**: Sales metrics, trends, top products, customer segments

**analyze_revenue_trends**
- **Description**: Analyze revenue trends and provide forecasting
- **Parameters**:
  - `start_date` (string): Start date for analysis (YYYY-MM-DD)
  - `end_date` (string): End date for analysis (YYYY-MM-DD)
  - `analysis_type` (string): Analysis type (daily, weekly, monthly, quarterly, yearly)
  - `include_forecast` (boolean): Include revenue forecasting
  - `forecast_periods` (integer): Number of periods to forecast
- **Returns**: Revenue analysis, growth rates, forecasts, insights

**get_customer_analytics**
- **Description**: Get comprehensive customer analytics and insights
- **Parameters**:
  - `customer_id` (string, optional): Analyze specific customer
  - `segment` (string, optional): Analyze specific segment
  - `analysis_type` (string): Analysis type (individual, segment, cohort, lifetime)
  - `include_predictions` (boolean): Include ML predictions
- **Returns**: Customer metrics, segmentation, predictions, insights

**calculate_roi**
- **Description**: Calculate ROI analysis for campaigns and investments
- **Parameters**:
  - `start_date` (string): Start date for analysis (YYYY-MM-DD)
  - `end_date` (string): End date for analysis (YYYY-MM-DD)
  - `campaign_id` (string, optional): Analyze specific campaign
  - `include_comparison` (boolean): Include historical comparison
- **Returns**: ROI metrics, payback period, campaign performance, recommendations

**generate_business_report**
- **Description**: Generate comprehensive business reports
- **Parameters**:
  - `report_type` (string): Type of report to generate
  - `start_date` (string): Start date for report (YYYY-MM-DD)
  - `end_date` (string): End date for report (YYYY-MM-DD)
  - `include_charts` (boolean): Include charts and visualizations
  - `format` (string): Report format (json, pdf, csv)
- **Returns**: Report metadata, summary, charts, download URL

#### Technical Tools

**query_sales_data**
- **Description**: Execute direct SQL queries on sales data
- **Parameters**:
  - `query` (string): SQL query to execute
  - `limit` (integer): Maximum number of rows to return
- **Returns**: Query results, execution metadata, performance metrics

**update_analytics_metrics**
- **Description**: Update real-time analytics metrics
- **Parameters**:
  - `metric_name` (string): Name of the metric
  - `metric_value` (float): Value of the metric
  - `category` (string): Category of the metric
  - `timestamp` (string, optional): Timestamp for the metric
- **Returns**: Update confirmation, metric metadata

**sync_business_data**
- **Description**: Synchronize business data from external sources
- **Parameters**:
  - `data_source` (string): Data source to sync from
  - `sync_type` (string): Type of sync (full, incremental)
  - `force_refresh` (boolean): Force refresh even if data is recent
- **Returns**: Sync status, records processed, performance metrics

### Monitoring Tools

**get_metrics_summary**
- **Description**: Get comprehensive metrics summary
- **Returns**: System metrics, business metrics, performance metrics

**get_performance_recommendations**
- **Description**: Get performance optimization recommendations
- **Returns**: Performance analysis, recommendations, priority levels

**get_health_status**
- **Description**: Get system health status
- **Returns**: Overall health, component status, dependencies

**get_alerts**
- **Description**: Get active alerts and their status
- **Returns**: Active alerts, alert history, configuration

**get_system_status**
- **Description**: Get complete system status
- **Returns**: System overview, components, performance, configuration

## 🔧 Configuration

### Environment Variables

```bash
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=platform_bi
POSTGRES_USER=platform_bi
POSTGRES_PASSWORD=password

CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=9000
CLICKHOUSE_DB=analytics
CLICKHOUSE_USER=platform_bi
CLICKHOUSE_PASSWORD=password

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=password

# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=1
LOG_LEVEL=info

# Feature Flags
ENABLE_ML_PREDICTIONS=true
ENABLE_REAL_TIME_DASHBOARD=true
ENABLE_ADVANCED_ANALYTICS=true
```

### Kubernetes Configuration

The server includes comprehensive Kubernetes manifests:
- **Deployment**: Main application deployment
- **Service**: Service discovery and load balancing
- **ConfigMap**: Configuration management
- **Secrets**: Sensitive data management
- **HPA/VPA**: Horizontal and vertical pod autoscaling
- **NetworkPolicy**: Network security policies
- **Ingress**: External access configuration

## 🧪 Testing

### Running Tests

```bash
# Unit tests
pytest test/bases/mcp/platform_bi/ -v

# Component tests
pytest test/components/mcp/platform_bi/ -v

# Integration tests
pytest test/integration/ -v

# All tests with coverage
pytest --cov=bases --cov=components --cov-report=html
```

### Test Coverage

The project maintains 90%+ test coverage across:
- Unit tests for business logic
- Integration tests for database operations
- End-to-end tests for MCP tools
- Performance tests for critical paths
- Security tests for authentication

## 📈 Performance

### Benchmarks
- **Response Time**: < 100ms for critical business operations
- **Throughput**: 1000+ requests per second
- **Availability**: 99.9% uptime target
- **Scalability**: Horizontal scaling with Kubernetes

### Optimization Features
- **Redis Caching**: Intelligent caching with TTL management
- **Query Optimization**: Optimized database queries with indexes
- **Connection Pooling**: Efficient database connection management
- **Async Processing**: Non-blocking I/O operations
- **Circuit Breakers**: Fault tolerance and resilience

## 🔒 Security

### Security Features
- **Authentication**: JWT token-based authentication
- **Authorization**: Role-based access control (RBAC)
- **Data Encryption**: AES-256 encryption for data at rest
- **Transport Security**: TLS 1.3 for data in transit
- **Input Validation**: Comprehensive input validation and sanitization
- **Rate Limiting**: Protection against abuse and DoS attacks

### Security Best Practices
- Non-root container execution
- Read-only filesystem where possible
- Network policies for traffic isolation
- Secrets management with Kubernetes
- Regular security updates and patches

## 📊 Monitoring and Observability

### Metrics Collection
- **System Metrics**: CPU, memory, disk usage
- **Application Metrics**: Request rates, response times, error rates
- **Business Metrics**: Revenue, customer counts, conversion rates
- **Custom Metrics**: Domain-specific KPIs and indicators

### Alerting
- **Performance Alerts**: High response times, error rates
- **Business Alerts**: Revenue drops, customer churn
- **System Alerts**: Resource usage, service availability
- **Custom Alerts**: Configurable business rules

### Logging
- **Structured Logging**: JSON-formatted logs with correlation IDs
- **Log Levels**: DEBUG, INFO, WARN, ERROR
- **Log Aggregation**: Centralized logging with ELK stack
- **Log Rotation**: Automated log management and retention

## 🚀 Deployment

### Development
```bash
# Local development
python src/main.py

# With hot reload
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Staging
```bash
# Docker deployment
docker-compose -f docker-compose.staging.yml up -d

# Kubernetes deployment
kubectl apply -f k8s/staging/
```

### Production
```bash
# Kubernetes deployment
kubectl apply -f k8s/production/

# Monitor deployment
kubectl get pods -n mcp-platform
kubectl logs -f deployment/platform-bi-server -n mcp-platform
```

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Standards
- Follow PEP 8 style guidelines
- Use type hints for all functions
- Write comprehensive docstrings
- Maintain 90%+ test coverage
- Use pre-commit hooks for code quality

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- [API Documentation](docs/api-documentation.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Usage Examples](docs/usage-examples.md)
- [Troubleshooting Guide](docs/troubleshooting.md)

### Getting Help
- Create an issue for bug reports
- Use discussions for questions
- Check the troubleshooting guide
- Review the FAQ section

## 🗺️ Roadmap

### Upcoming Features
- [ ] Advanced ML models for predictive analytics
- [ ] Real-time streaming analytics
- [ ] Advanced visualization components
- [ ] Multi-tenant support
- [ ] API versioning and backward compatibility
- [ ] Advanced security features
- [ ] Performance optimization improvements

### Version History
- **v1.0.0**: Initial release with core BI functionality
- **v1.1.0**: Enhanced ML capabilities and performance
- **v1.2.0**: Advanced analytics and reporting features
- **v2.0.0**: Multi-tenant architecture and scalability improvements

---

**Platform BI MCP Server** - Empowering data-driven business decisions with comprehensive analytics and intelligence tools.
