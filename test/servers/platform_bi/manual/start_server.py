#!/usr/bin/env python3
"""
Platform BI MCP Server - Manual Test Server

This script starts the Platform BI MCP Server for manual testing.
It includes health checks, logging, and graceful shutdown handling.
"""

import asyncio
import logging
import os
import signal
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.platform_bi.core import create_app
from components.mcp.database.core import init_database
from components.mcp.platform_bi.cache import init_cache
from components.mcp.platform_bi.monitoring import init_monitoring

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Server configuration
HOST = os.getenv("MCP_SERVER_HOST", "localhost")
PORT = int(os.getenv("MCP_SERVER_PORT", "8000"))
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")

# Global server instance
server = None


async def startup_services():
    """Initialize all required services."""
    logger.info("🚀 Initializing Platform BI services...")
    
    try:
        # Initialize database
        await init_database()
        logger.info("✅ Database initialized")
        
        # Initialize cache (optional - skip if Redis not available)
        try:
            await init_cache()
            logger.info("✅ Cache initialized")
        except Exception as e:
            logger.warning(f"⚠️  Cache initialization failed (Redis not available): {e}")
            logger.info("ℹ️  Continuing without cache...")
        
        # Initialize monitoring
        await init_monitoring()
        logger.info("✅ Monitoring initialized")
        
        logger.info("🎉 All services initialized successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize services: {e}")
        raise


async def shutdown_services():
    """Cleanup all services."""
    logger.info("🛑 Shutting down Platform BI services...")
    
    try:
        # Add any cleanup logic here
        logger.info("✅ Services shut down successfully")
        
    except Exception as e:
        logger.error(f"❌ Error during shutdown: {e}")


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    logger.info(f"📡 Received signal {signum}, shutting down...")
    if server:
        asyncio.create_task(server.shutdown())
    sys.exit(0)


def main():
    """Main server startup function."""
    global server
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("🧠 Starting Platform BI MCP Server")
    logger.info(f"📍 Environment: {ENVIRONMENT}")
    logger.info(f"🌐 Host: {HOST}")
    logger.info(f"🔌 Port: {PORT}")
    logger.info(f"📊 Log Level: {LOG_LEVEL.upper()}")
    
    try:
        # Initialize services (run in async context)
        asyncio.run(startup_services())
        
        # Create FastAPI app
        app = create_app()
        
        logger.info("🚀 Starting MCP server...")
        logger.info(f"🔗 Server will be available at: http://{HOST}:{PORT}")
        logger.info(f"📡 MCP endpoint: http://{HOST}:{PORT}/mcp")
        logger.info(f"❤️  Health check: http://{HOST}:{PORT}/health")
        logger.info("📋 Available tools:")
        logger.info("   • get_sales_dashboard")
        logger.info("   • analyze_revenue_trends")
        logger.info("   • get_customer_analytics")
        logger.info("   • calculate_roi")
        logger.info("   • generate_business_report")
        logger.info("   • query_sales_data")
        logger.info("   • update_analytics_metrics")
        logger.info("   • sync_business_data")
        logger.info("   • get_metrics_summary")
        logger.info("   • get_performance_recommendations")
        logger.info("   • get_health_status")
        logger.info("   • get_alerts")
        logger.info("   • get_system_status")
        logger.info("")
        logger.info("🧪 Test with MCP Inspector:")
        logger.info("   npx @modelcontextprotocol/inspector")
        logger.info("   Select 'Streamable HTTP' transport")
        logger.info(f"   Enter URL: http://{HOST}:{PORT}/mcp")
        logger.info("")
        logger.info("🧠 Test with LangGraph:")
        logger.info("   uv run langgraph dev --no-browser")
        logger.info("   https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024")
        logger.info("")
        logger.info("Press Ctrl+C to stop the server")
        logger.info("=" * 60)
        
        # Start server with uvicorn
        import uvicorn
        uvicorn.run(app, host=HOST, port=PORT, log_level=LOG_LEVEL.lower())
        
    except KeyboardInterrupt:
        logger.info("📡 Received keyboard interrupt")
    except Exception as e:
        logger.error(f"❌ Server error: {e}")
        raise
    finally:
        asyncio.run(shutdown_services())
        logger.info("👋 Platform BI MCP Server stopped")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("👋 Goodbye!")
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}")
        sys.exit(1)
