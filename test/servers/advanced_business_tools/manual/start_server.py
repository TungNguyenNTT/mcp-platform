#!/usr/bin/env python3
"""
Advanced Business Tools MCP Server - Manual Testing Startup Script
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.advanced_business_tools.core import AdvancedBusinessToolsMCPServer
from components.mcp.advanced_business_tools.database import DatabaseManager, DatabaseConfig
from components.mcp.advanced_business_tools.cache import CacheManager, CacheConfig
from components.mcp.advanced_business_tools.monitoring import MonitoringService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Start the Advanced Business Tools MCP Server for manual testing."""
    try:
        logger.info("🚀 Starting Advanced Business Tools MCP Server...")
        
        # Initialize database manager
        db_config = DatabaseConfig(
            postgresql_url="postgresql://user:pass@localhost:5432/advanced_business_tools",
            clickhouse_url="clickhouse://localhost:9000/advanced_business_tools",
            elasticsearch_url="http://localhost:9200",
            qdrant_url="http://localhost:6333",
            cloudflare_r2_url="s3://advanced-business-tools-bucket",
            redis_url="redis://localhost:6379/0"
        )
        db_manager = DatabaseManager(db_config)
        
        # Initialize cache manager
        cache_config = CacheConfig(
            redis_url="redis://localhost:6379/0",
            default_ttl=3600,
            key_prefix="advanced_business_tools:"
        )
        cache_manager = CacheManager(cache_config)
        
        # Initialize monitoring service
        monitoring_service = MonitoringService(retention_hours=24)
        
        # Create MCP server
        server = AdvancedBusinessToolsMCPServer(
            db_manager=db_manager,
            cache_manager=cache_manager,
            monitoring_service=monitoring_service
        )
        
        # Start the server
        logger.info("✅ Advanced Business Tools MCP Server initialized successfully")
        logger.info("🔧 Available tools:")
        for tool_name in server.mcp.tools.keys():
            logger.info(f"   - {tool_name}")
        
        logger.info("🌐 Server starting on http://localhost:8000")
        logger.info("📊 MCP endpoint: http://localhost:8000/mcp")
        logger.info("❤️  Health check: http://localhost:8000/health")
        logger.info("📈 Metrics: http://localhost:8000/metrics")
        logger.info("")
        logger.info("🧪 Testing Instructions:")
        logger.info("1. Test with MCP Inspector: npx @modelcontextprotocol/inspector")
        logger.info("2. Test with LangGraph: uv run langgraph dev --no-browser")
        logger.info("3. Test with curl:")
        logger.info("   curl -X POST http://localhost:8000/mcp/tools/get_system_status \\")
        logger.info("     -H 'Content-Type: application/json' \\")
        logger.info("     -d '{\"arguments\": {}}'")
        logger.info("")
        logger.info("Press Ctrl+C to stop the server")
        
        # Run the server
        await server.run()
        
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
