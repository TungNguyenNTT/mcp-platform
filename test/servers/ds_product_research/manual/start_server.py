"""
Manual Server Start Script for DS Product Research MCP Server
"""

import asyncio
import sys
import os
import signal
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from bases.mcp.ds_product_research.core import create_app
import uvicorn


class ServerManager:
    """Manages the DS Product Research MCP Server."""
    
    def __init__(self):
        self.server = None
        self.shutdown_event = asyncio.Event()
    
    async def start_server(self, host: str = "0.0.0.0", port: int = 8000):
        """Start the MCP server."""
        print("🚀 Starting DS Product Research MCP Server...")
        print(f"   Host: {host}")
        print(f"   Port: {port}")
        print(f"   MCP Endpoint: http://{host}:{port}/mcp")
        print(f"   Health Check: http://{host}:{port}/health")
        print("=" * 60)
        
        # Create the FastAPI app
        app = create_app()
        
        # Configure uvicorn
        config = uvicorn.Config(
            app=app,
            host=host,
            port=port,
            log_level="info",
            access_log=True,
            reload=False,  # Disable reload for production-like testing
        )
        
        self.server = uvicorn.Server(config)
        
        # Set up signal handlers for graceful shutdown
        def signal_handler(signum, frame):
            print(f"\n🛑 Received signal {signum}, shutting down gracefully...")
            self.shutdown_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            # Start the server
            await self.server.serve()
        except Exception as e:
            print(f"❌ Server error: {e}")
            raise
        finally:
            print("✅ Server shutdown complete")
    
    async def stop_server(self):
        """Stop the server gracefully."""
        if self.server:
            print("🛑 Stopping server...")
            self.server.should_exit = True
            await self.shutdown_event.wait()


async def main():
    """Main function to start the server."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Start DS Product Research MCP Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    
    args = parser.parse_args()
    
    server_manager = ServerManager()
    
    try:
        await server_manager.start_server(host=args.host, port=args.port)
    except KeyboardInterrupt:
        print("\n🛑 Keyboard interrupt received")
    except Exception as e:
        print(f"❌ Server failed to start: {e}")
        sys.exit(1)
    finally:
        await server_manager.stop_server()


if __name__ == "__main__":
    asyncio.run(main())
