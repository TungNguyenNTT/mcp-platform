"""
Base MCP Server Testing Framework
Provides common utilities and base classes for testing any MCP server.
"""

import asyncio
import httpx
import uvicorn
import time
from abc import ABC, abstractmethod
from contextlib import asynccontextmanager
from threading import Thread
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import sys
import json

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class MCPServerConfig:
    """Configuration for MCP server testing."""
    
    def __init__(
        self,
        server_name: str,
        port: int,
        host: str = "127.0.0.1",
        startup_timeout: int = 5,
        base_module: str = None,
        app_factory: str = "create_app"
    ):
        self.server_name = server_name
        self.port = port
        self.host = host
        self.startup_timeout = startup_timeout
        self.base_module = base_module or f"bases.mcp.{server_name}.core"
        self.app_factory = app_factory
        self.base_url = f"http://{host}:{port}"


class BaseMCPServerTest(ABC):
    """Base class for testing MCP servers."""
    
    def __init__(self, config: MCPServerConfig):
        self.config = config
        self.server_thread = None
        self.app = None
        self._tools_cache = None
    
    def start_server(self):
        """Start the MCP server in a background thread."""
        if self.server_thread and self.server_thread.is_alive():
            return
        
        try:
            # Import the server app dynamically
            module = __import__(self.config.base_module, fromlist=[self.config.app_factory])
            app_factory = getattr(module, self.config.app_factory)
            self.app = app_factory()
            
            def run_server():
                uvicorn.run(
                    self.app,
                    host=self.config.host,
                    port=self.config.port,
                    log_level="error"  # Reduce noise in tests
                )
            
            self.server_thread = Thread(target=run_server, daemon=True)
            self.server_thread.start()
            
            # Wait for server to start
            time.sleep(self.config.startup_timeout)
            
        except Exception as e:
            print(f"❌ Failed to start {self.config.server_name} server: {e}")
            raise
    
    def stop_server(self):
        """Stop the MCP server."""
        if self.server_thread:
            # Server will stop when the main process exits
            pass
    
    async def test_health(self) -> bool:
        """Test if the server is responsive."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.config.base_url}/health")
                return response.status_code == 200
        except Exception:
            try:
                # Try root endpoint if /health doesn't exist
                response = await client.get(f"{self.config.base_url}/")
                return response.status_code in [200, 404]  # 404 is ok for some servers
            except Exception:
                return False
    
    async def test_mcp_endpoint(self) -> bool:
        """Test if the MCP endpoint is accessible."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    f"{self.config.base_url}/mcp",
                    json={
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {},
                            "clientInfo": {
                                "name": "test-client",
                                "version": "1.0.0"
                            }
                        }
                    }
                )
                return response.status_code == 200
        except Exception:
            return False
    
    async def get_mcp_tools(self) -> List[Dict[str, Any]]:
        """Get the list of available MCP tools."""
        if self._tools_cache:
            return self._tools_cache
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    f"{self.config.base_url}/mcp",
                    json={
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "tools/list"
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if "result" in result and "tools" in result["result"]:
                        self._tools_cache = result["result"]["tools"]
                        return self._tools_cache
                    
                return []
        except Exception:
            return []
    
    async def call_mcp_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a specific MCP tool."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.config.base_url}/mcp",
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
        except Exception as e:
            return {"error": f"Failed to call tool {tool_name}: {str(e)}"}
    
    async def run_basic_tests(self) -> Tuple[bool, List[str]]:
        """Run basic connectivity and functionality tests."""
        results = []
        success = True
        
        # Test 1: Health check
        if await self.test_health():
            results.append("✅ Health check passed")
        else:
            results.append("❌ Health check failed")
            success = False
        
        # Test 2: MCP endpoint
        if await self.test_mcp_endpoint():
            results.append("✅ MCP endpoint accessible")
        else:
            results.append("❌ MCP endpoint failed")
            success = False
        
        # Test 3: Tools listing
        tools = await self.get_mcp_tools()
        if tools:
            results.append(f"✅ Found {len(tools)} MCP tools")
            for tool in tools:
                results.append(f"   🔧 {tool.get('name', 'Unknown')}")
        else:
            results.append("⚠️  No MCP tools found or tools/list not supported")
        
        return success, results
    
    @abstractmethod
    async def run_server_specific_tests(self) -> Tuple[bool, List[str]]:
        """Run server-specific tests. Must be implemented by subclasses."""
        pass


@asynccontextmanager
async def mcp_server_context(config: MCPServerConfig):
    """Context manager for MCP server testing."""
    server = BaseMCPServerTest(config)
    
    try:
        server.start_server()
        
        # Verify server is running
        max_retries = 10
        for _ in range(max_retries):
            if await server.test_health():
                break
            await asyncio.sleep(0.5)
        else:
            raise RuntimeError(f"Failed to start {config.server_name} server")
        
        yield server
    
    finally:
        server.stop_server()


class MultiServerManager:
    """Manager for testing multiple MCP servers simultaneously."""
    
    def __init__(self):
        self.servers = {}
        self.configs = {}
    
    def add_server(self, server_name: str, config: MCPServerConfig):
        """Add a server configuration."""
        self.configs[server_name] = config
    
    async def start_all_servers(self):
        """Start all configured servers."""
        for name, config in self.configs.items():
            try:
                async with mcp_server_context(config) as server:
                    self.servers[name] = server
                    print(f"✅ Started {name} server at {config.base_url}")
            except Exception as e:
                print(f"❌ Failed to start {name} server: {e}")
    
    async def test_all_servers(self) -> Dict[str, Tuple[bool, List[str]]]:
        """Test all configured servers."""
        results = {}
        
        for name, config in self.configs.items():
            print(f"\n🧪 Testing {name} server...")
            try:
                async with mcp_server_context(config) as server:
                    success, test_results = await server.run_basic_tests()
                    results[name] = (success, test_results)
                    
                    for result in test_results:
                        print(f"   {result}")
                        
            except Exception as e:
                results[name] = (False, [f"❌ Server startup failed: {str(e)}"])
                print(f"   ❌ Server startup failed: {str(e)}")
        
        return results
    
    def get_server_ports(self) -> Dict[str, int]:
        """Get port mapping for all servers."""
        return {name: config.port for name, config in self.configs.items()}


# Predefined server configurations
STANDARD_SERVER_CONFIGS = {
    "product_intelligence": MCPServerConfig(
        server_name="product_intelligence",
        port=8000,
        base_module="bases.mcp.product_intelligence.core"
    ),
    "greet_api": MCPServerConfig(
        server_name="greet_api",
        port=8001,
        base_module="bases.mcp.greet_api.core"
    ),
    "message_api": MCPServerConfig(
        server_name="message_api", 
        port=8002,
        base_module="bases.mcp.message_api.core"
    ),
    "consumer": MCPServerConfig(
        server_name="consumer",
        port=8003,
        base_module="bases.mcp.consumer.core"
    )
}