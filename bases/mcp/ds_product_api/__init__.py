"""
DS Product API MCP Server
Provides comprehensive DS Product API integration with all 100+ endpoints across 8 controllers.
"""

from .core import DSProductAPIMCPServer, create_app, main

__all__ = ["DSProductAPIMCPServer", "create_app", "main"]
