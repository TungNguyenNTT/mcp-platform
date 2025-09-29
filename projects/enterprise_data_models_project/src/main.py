#!/usr/bin/env python3
"""
Enterprise Data Models Project - Production Entry Point
This is the main deployment entry point for the Enterprise Data Models MCP Server.
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add project root to Python path for deployment
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.enterprise_data_models.core import create_app


def main():
    """Production entry point for the Enterprise Data Models MCP Server."""
    print("🚀 Starting Enterprise Data Models MCP Server (Production)")
    print("=" * 60)
    
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    workers = int(os.getenv("WORKERS", "1"))
    log_level = os.getenv("LOG_LEVEL", "info")
    
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Workers: {workers}")
    print(f"Log Level: {log_level}")
    print("=" * 60)
    
    # Create the FastMCP ASGI application
    app = create_app()
    
    # Run with Uvicorn
    uvicorn.run(
        app,
        host=host,
        port=port,
        workers=workers,
        log_level=log_level,
        access_log=True,
        reload=False  # Production mode - no auto-reload
    )


if __name__ == "__main__":
    main()
