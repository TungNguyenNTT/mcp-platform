#!/usr/bin/env python3
"""
Product Intelligence MCP Server - Server-Specific Testing Startup Script
This script provides a convenient way to start the Product Intelligence MCP Server
for testing within the server-specific testing structure.
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add project root to path  
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.product_intelligence.core import create_app

def main():
    """Start the Product Intelligence MCP server for server-specific testing."""
    print("🧠 Product Intelligence MCP Server - Server Testing")
    print("=" * 50)
    print("Server will be available at: http://localhost:8000")
    print("MCP endpoint: http://localhost:8000/mcp")
    print("=" * 50)
    print("Testing Options:")
    print("1. MCP Inspector:")
    print("   npx @modelcontextprotocol/inspector")
    print("   Select 'Streamable HTTP' transport")
    print("   Enter URL: http://localhost:8000/mcp")
    print()
    print("2. LangGraph Dev Server:")
    print("   export OPENAI_API_KEY='your-key'")
    print("   uv run langgraph dev --no-browser")
    print("   Open: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024")
    print()
    print("3. All Servers Testing:")
    print("   uv run python test/manual/scripts/start_all_servers.py")
    print("=" * 50)
    print("Press Ctrl+C to stop the server")
    print()
    
    # Create the MCP app
    app = create_app()
    
    # Start the server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True,
        reload=False  # Disable reload for MCP Inspector compatibility
    )

if __name__ == "__main__":
    main()