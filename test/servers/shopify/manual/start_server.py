#!/usr/bin/env python3
"""
Manual Shopify MCP Server Startup Script

This script starts the Shopify MCP Server for manual testing and development.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.shopify.core import create_app, main

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def start_server():
    """Start the Shopify MCP Server."""
    try:
        logger.info("Starting Shopify MCP Server...")
        logger.info("Server will be available at: http://localhost:8001")
        logger.info("MCP endpoint: http://localhost:8001/mcp")
        logger.info("Health check: http://localhost:8001/health")
        logger.info("Press Ctrl+C to stop the server")
        
        # Start the server
        main()
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
