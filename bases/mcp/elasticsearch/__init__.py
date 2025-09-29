"""
Elasticsearch MCP Server

This package contains the MCP server implementation for Elasticsearch integration,
providing tools for search operations, analytics, data indexing, and real-time monitoring.
"""

from .core import ElasticsearchMCPServer, create_app, main

__all__ = [
    "ElasticsearchMCPServer",
    "create_app",
    "main",
]
