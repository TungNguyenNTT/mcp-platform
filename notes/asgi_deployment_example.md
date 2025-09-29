"""
ASGI Deployment Component
Provides ASGI deployment capabilities for MCP servers following Polylith architecture.
This is a brick that can be used by any MCP server without modification.
Supports FastMCP 2.3.1+ ASGI integration patterns for microservice deployment.
"""

import asyncio
import os
from typing import Dict, Any, Optional, List, Type, Union
from fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from starlette.requests import Request


class ASGIDeployment:
    """Enhanced ASGI deployment manager for MCP servers with microservice support."""
    
    def __init__(self, enable_cors: bool = True, cors_origins: List[str] = None):
        """Initialize ASGI deployment with CORS support."""
        self.servers: Dict[str, Any] = {}
        self.app: Optional[Any] = None
        self.enable_cors = enable_cors
        self.cors_origins = cors_origins or ["*"]
        self.middleware = []
        
        if enable_cors:
            self.middleware.append(
                Middleware(
                    CORSMiddleware,
                    allow_origins=self.cors_origins,
                    allow_methods=["*"],
                    allow_headers=["*"],
                )
            )
    
    def add_server(self, name: str, server_instance: Any, 
                  host: str = "127.0.0.1", port: int = 8000,
                  path: str = "/mcp") -> str:
        """Add any MCP server instance with custom path."""
        self.servers[name] = {
            "server": server_instance,
            "host": host,
            "port": port,
            "path": path,
            "type": type(server_instance).__name__
        }
        return f"Added server '{name}' ({type(server_instance).__name__}) on {host}:{port}{path}"
    
    def create_single_asgi_app(self, server_name: Optional[str] = None, 
                              custom_middleware: Optional[List[Middleware]] = None) -> Any:
        """Create ASGI application for a single MCP server."""
        if not self.servers:
            raise ValueError("No servers configured. Add servers first.")
        
        if server_name:
            if server_name not in self.servers:
                raise ValueError(f"Server '{server_name}' not found")
            server_info = self.servers[server_name]
        else:
            # Return the first server's ASGI app
            server_info = list(self.servers.values())[0]
        
        # Get the FastMCP server instance
        mcp_server = server_info["server"]
        
        # Create ASGI app with custom middleware
        middleware = custom_middleware or self.middleware
        try:
            # Try with custom_middleware parameter (FastMCP 2.3.2+)
            http_app = mcp_server.mcp.http_app(
                path=server_info["path"],
                custom_middleware=middleware
            )
        except TypeError:
            # Fallback for older FastMCP versions
            http_app = mcp_server.mcp.http_app(path=server_info["path"])
        
        return http_app
    
    def create_multi_service_asgi_app(self, 
                                    custom_middleware: Optional[List[Middleware]] = None) -> Any:
        """Create ASGI application that mounts multiple MCP servers as microservices."""
        if not self.servers:
            raise ValueError("No servers configured. Add servers first.")
        
        # Create routes for each server
        routes = []
        middleware = custom_middleware or self.middleware
        
        for name, server_info in self.servers.items():
            # Create ASGI app for each server
            try:
                # Try with custom_middleware parameter (FastMCP 2.3.2+)
                mcp_app = server_info["server"].mcp.http_app(
                    path=server_info["path"],
                    custom_middleware=middleware
                )
            except TypeError:
                # Fallback for older FastMCP versions
                mcp_app = server_info["server"].mcp.http_app(path=server_info["path"])
            
            # Mount each server as a separate service
            service_path = f"/{name.replace('_', '-')}"
            routes.append(Mount(service_path, app=mcp_app))
        
        # Add health check endpoint
        async def health_check(request: Request):
            return JSONResponse({
                "status": "healthy",
                "services": list(self.servers.keys()),
                "total_services": len(self.servers)
            })
        
        routes.append(Mount("/health", app=Starlette(routes=[{"path": "/", "handler": health_check, "methods": ["GET"]}])))
        
        # Create the main Starlette app
        app = Starlette(
            routes=routes,
            middleware=middleware
        )
        
        return app
    
    def create_microservice_asgi_app(self, service_name: str,
                                   custom_middleware: Optional[List[Middleware]] = None) -> Any:
        """Create ASGI application for a single microservice."""
        if service_name not in self.servers:
            raise ValueError(f"Service '{service_name}' not found")
        
        server_info = self.servers[service_name]
        mcp_server = server_info["server"]
        
        # Create ASGI app with health check
        middleware = custom_middleware or self.middleware
        
        # Add health check route to the MCP server
        @mcp_server.mcp.custom_route("/health", methods=["GET"])
        async def health_check(request: Request):
            return JSONResponse({
                "status": "healthy",
                "service": service_name,
                "type": server_info["type"],
                "port": server_info["port"]
            })
        
        # Create the ASGI app
        try:
            # Try with custom_middleware parameter (FastMCP 2.3.2+)
            http_app = mcp_server.mcp.http_app(
                path=server_info["path"],
                custom_middleware=middleware
            )
        except TypeError:
            # Fallback for older FastMCP versions
            http_app = mcp_server.mcp.http_app(path=server_info["path"])
        
        return http_app
    
    def get_server_info(self) -> Dict[str, Any]:
        """Get information about configured servers."""
        return {
            "servers": {
                name: {
                    "type": info["type"],
                    "host": info["host"],
                    "port": info["port"],
                    "path": info["path"],
                    "status": "configured"
                }
                for name, info in self.servers.items()
            },
            "total_servers": len(self.servers),
            "cors_enabled": self.enable_cors,
            "cors_origins": self.cors_origins
        }


def create_asgi_app(server_instance: Any, 
                   host: str = "127.0.0.1", 
                   port: int = 8000) -> Any:
    """Create ASGI application for any MCP server instance."""
    return server_instance.mcp.http_app()


# Factory functions for different server types
def create_postgres_asgi_app(host: str = "127.0.0.1", port: int = 8010) -> Any:
    """Create ASGI app for PostgreSQL MCP server."""
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../bases/example/postgres_mcp_server"))
    from core import PostgreSQLMCPServer
    server = PostgreSQLMCPServer("PostgreSQL MCP Server")
    return server.mcp.http_app()


def create_clickhouse_asgi_app(host: str = "127.0.0.1", port: int = 8009) -> Any:
    """Create ASGI app for ClickHouse MCP server."""
    import sys
    import os
    # Clear sys.path and add the correct path
    sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/clickhouse_mcp_server")] + sys.path
    from core import ClickHouseMCPServer
    server = ClickHouseMCPServer("ClickHouse MCP Server")
    return server.mcp.http_app()


def create_github_asgi_app(host: str = "127.0.0.1", port: int = 8011) -> Any:
    """Create ASGI app for GitHub MCP server."""
    import sys
    import os
    # Clear sys.path and add the correct path
    sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/github_mcp_server")] + sys.path
    from core import GitHubMCPServer
    server = GitHubMCPServer("GitHub MCP Server")
    return server.mcp.http_app()


def create_business_asgi_app(host: str = "127.0.0.1", port: int = 8008) -> Any:
    """Create ASGI app for Business MCP server."""
    import sys
    import os
    # Clear sys.path and add the correct path
    sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/business_mcp_server")] + sys.path
    from core import BusinessMCPServer
    server = BusinessMCPServer("Business MCP Server")
    return server.mcp.http_app()


def create_microservice_asgi_app(service_name: str, host: str = "127.0.0.1", port: int = 8000) -> Any:
    """Create ASGI app for a specific microservice."""
    deployment = ASGIDeployment()
    
    # Import the appropriate server based on service name
    if service_name == "postgres":
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../bases/example/postgres_mcp_server"))
        from core import PostgreSQLMCPServer
        server = PostgreSQLMCPServer("PostgreSQL MCP Server")
        deployment.add_server("postgres", server, host, port, "/mcp")
        return deployment.create_microservice_asgi_app("postgres")
    
    elif service_name == "clickhouse":
        import sys
        import os
        # Clear sys.path and add the correct path
        sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/clickhouse_mcp_server")] + sys.path
        from core import ClickHouseMCPServer
        server = ClickHouseMCPServer("ClickHouse MCP Server")
        deployment.add_server("clickhouse", server, host, port, "/mcp")
        return deployment.create_microservice_asgi_app("clickhouse")
    
    elif service_name == "github":
        import sys
        import os
        # Clear sys.path and add the correct path
        sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/github_mcp_server")] + sys.path
        from core import GitHubMCPServer
        server = GitHubMCPServer("GitHub MCP Server")
        deployment.add_server("github", server, host, port, "/mcp")
        return deployment.create_microservice_asgi_app("github")
    
    elif service_name == "business":
        import sys
        import os
        # Clear sys.path and add the correct path
        sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/business_mcp_server")] + sys.path
        from core import BusinessMCPServer
        server = BusinessMCPServer("Business MCP Server")
        deployment.add_server("business", server, host, port, "/mcp")
        return deployment.create_microservice_asgi_app("business")
    
    else:
        raise ValueError(f"Unknown service name: {service_name}")


def create_multi_service_asgi_app(host: str = "127.0.0.1", port: int = 8000) -> Any:
    """Create ASGI app that mounts all MCP servers as microservices."""
    deployment = ASGIDeployment()
    
    # Add all available servers
    try:
        # PostgreSQL server
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../bases/example/postgres_mcp_server"))
        from core import PostgreSQLMCPServer
        postgres_server = PostgreSQLMCPServer("PostgreSQL MCP Server")
        deployment.add_server("postgres", postgres_server, host, 8010, "/mcp")
    except ImportError:
        pass
    
    try:
        # ClickHouse server
        import sys
        import os
        # Clear sys.path and add the correct path
        sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/clickhouse_mcp_server")] + sys.path
        from core import ClickHouseMCPServer
        clickhouse_server = ClickHouseMCPServer("ClickHouse MCP Server")
        deployment.add_server("clickhouse", clickhouse_server, host, 8009, "/mcp")
    except ImportError:
        pass
    
    try:
        # GitHub server
        import sys
        import os
        # Clear sys.path and add the correct path
        sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/github_mcp_server")] + sys.path
        from core import GitHubMCPServer
        github_server = GitHubMCPServer("GitHub MCP Server")
        deployment.add_server("github", github_server, host, 8011, "/mcp")
    except ImportError:
        pass
    
    try:
        # Business server
        import sys
        import os
        # Clear sys.path and add the correct path
        sys.path = [os.path.join(os.path.dirname(__file__), "../../../bases/example/business_mcp_server")] + sys.path
        from core import BusinessMCPServer
        business_server = BusinessMCPServer("Business MCP Server")
        deployment.add_server("business", business_server, host, 8008, "/mcp")
    except ImportError:
        pass
    
    return deployment.create_multi_service_asgi_app()
