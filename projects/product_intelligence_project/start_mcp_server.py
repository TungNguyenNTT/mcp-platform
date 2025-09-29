#!/usr/bin/env python3
"""
Product Intelligence MCP Server - Production Entry Point
This is the main deployment entry point for the Product Intelligence MCP Server.
For development and testing, use the scripts in the test/ directory.
"""

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.product_intelligence.core import main

if __name__ == "__main__":
    print("🚀 Product Intelligence MCP Server - Production Mode")
    print("=" * 60)
    print("For development and testing, use:")
    print("  uv run python test/servers/product_intelligence/manual/start_server.py")
    print("  uv run python test/manual/scripts/start_all_servers.py")
    print("=" * 60)
    print("Starting production server...")
    print()
    
    main()
