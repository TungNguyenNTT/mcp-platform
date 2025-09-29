"""
Market Intelligence MCP Server - Manual Testing Script

This script starts the Market Intelligence MCP server for manual testing
with LangGraph dev server and MCP Inspector.
"""

import asyncio
import logging
import signal
import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.market_intelligence.core import create_app
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global server instance for graceful shutdown
server_instance = None


def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    logger.info("Received shutdown signal, stopping server...")
    if server_instance:
        server_instance.should_exit = True
    sys.exit(0)


async def health_check():
    """Perform health check on the server."""
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health", timeout=5.0)
            if response.status_code == 200:
                logger.info("✅ Health check passed")
                return True
            else:
                logger.warning(f"⚠️ Health check failed with status {response.status_code}")
                return False
    except Exception as e:
        logger.warning(f"⚠️ Health check failed: {e}")
        return False


async def wait_for_server(max_attempts=30, delay=1):
    """Wait for server to be ready."""
    logger.info("Waiting for server to be ready...")
    
    for attempt in range(max_attempts):
        if await health_check():
            logger.info("🚀 Server is ready!")
            return True
        
        logger.info(f"Attempt {attempt + 1}/{max_attempts} - waiting {delay}s...")
        await asyncio.sleep(delay)
    
    logger.error("❌ Server failed to start within timeout")
    return False


def main():
    """Main function to start the Market Intelligence MCP server."""
    global server_instance
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("🚀 Starting Market Intelligence MCP Server...")
    logger.info("📊 Server will be available at: http://localhost:8000")
    logger.info("🔧 MCP endpoint: http://localhost:8000/mcp")
    logger.info("❤️ Health check: http://localhost:8000/health")
    logger.info("📈 Metrics: http://localhost:8000/metrics")
    logger.info("")
    logger.info("🔗 For LangGraph integration:")
    logger.info("   1. Start LangGraph dev server: uv run langgraph dev --no-browser")
    logger.info("   2. Access LangSmith Studio: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024")
    logger.info("")
    logger.info("🔍 For MCP Inspector testing:")
    logger.info("   1. Run: npx @modelcontextprotocol/inspector")
    logger.info("   2. Select 'Streamable HTTP' transport")
    logger.info("   3. Enter URL: http://localhost:8000/mcp")
    logger.info("   4. Click Connect and test tools")
    logger.info("")
    logger.info("Press Ctrl+C to stop the server")
    logger.info("=" * 60)
    
    try:
        # Create FastAPI app
        app = create_app()
        
        # Add health check endpoint
        @app.get("/health")
        async def health():
            return {
                "status": "healthy",
                "service": "market-intelligence-server",
                "timestamp": time.time(),
                "version": "1.0.0"
            }
        
        @app.get("/ready")
        async def ready():
            return {
                "status": "ready",
                "service": "market-intelligence-server",
                "timestamp": time.time()
            }
        
        @app.get("/metrics")
        async def metrics():
            return {
                "mcp_requests_total": 0,
                "mcp_request_duration_seconds": 0.0,
                "mcp_errors_total": 0,
                "business_metrics_total": 0,
                "market_analysis_requests": 0
            }
        
        # Start server
        config = uvicorn.Config(
            app=app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=True,
            reload=False
        )
        
        server_instance = uvicorn.Server(config)
        
        # Run server
        asyncio.run(server_instance.serve())
        
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server error: {e}")
        sys.exit(1)
    finally:
        logger.info("👋 Market Intelligence MCP Server stopped")


if __name__ == "__main__":
    main()
