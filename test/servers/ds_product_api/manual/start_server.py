#!/usr/bin/env python3
"""
DS Product API MCP Server - Manual Start Script
Start the DS Product API MCP server for testing and development.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.ds_product_api.core import create_app, main

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def start_server():
    """Start the DS Product API MCP server."""
    try:
        logger.info("Starting DS Product API MCP Server...")
        logger.info("Server will be available at: http://localhost:8000")
        logger.info("MCP endpoint: http://localhost:8000/mcp")
        logger.info("Health check: http://localhost:8000/health")
        logger.info("API docs: http://localhost:8000/docs")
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
