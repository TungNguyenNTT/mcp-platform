"""
Integration Servers MCP Server

This package contains the MCP server implementation for integration servers,
providing tools for third-party platform integrations including e-commerce
platforms, payment processors, shipping providers, and data synchronization.
"""

from .core import IntegrationServersMCPServer, create_app, main

__all__ = [
    "IntegrationServersMCPServer",
    "create_app",
    "main",
]
