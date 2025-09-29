#!/usr/bin/env python3
"""
Customer Intelligence MCP Server Startup Script
Manual testing script for starting the Customer Intelligence MCP Server.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.customer_intelligence.core import CustomerIntelligenceMCPServer
from components.mcp.customer_intelligence.database import DatabaseConfig
from components.mcp.customer_intelligence.cache import CacheConfig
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

logger = structlog.get_logger(__name__)


async def start_server():
    """Start the Customer Intelligence MCP Server."""
    try:
        logger.info("Starting Customer Intelligence MCP Server")
        
        # Initialize database configuration
        db_config = DatabaseConfig(
            host="localhost",
            port=5432,
            database="customer_intelligence",
            username="postgres",
            password="password"
        )
        
        # Initialize cache configuration
        cache_config = CacheConfig(
            host="localhost",
            port=6379,
            database=0,
            password=""
        )
        
        # Create MCP server instance
        server = CustomerIntelligenceMCPServer(
            db_config=db_config,
            cache_config=cache_config
        )
        
        # Start the server
        await server.start()
        
        logger.info("Customer Intelligence MCP Server started successfully")
        logger.info("Server running on http://localhost:8000")
        logger.info("Health check: http://localhost:8000/health")
        logger.info("MCP endpoint: http://localhost:8000/mcp")
        logger.info("Press Ctrl+C to stop the server")
        
        # Keep the server running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down Customer Intelligence MCP Server")
            await server.stop()
            logger.info("Server stopped successfully")
            
    except Exception as e:
        logger.error("Failed to start Customer Intelligence MCP Server", error=str(e))
        sys.exit(1)


def main():
    """Main entry point."""
    print("🧪 Customer Intelligence MCP Server - Manual Testing")
    print("=" * 60)
    print("Starting server for manual testing...")
    print("Server will be available at: http://localhost:8000")
    print("MCP endpoint: http://localhost:8000/mcp")
    print("Health check: http://localhost:8000/health")
    print("=" * 60)
    print()
    
    try:
        asyncio.run(start_server())
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
