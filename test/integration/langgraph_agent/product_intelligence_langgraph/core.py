"""
Product Intelligence LangGraph Testing Base
Entry point for testing the Product Intelligence agent locally.
"""

import asyncio
import os
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from components.mcp.product_intelligence_langgraph.core import create_product_intelligence_agent, graph


async def test_product_intelligence_agent():
    """Test the Product Intelligence agent with various scenarios."""
    print("🧠 Product Intelligence LangGraph Agent Testing")
    print("=" * 60)
    
    agent = create_product_intelligence_agent()
    
    # Test scenarios
    test_scenarios = [
        {
            "name": "Product Details Analysis",
            "message": "Get detailed information about product ID 'LAPTOP-DELL-XPS13' including market context and competitive analysis."
        },
        {
            "name": "Performance Analysis",
            "message": "Analyze the performance of product 'SMARTPHONE-IPHONE15' over the last 30 days and provide optimization recommendations."
        },
        {
            "name": "Product Opportunities Discovery",
            "message": "Find high-potential product opportunities in the 'Electronics' category with a budget between $100 and $500."
        },
        {
            "name": "Product Comparison",
            "message": "Compare products 'LAPTOP-DELL-XPS13' and 'LAPTOP-MACBOOK-AIR' focusing on performance, price, and market position."
        },
        {
            "name": "Success Prediction",
            "message": "Predict the success potential of a new product with the following data: {'name': 'Wireless Headphones Pro', 'category': 'Audio', 'price': 199.99, 'features': ['noise_cancellation', 'wireless', 'long_battery']}."
        },
        {
            "name": "System Health Check",
            "message": "Check the current system health status and provide performance recommendations."
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n--- Test {i}: {scenario['name']} ---")
        print(f"Query: {scenario['message']}")
        print("\nAgent Response:")
        try:
            response = await agent.chat(scenario['message'], thread_id=f"test_{i}")
            print(response)
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("\n" + "=" * 60)
    
    print("\n✅ All Product Intelligence agent tests completed!")
    
    # Interactive mode
    print("\n🔄 Interactive Mode - Type 'quit' to exit")
    print("Ask me anything about products, performance, opportunities, or comparisons!")
    
    while True:
        try:
            user_input = input("\nYour question: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            if user_input:
                print("\nAgent:")
                response = await agent.chat(user_input, thread_id="interactive")
                print(response)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("\n👋 Thanks for testing the Product Intelligence agent!")


def main():
    """Main entry point for local testing."""
    # Check if OpenAI API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        return
    
    # Check if MCP server is configured
    mcp_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
    print(f"📡 Product Intelligence MCP Server: {mcp_url}")
    print("⚠️  Make sure the Product Intelligence MCP Server is running!")
    print("   Run: python projects/product_intelligence_project/start_mcp_server.py")
    print()
    
    # Run the async test function
    asyncio.run(test_product_intelligence_agent())


if __name__ == "__main__":
    main()