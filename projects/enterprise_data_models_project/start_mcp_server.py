#!/usr/bin/env python3
"""
Enterprise Data Models MCP Server - Development Entry Point
This is the development entry point for the Enterprise Data Models MCP Server.
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.enterprise_data_models.core import main as mcp_main


def main():
    """Development entry point for the Enterprise Data Models MCP Server."""
    print("🚀 Starting Enterprise Data Models MCP Server (Development)")
    print("=" * 60)
    print("This will start the MCP server with proper protocol support")
    print("=" * 60)
    
    # Run the MCP server directly
    mcp_main()


if __name__ == "__main__":
    main()
