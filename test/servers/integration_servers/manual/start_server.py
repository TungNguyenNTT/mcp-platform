#!/usr/bin/env python3
"""
Integration Servers MCP Server - Manual Testing Startup Script

This script starts the Integration Servers MCP server for manual testing.
It includes health checks and proper error handling.
"""

import asyncio
import sys
import time
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.integration_servers.core import IntegrationServersMCPServer
import structlog

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


async def start_server():
    """Start the Integration Servers MCP server."""
    try:
        logger.info("Starting Integration Servers MCP Server...")
        
        # Create the MCP server
        server = IntegrationServersMCPServer()
        
        # Start the server
        logger.info("Server starting on port 8000...")
        await server.start()
        
        logger.info("✅ Integration Servers MCP Server started successfully!")
        logger.info("🌐 Server URL: http://localhost:8000")
        logger.info("🔧 MCP Endpoint: http://localhost:8000/mcp")
        logger.info("📊 Health Check: http://localhost:8000/health")
        logger.info("📈 Metrics: http://localhost:8000/metrics")
        logger.info("")
        logger.info("🔍 Testing Instructions:")
        logger.info("1. Use MCP Inspector: npx @modelcontextprotocol/inspector")
        logger.info("2. Select 'Streamable HTTP' transport")
        logger.info("3. Enter URL: http://localhost:8000/mcp")
        logger.info("4. Click Connect and test individual tools")
        logger.info("")
        logger.info("🛑 Press Ctrl+C to stop the server")
        
        # Keep the server running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("🛑 Shutting down server...")
            await server.stop()
            logger.info("✅ Server stopped successfully")
            
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        sys.exit(1)


def main():
    """Main entry point."""
    print("🚀 Integration Servers MCP Server - Manual Testing")
    print("=" * 50)
    
    try:
        asyncio.run(start_server())
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
