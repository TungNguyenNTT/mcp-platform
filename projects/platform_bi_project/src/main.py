#!/usr/bin/env python3
"""
Platform BI MCP Server - ASGI Application Entry Point

This module provides the main entry point for the Platform BI MCP Server
using FastMCP 2.x with ASGI (Uvicorn) deployment.
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from fastmcp import FastMCP
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import uvicorn

# Import the Platform BI MCP server
from bases.mcp.platform_bi.core import create_platform_bi_server

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def create_asgi_app() -> FastAPI:
    """Create the ASGI application with FastMCP integration."""
    try:
        # Create the FastMCP server
        mcp_server = create_platform_bi_server()
        
        # Create FastAPI app
        app = FastAPI(
            title="Platform BI MCP Server",
            description="Business Intelligence MCP Server for dropshipping platform analytics",
            version="1.0.0",
            docs_url="/docs",
            redoc_url="/redoc",
        )
        
        # Add middleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # Configure appropriately for production
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        app.add_middleware(GZipMiddleware, minimum_size=1000)
        
        # Add health check endpoints
        @app.get("/health")
        async def health_check():
            """Health check endpoint for Kubernetes."""
            return {"status": "healthy", "service": "platform-bi-server"}
        
        @app.get("/ready")
        async def readiness_check():
            """Readiness check endpoint for Kubernetes."""
            try:
                # Check if MCP server is ready
                if hasattr(mcp_server, 'is_ready') and await mcp_server.is_ready():
                    return {"status": "ready", "service": "platform-bi-server"}
                else:
                    return {"status": "not_ready", "service": "platform-bi-server"}
            except Exception as e:
                logger.error(f"Readiness check failed: {e}")
                return {"status": "not_ready", "service": "platform-bi-server", "error": str(e)}
        
        @app.get("/metrics")
        async def metrics():
            """Prometheus metrics endpoint."""
            try:
                if hasattr(mcp_server, 'get_metrics'):
                    return await mcp_server.get_metrics()
                else:
                    return {"metrics": "not_available"}
            except Exception as e:
                logger.error(f"Metrics collection failed: {e}")
                return {"error": "metrics_unavailable"}
        
        # Mount the MCP server
        app.mount("/mcp", mcp_server.http_app())
        
        logger.info("Platform BI MCP Server ASGI application created successfully")
        return app
        
    except Exception as e:
        logger.error(f"Failed to create ASGI application: {e}")
        raise


def main():
    """Main entry point for the Platform BI MCP Server."""
    try:
        # Get configuration from environment
        host = os.getenv("HOST", "0.0.0.0")
        port = int(os.getenv("PORT", "8000"))
        workers = int(os.getenv("WORKERS", "1"))
        log_level = os.getenv("LOG_LEVEL", "info").lower()
        
        # Create the ASGI application
        app = create_asgi_app()
        
        # Configure Uvicorn
        config = uvicorn.Config(
            app=app,
            host=host,
            port=port,
            workers=workers,
            log_level=log_level,
            access_log=True,
            use_colors=True,
        )
        
        # Create and run the server
        server = uvicorn.Server(config)
        
        logger.info(f"Starting Platform BI MCP Server on {host}:{port}")
        logger.info(f"Workers: {workers}, Log Level: {log_level}")
        logger.info("Health check: http://localhost:8000/health")
        logger.info("MCP endpoint: http://localhost:8000/mcp")
        logger.info("API docs: http://localhost:8000/docs")
        
        # Run the server
        server.run()
        
    except KeyboardInterrupt:
        logger.info("Platform BI MCP Server stopped by user")
    except Exception as e:
        logger.error(f"Platform BI MCP Server failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
