#!/usr/bin/env python3
"""
Start Enterprise Data Models MCP Server for Manual Testing

This script starts the Enterprise Data Models MCP Server for manual testing
with LangGraph dev server and MCP Inspector.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.enterprise_data_models.core import create_app

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def start_server():
    """Start the Enterprise Data Models MCP Server."""
    try:
        logger.info("Starting Enterprise Data Models MCP Server...")
        
        # Create the FastAPI app
        app = create_app()
        
        # Start the server
        import uvicorn
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=True
        )
        
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    print("🚀 Starting Enterprise Data Models MCP Server...")
    print("📡 Server will be available at: http://localhost:8000")
    print("🔧 MCP endpoint: http://localhost:8000/mcp")
    print("📊 Health check: http://localhost:8000/health")
    print("📚 API docs: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 50)
    
    asyncio.run(start_server())
