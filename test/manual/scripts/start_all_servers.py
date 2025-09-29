#!/usr/bin/env python3
"""
Start All MCP Servers Script
Starts all MCP servers on different ports for comprehensive testing.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from test.shared.base_server import STANDARD_SERVER_CONFIGS, MultiServerManager


async def main():
    """Start all MCP servers for manual testing."""
    print("🚀 Starting All MCP Servers")
    print("=" * 60)
    
    manager = MultiServerManager()
    
    # Add all server configurations
    for name, config in STANDARD_SERVER_CONFIGS.items():
        manager.add_server(name, config)
    
    print("🖥️  Server Configuration:")
    ports = manager.get_server_ports()
    for name, port in ports.items():
        print(f"   • {name:<20} → http://127.0.0.1:{port}")
    
    print(f"\n🔗 MCP Inspector URLs:")
    for name, port in ports.items():
        print(f"   • {name:<20} → http://127.0.0.1:{port}/mcp")
    
    print(f"\n⚠️  Note: Servers will start individually as needed for testing.")
    print(f"   Use the multi-server test to verify all servers can run simultaneously.")
    print(f"\n🧪 To test all servers:")
    print(f"   uv run python test/servers/multi_server/test_all_servers.py")
    
    print(f"\n🔍 To test individual servers:")
    for name in STANDARD_SERVER_CONFIGS.keys():
        print(f"   uv run python test/run_tests.py servers --server {name}")
    
    print(f"\n📋 To list all available servers:")
    print(f"   uv run python test/run_tests.py list-servers")


if __name__ == "__main__":
    asyncio.run(main())