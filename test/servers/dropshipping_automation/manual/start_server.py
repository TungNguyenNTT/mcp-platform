#!/usr/bin/env python3
"""
Manual startup script for Dropshipping Automation MCP Server
Used for testing with LangGraph dev server and MCP Inspector
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.dropshipping_automation.core import DropshippingAutomationMCPServer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("dropshipping_automation_server.log")
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Start the Dropshipping Automation MCP Server"""
    try:
        logger.info("Starting Dropshipping Automation MCP Server...")
        
        # Initialize the MCP server
        server = DropshippingAutomationMCPServer()
        
        # Start the server
        await server.start()
        
        logger.info("Dropshipping Automation MCP Server started successfully!")
        logger.info("Server running on: http://localhost:8000")
        logger.info("MCP endpoint: http://localhost:8000/mcp")
        logger.info("Health check: http://localhost:8000/health")
        logger.info("Press Ctrl+C to stop the server")
        
        # Keep the server running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down server...")
            await server.stop()
            logger.info("Server stopped successfully")
            
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
