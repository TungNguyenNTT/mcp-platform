#!/usr/bin/env python3
"""
Workflow Orchestration MCP Server - Manual Startup Script
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.workflow_orchestration.core import WorkflowOrchestrationMCPServer
from components.mcp.database import DatabaseManager
from components.mcp.cache import CacheManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Start the Workflow Orchestration MCP Server."""
    try:
        logger.info("🚀 Starting Workflow Orchestration MCP Server...")
        
        # Initialize database and cache managers (optional for testing)
        db_manager = None
        cache_manager = None
        
        # Check if database URL is provided
        if os.getenv("DATABASE_URL"):
            try:
                db_manager = DatabaseManager()
                logger.info("✅ Database manager initialized")
            except Exception as e:
                logger.warning(f"⚠️ Database manager initialization failed: {e}")
                logger.info("📝 Continuing with mock data for testing")
        
        # Check if Redis URL is provided
        if os.getenv("REDIS_URL"):
            try:
                cache_manager = CacheManager()
                logger.info("✅ Cache manager initialized")
            except Exception as e:
                logger.warning(f"⚠️ Cache manager initialization failed: {e}")
                logger.info("📝 Continuing without cache for testing")
        
        # Create and start the MCP server
        server = WorkflowOrchestrationMCPServer(
            db_manager=db_manager,
            cache_manager=cache_manager
        )
        
        # Start the server
        await server.start()
        
        logger.info("✅ Workflow Orchestration MCP Server started successfully!")
        logger.info("🌐 Server running on: http://localhost:8000")
        logger.info("🔧 MCP endpoint: http://localhost:8000/mcp")
        logger.info("❤️ Health check: http://localhost:8000/health")
        logger.info("📊 Available tools: 10 workflow orchestration tools")
        logger.info("")
        logger.info("🧪 Testing Instructions:")
        logger.info("1. Use MCP Inspector: npx @modelcontextprotocol/inspector")
        logger.info("2. Use LangGraph Dev Server: uv run langgraph dev --no-browser")
        logger.info("3. Test with curl: curl -X POST http://localhost:8000/mcp/tools/get_workflow_health")
        logger.info("")
        logger.info("🛑 Press Ctrl+C to stop the server")
        
        # Keep the server running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("🛑 Received shutdown signal")
        finally:
            await server.stop()
            logger.info("✅ Workflow Orchestration MCP Server stopped")
            
    except Exception as e:
        logger.error(f"❌ Failed to start Workflow Orchestration MCP Server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
