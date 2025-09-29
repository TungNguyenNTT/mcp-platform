#!/usr/bin/env python3
"""
Manual Operational Support MCP Server Startup Script
Starts the Operational Support MCP Server for manual testing.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.operational_support.core import main

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def start_server():
    """Start the Operational Support MCP Server."""
    try:
        logger.info("🚀 Starting Operational Support MCP Server...")
        logger.info("📍 Server will be available at: http://localhost:8000")
        logger.info("🔧 MCP endpoint: http://localhost:8000/mcp")
        logger.info("📊 Health check: http://localhost:8000/health")
        logger.info("📈 Metrics: http://localhost:8000/metrics")
        logger.info("🛠️  Available tools: 13 operational support tools")
        logger.info("")
        logger.info("Press Ctrl+C to stop the server")
        logger.info("=" * 60)
        
        # Start the server
        main()
        
    except KeyboardInterrupt:
        logger.info("\n🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
