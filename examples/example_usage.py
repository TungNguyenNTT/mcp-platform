#!/usr/bin/env python3
"""
Example usage of DS Product Research MCP Server
"""

import asyncio
import json
from bases.mcp.ds_product_research.core import DSProductResearchMCPServer
from components.mcp.ds_product_research.database import DatabaseManager, DatabaseConfig
from components.mcp.ds_product_research.cache import CacheManager, CacheConfig


async def main():
    """Main example function"""
    print("🚀 DS Product Research MCP Server Example")
    print("=" * 50)
    
    # Initialize database and cache managers
    print("📊 Initializing database and cache managers...")
    db_config = DatabaseConfig()
    db_manager = DatabaseManager(db_config)
    
    cache_config = CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    # Initialize the MCP server
    print("🔧 Creating MCP server...")
    server = DSProductResearchMCPServer(
        name="DS Product Research MCP Server",
        db_manager=db_manager,
        cache_manager=cache_manager
    )
    
    print("✅ MCP server created successfully!")
    print(f"📝 Server name: {server.name}")
    print(f"🛠️  Available tools: {len(server.mcp._tools)}")
    
    # List available tools
    print("\n📋 Available MCP Tools:")
    print("-" * 30)
    for tool_name, tool in server.mcp._tools.items():
        print(f"  • {tool_name}: {tool.description[:80]}...")
    
    # Example 1: List markets
    print("\n🔍 Example 1: Listing markets")
    print("-" * 30)
    try:
        # Get the list_markets tool
        list_markets_tool = server.mcp._tools.get("list_markets")
        if list_markets_tool:
            result = await list_markets_tool.func(
                filters={"category": "Electronics", "region": "US"},
                pagination={"page": 1, "page_size": 5}
            )
            print(f"✅ Found {len(result['markets'])} markets")
            for market in result['markets'][:3]:  # Show first 3
                print(f"  📈 {market['name']} ({market['category']}) - Growth: {market['growth_rate']:.1%}")
        else:
            print("❌ list_markets tool not found")
    except Exception as e:
        print(f"❌ Error listing markets: {e}")
    
    # Example 2: Get product details
    print("\n🔍 Example 2: Getting product details")
    print("-" * 30)
    try:
        get_product_detail_tool = server.mcp._tools.get("get_product_detail")
        if get_product_detail_tool:
            result = await get_product_detail_tool.func(
                product_id="product_123",
                detail_config={"include_competitors": True}
            )
            print(f"✅ Product: {result['title']}")
            print(f"  💰 Price: ${result['price']} {result['currency']}")
            print(f"  📊 Demand Score: {result['market_analysis']['demand_score']:.1%}")
            print(f"  🏪 Supplier: {result['supplier']['name']} (Rating: {result['supplier']['rating']}/5)")
        else:
            print("❌ get_product_detail tool not found")
    except Exception as e:
        print(f"❌ Error getting product details: {e}")
    
    # Example 3: Analyze sales volume
    print("\n🔍 Example 3: Analyzing sales volume")
    print("-" * 30)
    try:
        analyze_sales_volume_tool = server.mcp._tools.get("analyze_sales_volume")
        if analyze_sales_volume_tool:
            result = await analyze_sales_volume_tool.func(
                product_id="product_123",
                time_period="30d",
                analysis_config={"include_forecast": True}
            )
            trends = result['sales_volume_trends']
            print(f"✅ Sales Volume Analysis for {result['time_period']}")
            print(f"  📈 Current Volume: {trends['current_volume']:,}")
            print(f"  📊 Growth Rate: {trends['growth_rate']:.1%}")
            print(f"  📈 Trend Direction: {trends['trend_direction']}")
            print(f"  🔮 Next 30 days forecast: {result['forecast']['next_30_days']:,}")
        else:
            print("❌ analyze_sales_volume tool not found")
    except Exception as e:
        print(f"❌ Error analyzing sales volume: {e}")
    
    # Example 4: Search markets
    print("\n🔍 Example 4: Searching markets")
    print("-" * 30)
    try:
        search_markets_tool = server.mcp._tools.get("search_markets")
        if search_markets_tool:
            result = await search_markets_tool.func(
                query="wireless headphones",
                search_config={"include_forecast": True}
            )
            print(f"✅ Found {len(result['markets'])} markets for 'wireless headphones'")
            for market in result['markets'][:3]:  # Show first 3
                print(f"  🎯 {market['name']} - Relevance: {market['relevance_score']:.2f}")
        else:
            print("❌ search_markets tool not found")
    except Exception as e:
        print(f"❌ Error searching markets: {e}")
    
    # Example 5: Health check
    print("\n🔍 Example 5: Health check")
    print("-" * 30)
    try:
        health_check_tool = server.mcp._tools.get("get_ds_research_health_status")
        if health_check_tool:
            result = await health_check_tool.func()
            print(f"✅ Health Status: {result['status']}")
            print(f"  🕐 Response Time: {result['response_time_ms']}ms")
            for component, status in result['components'].items():
                print(f"  🔧 {component}: {status['status']} ({status['response_time_ms']}ms)")
        else:
            print("❌ health check tool not found")
    except Exception as e:
        print(f"❌ Error checking health: {e}")
    
    print("\n🎉 Example completed successfully!")
    print("\n💡 To run the MCP server:")
    print("   python -m bases.mcp.ds_product_research.core")
    print("\n💡 To use with MCP client:")
    print("   from mcp import ClientSession, StdioServerParameters")
    print("   # ... (see README.md for full example)")


if __name__ == "__main__":
    asyncio.run(main())
