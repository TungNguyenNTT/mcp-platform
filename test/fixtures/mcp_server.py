"""
Shared fixtures for MCP server testing.
Provides common utilities for starting and testing MCP servers.
"""

import asyncio
import httpx
import uvicorn
from contextlib import asynccontextmanager
from threading import Thread
import time
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.product_intelligence.core import create_app


class MCPServerFixture:
    """Fixture for managing MCP server instances in tests."""
    
    def __init__(self, port: int = 8004):
        self.port = port
        self.host = "127.0.0.1"
        self.base_url = f"http://{self.host}:{self.port}"
        self.server_thread = None
        self.app = None
    
    def start_server(self, timeout: int = 5):
        """Start the MCP server in a background thread."""
        if self.server_thread and self.server_thread.is_alive():
            return
        
        self.app = create_app()
        
        def run_server():
            uvicorn.run(
                self.app, 
                host=self.host, 
                port=self.port, 
                log_level="error"  # Reduce noise in tests
            )
        
        self.server_thread = Thread(target=run_server, daemon=True)
        self.server_thread.start()
        
        # Wait for server to start
        time.sleep(timeout)
    
    def stop_server(self):
        """Stop the MCP server (server will stop when thread exits)."""
        if self.server_thread:
            # Server will stop when the main process exits
            pass
    
    async def test_connectivity(self) -> bool:
        """Test if the server is responsive."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
        except Exception:
            return False
    
    async def get_mcp_tools(self) -> dict:
        """Get the list of available MCP tools."""
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{self.base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/list"
                }
            )
            return response.json()
    
    async def call_mcp_tool(self, tool_name: str, arguments: dict = None) -> dict:
        """Call a specific MCP tool."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": tool_name,
                        "arguments": arguments or {}
                    }
                }
            )
            return response.json()


@asynccontextmanager
async def mcp_server_context(port: int = 8004):
    """Context manager for MCP server testing."""
    server = MCPServerFixture(port)
    
    try:
        server.start_server()
        
        # Verify server is running
        max_retries = 10
        for _ in range(max_retries):
            if await server.test_connectivity():
                break
            await asyncio.sleep(0.5)
        else:
            raise RuntimeError("Failed to start MCP server")
        
        yield server
    
    finally:
        server.stop_server()


# Mock data for testing
SAMPLE_PRODUCT_DATA = {
    "LAPTOP-DELL-XPS13": {
        "id": "LAPTOP-DELL-XPS13",
        "name": "Dell XPS 13 Laptop",
        "description": "Ultra-portable laptop with premium build quality",
        "price": 999.99,
        "category": "Electronics",
        "attributes": {
            "brand": "Dell",
            "screen_size": "13.3 inch",
            "processor": "Intel i7",
            "ram": "16GB",
            "storage": "512GB SSD"
        }
    },
    "SMARTPHONE-IPHONE15": {
        "id": "SMARTPHONE-IPHONE15",
        "name": "iPhone 15 Pro",
        "description": "Latest iPhone with advanced features",
        "price": 1199.99,
        "category": "Electronics",
        "attributes": {
            "brand": "Apple",
            "screen_size": "6.1 inch",
            "storage": "256GB",
            "camera": "48MP",
            "5g": True
        }
    }
}

SAMPLE_PERFORMANCE_DATA = {
    "views": 15420,
    "clicks": 890,
    "purchases": 45,
    "revenue": 44999.55,
    "conversion_rate": 5.06
}