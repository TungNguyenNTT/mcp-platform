"""
Customer Intelligence MCP Inspector Integration Tests
Tests the Customer Intelligence MCP Server using MCP Inspector functionality.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

import httpx
import structlog

logger = structlog.get_logger(__name__)


class CustomerIntelligenceMCPInspector:
    """Customer Intelligence MCP Inspector for testing."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the MCP inspector."""
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.client = httpx.AsyncClient(timeout=30.0)
        
    async def test_server_health(self) -> bool:
        """Test server health endpoint."""
        try:
            logger.info("Testing server health")
            
            response = await self.client.get(f"{self.base_url}/health")
            
            if response.status_code == 200:
                health_data = response.json()
                logger.info("Server health check passed", health=health_data)
                return True
            else:
                logger.error("Server health check failed", status_code=response.status_code)
                return False
                
        except Exception as e:
            logger.error("Server health check failed with exception", error=str(e))
            return False
    
    async def test_mcp_endpoint(self) -> bool:
        """Test MCP endpoint availability."""
        try:
            logger.info("Testing MCP endpoint")
            
            response = await self.client.get(
                self.mcp_url,
                headers={"Accept": "text/event-stream"}
            )
            
            if response.status_code == 200:
                logger.info("MCP endpoint is accessible")
                return True
            else:
                logger.error("MCP endpoint failed", status_code=response.status_code)
                return False
                
        except Exception as e:
            logger.error("MCP endpoint test failed with exception", error=str(e))
            return False
    
    async def test_tool_listing(self) -> bool:
        """Test MCP tool listing."""
        try:
            logger.info("Testing MCP tool listing")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/list",
                headers={"Content-Type": "application/json"},
                json={}
            )
            
            if response.status_code == 200:
                tools_data = response.json()
                tools = tools_data.get("tools", [])
                logger.info(f"Found {len(tools)} MCP tools", tools=[tool.get("name") for tool in tools])
                
                # Validate expected tools
                expected_tools = [
                    "get_customer_360_view",
                    "analyze_customer_sentiment",
                    "segment_customers",
                    "predict_customer_behavior",
                    "generate_support_tickets",
                    "query_customer_data",
                    "update_customer_profile",
                    "sync_customer_feedback",
                    "get_health_status",
                    "get_metrics_summary",
                    "get_performance_recommendations",
                    "get_alerts",
                    "get_system_status"
                ]
                
                tool_names = [tool.get("name") for tool in tools]
                missing_tools = [tool for tool in expected_tools if tool not in tool_names]
                
                if missing_tools:
                    logger.error("Missing expected tools", missing=missing_tools)
                    return False
                
                logger.info("✅ All expected tools found")
                return True
            else:
                logger.error("Tool listing failed", status_code=response.status_code)
                return False
                
        except Exception as e:
            logger.error("Tool listing test failed with exception", error=str(e))
            return False
    
    async def test_get_customer_360_view(self) -> bool:
        """Test get_customer_360_view tool."""
        try:
            logger.info("Testing get_customer_360_view tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "get_customer_360_view",
                    "arguments": {
                        "customer_id": "CUST-12345"
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("get_customer_360_view tool executed successfully", result=result)
                
                # Validate response structure
                if "content" in result and isinstance(result["content"], list):
                    logger.info("✅ get_customer_360_view test passed")
                    return True
                else:
                    logger.error("Invalid response structure", result=result)
                    return False
            else:
                logger.error("get_customer_360_view tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("get_customer_360_view test failed with exception", error=str(e))
            return False
    
    async def test_analyze_customer_sentiment(self) -> bool:
        """Test analyze_customer_sentiment tool."""
        try:
            logger.info("Testing analyze_customer_sentiment tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "analyze_customer_sentiment",
                    "arguments": {
                        "customer_id": "CUST-67890",
                        "time_period": "30d"
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("analyze_customer_sentiment tool executed successfully", result=result)
                logger.info("✅ analyze_customer_sentiment test passed")
                return True
            else:
                logger.error("analyze_customer_sentiment tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("analyze_customer_sentiment test failed with exception", error=str(e))
            return False
    
    async def test_segment_customers(self) -> bool:
        """Test segment_customers tool."""
        try:
            logger.info("Testing segment_customers tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "segment_customers",
                    "arguments": {
                        "criteria": {
                            "lifetime_value": {"min": 1000},
                            "purchase_frequency": {"min": 3}
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("segment_customers tool executed successfully", result=result)
                logger.info("✅ segment_customers test passed")
                return True
            else:
                logger.error("segment_customers tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("segment_customers test failed with exception", error=str(e))
            return False
    
    async def test_predict_customer_behavior(self) -> bool:
        """Test predict_customer_behavior tool."""
        try:
            logger.info("Testing predict_customer_behavior tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "predict_customer_behavior",
                    "arguments": {
                        "customer_id": "CUST-11111",
                        "prediction_types": ["next_purchase", "churn_risk"]
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("predict_customer_behavior tool executed successfully", result=result)
                logger.info("✅ predict_customer_behavior test passed")
                return True
            else:
                logger.error("predict_customer_behavior tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("predict_customer_behavior test failed with exception", error=str(e))
            return False
    
    async def test_generate_support_tickets(self) -> bool:
        """Test generate_support_tickets tool."""
        try:
            logger.info("Testing generate_support_tickets tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "generate_support_tickets",
                    "arguments": {
                        "customer_id": "CUST-22222",
                        "issue_description": "My order is late and I need it urgently"
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("generate_support_tickets tool executed successfully", result=result)
                logger.info("✅ generate_support_tickets test passed")
                return True
            else:
                logger.error("generate_support_tickets tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("generate_support_tickets test failed with exception", error=str(e))
            return False
    
    async def test_query_customer_data(self) -> bool:
        """Test query_customer_data tool."""
        try:
            logger.info("Testing query_customer_data tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "query_customer_data",
                    "arguments": {
                        "query": "SELECT customer_id, email FROM customers LIMIT 5",
                        "limit": 100
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("query_customer_data tool executed successfully", result=result)
                logger.info("✅ query_customer_data test passed")
                return True
            else:
                logger.error("query_customer_data tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("query_customer_data test failed with exception", error=str(e))
            return False
    
    async def test_get_health_status(self) -> bool:
        """Test get_health_status tool."""
        try:
            logger.info("Testing get_health_status tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "get_health_status",
                    "arguments": {}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("get_health_status tool executed successfully", result=result)
                logger.info("✅ get_health_status test passed")
                return True
            else:
                logger.error("get_health_status tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("get_health_status test failed with exception", error=str(e))
            return False
    
    async def test_get_system_status(self) -> bool:
        """Test get_system_status tool."""
        try:
            logger.info("Testing get_system_status tool")
            
            response = await self.client.post(
                f"{self.mcp_url}/tools/call",
                headers={"Content-Type": "application/json"},
                json={
                    "name": "get_system_status",
                    "arguments": {}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info("get_system_status tool executed successfully", result=result)
                logger.info("✅ get_system_status test passed")
                return True
            else:
                logger.error("get_system_status tool failed", status_code=response.status_code, response=response.text)
                return False
                
        except Exception as e:
            logger.error("get_system_status test failed with exception", error=str(e))
            return False
    
    async def run_all_tests(self) -> bool:
        """Run all MCP Inspector tests."""
        logger.info("Starting Customer Intelligence MCP Inspector Tests")
        
        tests = [
            self.test_server_health,
            self.test_mcp_endpoint,
            self.test_tool_listing,
            self.test_get_customer_360_view,
            self.test_analyze_customer_sentiment,
            self.test_segment_customers,
            self.test_predict_customer_behavior,
            self.test_generate_support_tickets,
            self.test_query_customer_data,
            self.test_get_health_status,
            self.test_get_system_status,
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
        
        logger.info(f"MCP Inspector Tests Summary: {passed}/{total} tests passed")
        
        if passed == total:
            logger.info("🎉 All Customer Intelligence MCP Inspector tests passed!")
            return True
        else:
            logger.error(f"❌ {total - passed} tests failed")
            return False
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


async def main():
    """Main entry point."""
    print("🧪 Customer Intelligence MCP Inspector Integration Tests")
    print("=" * 70)
    
    inspector = CustomerIntelligenceMCPInspector()
    
    try:
        success = await inspector.run_all_tests()
        
        if success:
            print("\n🎉 All MCP Inspector tests passed! Customer Intelligence MCP Server is working correctly.")
            sys.exit(0)
        else:
            print("\n❌ Some MCP Inspector tests failed. Please check the logs for details.")
            sys.exit(1)
    finally:
        await inspector.close()


if __name__ == "__main__":
    asyncio.run(main())
