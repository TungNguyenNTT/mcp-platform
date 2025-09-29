"""
Shopify MCP Server

This package contains the Shopify MCP server implementation for e-commerce platform integration.
"""

from .core import ShopifyMCPServer, create_app, main

__all__ = ["ShopifyMCPServer", "create_app", "main"]
