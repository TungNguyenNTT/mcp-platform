"""
Enterprise Data Models LangGraph Agent Integration Tests

Integration tests for Enterprise Data Models LangGraph agent.
"""

import asyncio
import logging
import pytest
from typing import Dict, Any, List
from datetime import datetime

# Add project root to path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from components.mcp.enterprise_data_models_langgraph.core import create_enterprise_data_models_agent

logger = logging.getLogger(__name__)


class TestEnterpriseDataModelsAgent:
    """Test suite for Enterprise Data Models LangGraph agent."""
    
    def __init__(self):
        self.agent = None
        
    async def setup_agent(self, use_mcp_server: bool = False):
        """Setup the agent for testing."""
        try:
            self.agent = create_enterprise_data_models_agent(
                model_name="gpt-4o-mini",
                temperature=0.1,
                use_mcp_server=use_mcp_server,
                max_iterations=5
            )
            logger.info("✅ Agent setup completed")
            return True
        except Exception as e:
            logger.error(f"❌ Agent setup failed: {e}")
            return False
    
    def test_agent_creation(self) -> bool:
        """Test agent creation."""
        try:
            agent = create_enterprise_data_models_agent()
            assert agent is not None
            assert hasattr(agent, 'run')
            assert hasattr(agent, 'arun')
            assert hasattr(agent, 'get_available_tools')
            
            logger.info("✅ Agent creation test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Agent creation test failed: {e}")
            return False
    
    def test_available_tools(self) -> bool:
        """Test available tools."""
        try:
            agent = create_enterprise_data_models_agent()
            tools = agent.get_available_tools()
            
            assert isinstance(tools, list)
            assert len(tools) >= 20  # Should have 20+ tools
            
            tool_names = agent.get_tool_names()
            assert len(tool_names) == len(tools)
            
            # Check for key tools
            expected_tools = [
                "get_product_model",
                "get_user_model",
                "get_store_model",
                "get_market_trend_model",
                "get_customer_behavior_model",
                "get_system_monitoring_model",
                "get_ai_discovery_model",
                "get_universal_framework_models",
                "validate_model_data",
                "serialize_model_to_database",
                "deserialize_model_from_database",
                "create_model_instance",
                "get_model_schema",
                "get_model_validation_rules",
                "get_model_field_documentation",
                "get_base_entity_model",
                "get_validation_mixin",
                "get_serialization_utils",
                "get_model_factory",
                "get_model_builder",
                "get_model_performance_metrics",
                "get_metrics_summary",
                "get_health_status"
            ]
            
            for expected_tool in expected_tools:
                assert expected_tool in tool_names, f"Missing tool: {expected_tool}"
            
            logger.info(f"✅ Available tools test passed - {len(tools)} tools available")
            return True
        except Exception as e:
            logger.error(f"❌ Available tools test failed: {e}")
            return False
    
    async def test_basic_agent_response(self) -> bool:
        """Test basic agent response."""
        try:
            if not self.agent:
                await self.setup_agent()
            
            test_message = "Hello, can you help me with data models?"
            response = await self.agent.arun(test_message)
            
            assert response is not None
            assert isinstance(response, str)
            assert len(response) > 0
            
            logger.info("✅ Basic agent response test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Basic agent response test failed: {e}")
            return False
    
    async def test_model_operations(self) -> bool:
        """Test model operations through agent."""
        try:
            if not self.agent:
                await self.setup_agent()
            
            test_scenarios = [
                "Get the Product model schema and show me the available fields",
                "Create a new product instance with name 'Test Product' and price 99.99",
                "Validate this product data: {'name': 'Test', 'price': 50, 'category': 'Electronics'}",
                "Show me the MarketTrend model and its capabilities",
                "Get the universal framework models available",
                "Explain the data validation rules for the User model",
                "Show me the performance metrics for model operations",
                "Get the health status of the system"
            ]
            
            for i, scenario in enumerate(test_scenarios):
                logger.info(f"Testing scenario {i+1}: {scenario[:50]}...")
                response = await self.agent.arun(scenario)
                
                assert response is not None
                assert isinstance(response, str)
                assert len(response) > 0
                
                # Check for common error patterns
                assert "error" not in response.lower() or "validation" in response.lower()
            
            logger.info("✅ Model operations test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Model operations test failed: {e}")
            return False
    
    async def test_data_validation_scenarios(self) -> bool:
        """Test data validation scenarios."""
        try:
            if not self.agent:
                await self.setup_agent()
            
            validation_scenarios = [
                {
                    "message": "Validate this product data: {'name': 'Valid Product', 'source_platform': 'aliexpress', 'price': 99.99}",
                    "should_pass": True
                },
                {
                    "message": "Validate this invalid product data: {'name': 'Test', 'price': -50}",
                    "should_pass": False
                },
                {
                    "message": "Validate this user data: {'email': 'test@example.com', 'first_name': 'John'}",
                    "should_pass": True
                },
                {
                    "message": "Validate this store data: {'name': 'Test Store', 'platform': 'shopify'}",
                    "should_pass": True
                }
            ]
            
            for i, scenario in enumerate(validation_scenarios):
                logger.info(f"Testing validation scenario {i+1}")
                response = await self.agent.arun(scenario["message"])
                
                assert response is not None
                assert isinstance(response, str)
                assert len(response) > 0
                
                # The response should contain validation information
                assert any(keyword in response.lower() for keyword in [
                    "valid", "invalid", "validation", "error", "required", "field"
                ])
            
            logger.info("✅ Data validation scenarios test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Data validation scenarios test failed: {e}")
            return False
    
    async def test_serialization_operations(self) -> bool:
        """Test serialization operations."""
        try:
            if not self.agent:
                await self.setup_agent()
            
            serialization_scenarios = [
                "Serialize a Product model to PostgreSQL format",
                "Convert a User model to ClickHouse analytics format",
                "Show me how to serialize data to Elasticsearch format",
                "Explain the serialization process for different databases"
            ]
            
            for i, scenario in enumerate(serialization_scenarios):
                logger.info(f"Testing serialization scenario {i+1}")
                response = await self.agent.arun(scenario)
                
                assert response is not None
                assert isinstance(response, str)
                assert len(response) > 0
            
            logger.info("✅ Serialization operations test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Serialization operations test failed: {e}")
            return False
    
    async def test_ai_enhanced_operations(self) -> bool:
        """Test AI-enhanced operations."""
        try:
            if not self.agent:
                await self.setup_agent()
            
            ai_scenarios = [
                "Generate vector embeddings for a Product model",
                "Show me AI insights for market trends",
                "Explain how AI discovery works for products",
                "Get customer behavior analytics with AI insights"
            ]
            
            for i, scenario in enumerate(ai_scenarios):
                logger.info(f"Testing AI scenario {i+1}")
                response = await self.agent.arun(scenario)
                
                assert response is not None
                assert isinstance(response, str)
                assert len(response) > 0
            
            logger.info("✅ AI-enhanced operations test passed")
            return True
        except Exception as e:
            logger.error(f"❌ AI-enhanced operations test failed: {e}")
            return False
    
    async def test_error_handling(self) -> bool:
        """Test error handling scenarios."""
        try:
            if not self.agent:
                await self.setup_agent()
            
            error_scenarios = [
                "Get a model that doesn't exist: 'NonExistentModel'",
                "Validate data with completely wrong structure",
                "Serialize to an unsupported database type",
                "Create a model with invalid parameters"
            ]
            
            for i, scenario in enumerate(error_scenarios):
                logger.info(f"Testing error scenario {i+1}")
                response = await self.agent.arun(scenario)
                
                assert response is not None
                assert isinstance(response, str)
                assert len(response) > 0
                
                # Should handle errors gracefully
                assert "error" in response.lower() or "invalid" in response.lower() or "not found" in response.lower()
            
            logger.info("✅ Error handling test passed")
            return True
        except Exception as e:
            logger.error(f"❌ Error handling test failed: {e}")
            return False
    
    async def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results."""
        logger.info("🧪 Starting Enterprise Data Models Agent tests...")
        
        # Setup agent
        await self.setup_agent(use_mcp_server=False)  # Use mock tools for testing
        
        tests = [
            ("Agent Creation", self.test_agent_creation),
            ("Available Tools", self.test_available_tools),
            ("Basic Agent Response", self.test_basic_agent_response),
            ("Model Operations", self.test_model_operations),
            ("Data Validation Scenarios", self.test_data_validation_scenarios),
            ("Serialization Operations", self.test_serialization_operations),
            ("AI-Enhanced Operations", self.test_ai_enhanced_operations),
            ("Error Handling", self.test_error_handling),
        ]
        
        results = {}
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                if asyncio.iscoroutinefunction(test_func):
                    result = await test_func()
                else:
                    result = test_func()
                results[test_name] = result
                if result:
                    passed += 1
            except Exception as e:
                logger.error(f"❌ {test_name} failed with exception: {e}")
                results[test_name] = False
        
        logger.info(f"📊 Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            logger.info("🎉 All tests passed!")
        else:
            logger.warning(f"⚠️  {total - passed} tests failed")
        
        return results


async def main():
    """Main function to run tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Enterprise Data Models LangGraph Agent")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run tests
    tester = TestEnterpriseDataModelsAgent()
    results = await tester.run_all_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
