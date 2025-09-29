"""
Customer Intelligence LangGraph Agent Integration Tests
Tests the integration between Customer Intelligence MCP Server and LangGraph agent.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters import MultiServerMCPClient
import structlog

logger = structlog.get_logger(__name__)


class CustomerIntelligenceAgent:
    """Customer Intelligence LangGraph Agent for testing."""
    
    def __init__(self, openai_api_key: str):
        """Initialize the agent."""
        self.openai_api_key = openai_api_key
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=openai_api_key,
            temperature=0.1
        )
        self.mcp_client = None
        self.tools = []
        
    async def initialize(self):
        """Initialize the MCP client and load tools."""
        try:
            logger.info("Initializing Customer Intelligence MCP Client")
            
            # Initialize MCP client
            self.mcp_client = MultiServerMCPClient()
            
            # Add Customer Intelligence MCP Server
            await self.mcp_client.add_server(
                name="customer_intelligence",
                transport="http",
                url="http://localhost:8000/mcp"
            )
            
            # Load tools
            self.tools = await self.mcp_client.get_tools()
            logger.info(f"Loaded {len(self.tools)} Customer Intelligence tools")
            
            # Bind tools to LLM
            self.llm_with_tools = self.llm.bind_tools(self.tools)
            
            logger.info("Customer Intelligence Agent initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Customer Intelligence Agent", error=str(e))
            raise
    
    async def chat(self, message: str) -> str:
        """Chat with the agent."""
        try:
            logger.info("Processing customer intelligence query", message=message)
            
            # Create messages
            messages = [HumanMessage(content=message)]
            
            # Get response from LLM with tools
            response = await self.llm_with_tools.ainvoke(messages)
            
            # Handle tool calls if any
            if response.tool_calls:
                logger.info(f"Agent made {len(response.tool_calls)} tool calls")
                
                # Execute tool calls
                tool_results = []
                for tool_call in response.tool_calls:
                    try:
                        result = await self.mcp_client.call_tool(
                            server_name="customer_intelligence",
                            tool_name=tool_call["name"],
                            arguments=tool_call["args"]
                        )
                        tool_results.append(result)
                        logger.info(f"Tool {tool_call['name']} executed successfully")
                    except Exception as e:
                        logger.error(f"Tool {tool_call['name']} failed", error=str(e))
                        tool_results.append(f"Error: {str(e)}")
                
                # Create follow-up message with tool results
                follow_up_message = HumanMessage(
                    content=f"Tool results: {tool_results}"
                )
                messages.append(follow_up_message)
                
                # Get final response
                final_response = await self.llm_with_tools.ainvoke(messages)
                return final_response.content
            else:
                return response.content
                
        except Exception as e:
            logger.error("Failed to process query", error=str(e))
            return f"Error processing query: {str(e)}"
    
    async def close(self):
        """Close the MCP client."""
        if self.mcp_client:
            await self.mcp_client.close()


async def test_customer_360_analysis():
    """Test customer 360 analysis scenario."""
    logger.info("Testing Customer 360 Analysis")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Get a comprehensive 360-degree view of customer 'CUST-12345' including their profile, sentiment, behavior patterns, and support history."
        )
        
        logger.info("Customer 360 Analysis Response", response=response)
        
        # Validate response
        assert "customer" in response.lower()
        assert len(response) > 100  # Should be comprehensive
        
        logger.info("✅ Customer 360 Analysis test passed")
        return True
        
    except Exception as e:
        logger.error("❌ Customer 360 Analysis test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def test_sentiment_analysis():
    """Test sentiment analysis scenario."""
    logger.info("Testing Sentiment Analysis")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Analyze the sentiment of customer 'CUST-67890' over the last 30 days and provide recommendations for improving their experience."
        )
        
        logger.info("Sentiment Analysis Response", response=response)
        
        # Validate response
        assert "sentiment" in response.lower()
        assert "recommendation" in response.lower()
        
        logger.info("✅ Sentiment Analysis test passed")
        return True
        
    except Exception as e:
        logger.error("❌ Sentiment Analysis test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def test_customer_segmentation():
    """Test customer segmentation scenario."""
    logger.info("Testing Customer Segmentation")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Segment our customers based on lifetime value, purchase frequency, and engagement level to create targeted marketing campaigns."
        )
        
        logger.info("Customer Segmentation Response", response=response)
        
        # Validate response
        assert "segment" in response.lower()
        assert "customer" in response.lower()
        
        logger.info("✅ Customer Segmentation test passed")
        return True
        
    except Exception as e:
        logger.error("❌ Customer Segmentation test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def test_behavior_prediction():
    """Test behavior prediction scenario."""
    logger.info("Testing Behavior Prediction")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Predict the next purchase behavior and churn risk for customer 'CUST-11111' and provide retention recommendations."
        )
        
        logger.info("Behavior Prediction Response", response=response)
        
        # Validate response
        assert "predict" in response.lower() or "churn" in response.lower()
        assert "recommendation" in response.lower()
        
        logger.info("✅ Behavior Prediction test passed")
        return True
        
    except Exception as e:
        logger.error("❌ Behavior Prediction test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def test_support_automation():
    """Test support automation scenario."""
    logger.info("Testing Support Automation")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Generate an automated support ticket for customer 'CUST-22222' who reported 'My order is late and I need it urgently'."
        )
        
        logger.info("Support Automation Response", response=response)
        
        # Validate response
        assert "ticket" in response.lower() or "support" in response.lower()
        
        logger.info("✅ Support Automation test passed")
        return True
        
    except Exception as e:
        logger.error("❌ Support Automation test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def test_customer_data_query():
    """Test customer data query scenario."""
    logger.info("Testing Customer Data Query")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Query customer data to find all high-value customers who made purchases in the last 90 days and analyze their preferences."
        )
        
        logger.info("Customer Data Query Response", response=response)
        
        # Validate response
        assert "customer" in response.lower()
        assert "data" in response.lower() or "query" in response.lower()
        
        logger.info("✅ Customer Data Query test passed")
        return True
        
    except Exception as e:
        logger.error("❌ Customer Data Query test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def test_system_health():
    """Test system health check scenario."""
    logger.info("Testing System Health Check")
    
    agent = CustomerIntelligenceAgent(os.getenv("OPENAI_API_KEY"))
    await agent.initialize()
    
    try:
        response = await agent.chat(
            "Check the current system health status and provide performance recommendations for the Customer Intelligence server."
        )
        
        logger.info("System Health Check Response", response=response)
        
        # Validate response
        assert "health" in response.lower() or "status" in response.lower()
        
        logger.info("✅ System Health Check test passed")
        return True
        
    except Exception as e:
        logger.error("❌ System Health Check test failed", error=str(e))
        return False
    finally:
        await agent.close()


async def run_all_tests():
    """Run all integration tests."""
    logger.info("Starting Customer Intelligence LangGraph Agent Integration Tests")
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY environment variable not set")
        return False
    
    tests = [
        test_customer_360_analysis,
        test_sentiment_analysis,
        test_customer_segmentation,
        test_behavior_prediction,
        test_support_automation,
        test_customer_data_query,
        test_system_health,
    ]
    
    results = []
    
    for test in tests:
        try:
            result = await test()
            results.append(result)
        except Exception as e:
            logger.error(f"Test {test.__name__} failed with exception", error=str(e))
            results.append(False)
    
    # Summary
    passed = sum(results)
    total = len(results)
    
    logger.info(f"Integration Tests Summary: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All Customer Intelligence integration tests passed!")
        return True
    else:
        logger.error(f"❌ {total - passed} tests failed")
        return False


async def main():
    """Main entry point."""
    print("🧪 Customer Intelligence LangGraph Agent Integration Tests")
    print("=" * 70)
    
    success = await run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Customer Intelligence integration is working correctly.")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the logs for details.")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
