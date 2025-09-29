"""
Enterprise Data Models MCP Server

Provides comprehensive access to all Pydantic data models from the Enterprise AI-Driven Polyglot Database Architecture.
"""

from .core import create_app, EnterpriseDataModelsMCPServer

__all__ = [
    "create_app",
    "EnterpriseDataModelsMCPServer",
]
