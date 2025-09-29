"""
Market Intelligence MCP Server

Provides comprehensive market intelligence tools for trend analysis,
competitor tracking, niche identification, and market sizing.
"""

from .core import MarketIntelligenceMCPServer, create_app, main

__all__ = [
    "MarketIntelligenceMCPServer",
    "create_app", 
    "main"
]
