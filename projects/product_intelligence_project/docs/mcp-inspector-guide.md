# MCP Inspector Testing Guide

This guide provides project-specific MCP Inspector testing for the Product Intelligence MCP Server.

## Overview

The MCP Inspector (`@modelcontextprotocol/inspector`) is a web-based tool for testing and debugging MCP (Model Context Protocol) servers. It provides an interactive interface to explore server capabilities, test tools, and monitor server behavior.

## Comprehensive Testing Documentation

For complete MCP Inspector testing procedures and standards, see:
- [Comprehensive Manual Testing Standards](../../../docs/testing/COMPREHENSIVE_MANUAL_TESTING_STANDARDS.md)
- [Manual Testing Examples](../../../docs/testing/MANUAL_TESTING_EXAMPLES.md)
- [Comprehensive Testing Guide](../../../docs/testing/COMPREHENSIVE_TESTING_GUIDE.md)

## Prerequisites

1. **Node.js**: Ensure Node.js version 18.0.0 or higher is installed
2. **Python Environment**: The MCP server should be properly set up with all dependencies

## Quick Start

### 1. Start the MCP Server

```bash
# Development/Testing (Recommended)
uv run python test/servers/product_intelligence/manual/start_server.py

# Production
uv run python projects/product_intelligence_project/start_mcp_server.py
```

The server will start on `http://localhost:8000` with the MCP endpoint at `http://localhost:8000/mcp`.

### 2. Launch MCP Inspector

In a new terminal window:

```bash
npx @modelcontextprotocol/inspector
```

This will:
- Start the MCP Inspector proxy server
- Open your default web browser
- Display a session token and pre-filled URL

### 3. Connect to the MCP Server

In the MCP Inspector interface:

1. **Transport Type**: Select "Streamable HTTP"
2. **Server URL**: Enter `http://localhost:8000/mcp`
3. **Click "Connect"**

## Available Tools

The Product Intelligence MCP Server exposes the following tools:

### Business-Functional Tools

1. **get_product_details**
   - Get complete product information with market context and AI-powered insights
   - Parameters: `product_id` (string)

2. **analyze_product_performance**
   - Analyze product performance metrics and provide insights
   - Parameters: `product_id` (string), `time_period` (string, default: "30d")

3. **find_product_opportunities**
   - Find new product opportunities based on market analysis
   - Parameters: `category` (string, optional), `limit` (integer, default: 10)

4. **compare_products**
   - Compare multiple products side-by-side
   - Parameters: `product_ids` (array of strings)

5. **predict_product_success**
   - Predict product success using AI/ML models
   - Parameters: `product_data` (object)

6. **get_market_trends**
   - Get current market trends and insights
   - Parameters: `category` (string, optional), `time_period` (string, default: "30d")

7. **search_products**
   - Search for products with advanced filtering
   - Parameters: `query` (string), `filters` (object, optional)

8. **get_product_recommendations**
   - Get AI-powered product recommendations
   - Parameters: `user_preferences` (object), `limit` (integer, default: 5)

### Technical Tools

9. **get_metrics_summary**
   - Get performance metrics summary
   - Parameters: None

10. **get_health_status**
    - Get system health status
    - Parameters: None

11. **get_alerts**
    - Get current system alerts
    - Parameters: `severity` (string, optional)

12. **get_system_status**
    - Get comprehensive system status
    - Parameters: None

13. **get_performance_recommendations**
    - Get performance optimization recommendations
    - Parameters: None

## Testing Examples

### Example 1: Get Product Details

1. In MCP Inspector, go to the "Tools" tab
2. Select "get_product_details"
3. Enter parameters:
   ```json
   {
     "product_id": "test-product-123"
   }
   ```
4. Click "Execute"
5. Review the response for product information, market context, and AI insights

### Example 2: Analyze Product Performance

1. Select "analyze_product_performance"
2. Enter parameters:
   ```json
   {
     "product_id": "test-product-123",
     "time_period": "30d"
   }
   ```
3. Execute and review performance metrics and insights

### Example 3: Find Product Opportunities

1. Select "find_product_opportunities"
2. Enter parameters:
   ```json
   {
     "category": "electronics",
     "limit": 5
   }
   ```
3. Execute to see market opportunities

## Troubleshooting

### Common Issues

1. **Connection Failed**
   - Ensure the MCP server is running on `http://localhost:8000`
   - Check that the URL is exactly `http://localhost:8000/mcp`
   - Verify the transport type is "Streamable HTTP"

2. **Tool Execution Errors**
   - Check the server logs for detailed error messages
   - Ensure all required parameters are provided
   - Verify parameter types match the expected schema

3. **Session Issues**
   - The MCP server uses session-based communication
   - If you encounter session errors, refresh the MCP Inspector page
   - Restart the MCP server if needed

### Debug Mode

To run the MCP server in debug mode with more verbose logging:

```bash
# Set debug environment variable
export LOG_LEVEL=DEBUG

# Start the server
uv run python projects/product_intelligence_project/start_mcp_server.py
```

### Server Logs

Monitor the server logs in the terminal where you started the MCP server. The logs will show:
- Incoming MCP protocol requests
- Tool execution details
- Error messages and stack traces
- Performance metrics

## Advanced Configuration

### Custom Port

To run the MCP server on a different port:

```bash
# Modify the start_mcp_server.py file or use environment variable
export MCP_SERVER_PORT=9000
uv run python projects/product_intelligence_project/start_mcp_server.py
```

### Environment Variables

The MCP server supports various environment variables for configuration:

```bash
# Database configuration
export DATABASE_URL="postgresql+asyncpg://user:password@localhost:5432/db"
export CLICKHOUSE_URL="clickhouse://user:password@localhost:8123/analytics"
export REDIS_URL="redis://localhost:6379/0"

# Logging configuration
export LOG_LEVEL="INFO"

# Server configuration
export MCP_SERVER_HOST="0.0.0.0"
export MCP_SERVER_PORT="8000"
```

## Integration with Other Tools

### MCP Client Libraries

The MCP server can also be tested using MCP client libraries:

```python
# Example Python MCP client
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp_server():
    async with stdio_client(StdioServerParameters(
        command="uv",
        args=["run", "python", "projects/product_intelligence_project/start_mcp_server.py"]
    )) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            
            # List available tools
            tools = await session.list_tools()
            print(f"Available tools: {[tool.name for tool in tools.tools]}")
            
            # Call a tool
            result = await session.call_tool("get_product_details", {
                "product_id": "test-product-123"
            })
            print(f"Tool result: {result}")

asyncio.run(test_mcp_server())
```

## Security Considerations

- The MCP Inspector is designed for local testing and development
- Do not expose the MCP server to untrusted networks in production
- Use proper authentication and authorization in production environments
- Monitor server logs for any suspicious activity

## Next Steps

After testing with MCP Inspector:

1. **Integration Testing**: Test the server with your actual MCP client applications
2. **Performance Testing**: Use load testing tools to verify server performance
3. **Production Deployment**: Follow the deployment guide for production setup
4. **Monitoring**: Set up proper monitoring and alerting for production use

## Support

For issues or questions:

1. Check the server logs for error details
2. Review the API documentation in `docs/api-documentation.md`
3. Consult the deployment guide in `docs/deployment-guide.md`
4. Check the project README for general information
