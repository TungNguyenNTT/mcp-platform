#!/usr/bin/env python3
"""
Greet API MCP Server - Manual Testing Startup Script
"""

import sys
import uvicorn
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.greet_api.core import create_app


def main():
    """Start the Greet API MCP Server for manual testing."""
    print("👋 Starting Greet API MCP Server")
    print("=" * 50)
    print("Server will be available at: http://localhost:8001")
    print("MCP endpoint: http://localhost:8001/mcp")
    print("=" * 50)
    print("To test with MCP Inspector:")
    print("1. Run: npx @modelcontextprotocol/inspector")
    print("2. Select 'Streamable HTTP' transport")
    print("3. Enter URL: http://localhost:8001/mcp")
    print("4. Click Connect")
    print("=" * 50)
    
    # Create the MCP app
    app = create_app()
    
    # Start the server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="info",
        access_log=True,
        reload=False
    )


if __name__ == "__main__":
    main()