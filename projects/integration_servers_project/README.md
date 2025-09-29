# Integration Servers MCP Server

A comprehensive MCP server for third-party platform integrations, providing tools for e-commerce platforms, payment processors, shipping providers, and other external services.

## Features

- **E-commerce Platform Integration**: Connect with major e-commerce platforms (Shopify, WooCommerce, Magento, etc.)
- **Payment Processor Integration**: Integrate with payment systems (Stripe, PayPal, Square, etc.)
- **Shipping Provider Integration**: Connect with shipping and logistics providers (FedEx, UPS, DHL, etc.)
- **Third-party Service Integration**: Integrate with various external services and APIs
- **Data Synchronization**: Real-time data synchronization across integrated platforms
- **Webhook Management**: Manage webhook integrations and events
- **Comprehensive Analytics**: Integration performance analytics and reporting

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
integration-servers-server

# Or with uvicorn directly
uvicorn bases.mcp.integration_servers.core:create_app --host 0.0.0.0 --port 8000
```

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=integration_servers
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# ClickHouse Configuration
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=8123
CLICKHOUSE_DB=integration_analytics

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Integration API Keys
SHOPIFY_API_KEY=your_shopify_api_key
SHOPIFY_API_SECRET=your_shopify_api_secret
STRIPE_API_KEY=your_stripe_api_key
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_CLIENT_SECRET=your_paypal_client_secret
```

## API Documentation

The server provides both business-functional and technical MCP tools:

### Business-Functional Tools

- `integrate_ecommerce_platforms()`: Integrate with major e-commerce platforms
- `integrate_payment_processors()`: Integrate with payment processing systems
- `integrate_shipping_providers()`: Integrate with shipping and logistics providers
- `sync_platform_data()`: Synchronize data across integrated platforms
- `manage_integration_webhooks()`: Manage webhook integrations and events

### Technical Tools

- `query_integration_data()`: Query integration data and status
- `update_integration_config()`: Update integration configurations
- `sync_integration_metrics()`: Synchronize integration performance metrics
- `process_integration_analytics()`: Process integration analytics and reporting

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
black bases/ components/ test/

# Sort imports
isort bases/ components/ test/

# Lint code
ruff check bases/ components/ test/

# Type checking
mypy bases/ components/
```

## Architecture

The Integration Servers MCP server follows the Polylith architecture pattern:

- **Base**: MCP server entry point in `bases/mcp/integration_servers/`
- **Components**: Business logic in `components/mcp/integration_servers/`
- **Project**: Deployment configuration in `projects/integration_servers_project/`

## License

This project is licensed under the MIT License - see the LICENSE file for details.
