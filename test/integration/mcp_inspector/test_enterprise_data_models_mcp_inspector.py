"""
Enterprise Data Models MCP Inspector Integration Tests

Integration tests for Enterprise Data Models MCP Server using MCP Inspector.
"""

import asyncio
import json
import logging
import requests
import time
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class TestEnterpriseDataModelsMCPInspector:
    """Test suite for Enterprise Data Models MCP Inspector integration."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        
    def test_mcp_inspector_connection(self) -> bool:
        """Test MCP Inspector connection."""
        try:
            # Test basic MCP endpoint
            response = requests.get(f"{self.mcp_url}/", timeout=5)
            assert response.status_code == 200
            
            # Test MCP protocol endpoints
            endpoints = [
                "/tools/list",
                "/tools/call",
                "/resources/list",
                "/prompts/list"
            ]
            
            for endpoint in endpoints:
                response = requests.post(f"{self.mcp_url}{endpoint}", json={}, timeout=5)
                assert response.status_code == 200
                logger.info(f"✅ MCP endpoint {endpoint} accessible")
            
            logger.info("✅ MCP Inspector connection test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ MCP Inspector connection test failed: {e}")
            return False
    
    def test_tools_list_inspector_format(self) -> bool:
        """Test tools list in MCP Inspector format."""
        try:
            response = requests.post(
                f"{self.mcp_url}/tools/list",
                json={},
                timeout=10
            )
            assert response.status_code == 200
            
            tools_data = response.json()
            assert "tools" in tools_data
            
            tools = tools_data["tools"]
            assert isinstance(tools, list)
            assert len(tools) >= 20
            
            # Check tool format for MCP Inspector compatibility
            for tool in tools:
                assert "name" in tool
                assert "description" in tool
                assert "inputSchema" in tool
                
                # Check input schema format
                input_schema = tool["inputSchema"]
                assert "type" in input_schema
                assert input_schema["type"] == "object"
                
                if "properties" in input_schema:
                    assert isinstance(input_schema["properties"], dict)
            
            logger.info(f"✅ Tools list inspector format test passed - {len(tools)} tools")
            return True
            
        except Exception as e:
            logger.error(f"❌ Tools list inspector format test failed: {e}")
            return False
    
    def test_individual_tool_calls(self) -> bool:
        """Test individual tool calls through MCP Inspector format."""
        try:
            # Test core entity model tools
            core_entity_tools = [
                "get_product_model",
                "get_user_model",
                "get_store_model",
                "get_collection_model",
                "get_collection_item_model",
                "get_tracking_product_model",
                "get_market_analysis_model",
                "get_product_variant_model"
            ]
            
            for tool_name in core_entity_tools:
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": tool_name,
                        "arguments": {}
                    },
                    timeout=10
                )
                assert response.status_code == 200
                
                result = response.json()
                assert "content" in result
                logger.info(f"✅ {tool_name} tool call successful")
            
            # Test intelligence category model tools
            intelligence_tools = [
                "get_market_trend_model",
                "get_customer_behavior_model",
                "get_system_monitoring_model",
                "get_ai_discovery_model"
            ]
            
            for tool_name in intelligence_tools:
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": tool_name,
                        "arguments": {}
                    },
                    timeout=10
                )
                assert response.status_code == 200
                
                result = response.json()
                assert "content" in result
                logger.info(f"✅ {tool_name} tool call successful")
            
            # Test universal framework tools
            universal_tools = [
                "get_universal_framework_models",
                "get_universal_entity_relationship_model",
                "get_universal_audit_trail_model",
                "get_universal_configuration_model",
                "get_ai_model_management_model",
                "get_ai_feature_store_model"
            ]
            
            for tool_name in universal_tools:
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": tool_name,
                        "arguments": {}
                    },
                    timeout=10
                )
                assert response.status_code == 200
                
                result = response.json()
                assert "content" in result
                logger.info(f"✅ {tool_name} tool call successful")
            
            # Test utility tools
            utility_tools = [
                "validate_model_data",
                "serialize_model_to_database",
                "deserialize_model_from_database",
                "create_model_instance",
                "get_model_schema",
                "get_model_validation_rules",
                "get_model_field_documentation"
            ]
            
            for tool_name in utility_tools:
                if tool_name == "validate_model_data":
                    # Test with sample data
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {
                                "model_name": "Product",
                                "data": {"name": "Test Product", "source_platform": "aliexpress"}
                            }
                        },
                        timeout=10
                    )
                elif tool_name == "serialize_model_to_database":
                    # Test with sample data
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {
                                "model_name": "Product",
                                "data": {"name": "Test Product", "source_platform": "aliexpress"},
                                "database_type": "postgresql"
                            }
                        },
                        timeout=10
                    )
                elif tool_name == "deserialize_model_from_database":
                    # Test with sample data
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {
                                "model_name": "Product",
                                "data": {"name": "Test Product", "source_platform": "aliexpress"},
                                "database_type": "postgresql"
                            }
                        },
                        timeout=10
                    )
                elif tool_name == "create_model_instance":
                    # Test with sample data
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {
                                "model_name": "Product",
                                "data": {"name": "Test Product", "source_platform": "aliexpress"}
                            }
                        },
                        timeout=10
                    )
                elif tool_name in ["get_model_schema", "get_model_validation_rules", "get_model_field_documentation"]:
                    # Test with model name
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {
                                "model_name": "Product"
                            }
                        },
                        timeout=10
                    )
                else:
                    # Test without arguments
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": {}
                        },
                        timeout=10
                    )
                
                assert response.status_code == 200
                
                result = response.json()
                assert "content" in result
                logger.info(f"✅ {tool_name} tool call successful")
            
            # Test monitoring and health tools
            monitoring_tools = [
                "get_model_performance_metrics",
                "get_metrics_summary",
                "get_health_status"
            ]
            
            for tool_name in monitoring_tools:
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": tool_name,
                        "arguments": {}
                    },
                    timeout=10
                )
                assert response.status_code == 200
                
                result = response.json()
                assert "content" in result
                logger.info(f"✅ {tool_name} tool call successful")
            
            logger.info("✅ Individual tool calls test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Individual tool calls test failed: {e}")
            return False
    
    def test_tool_parameter_validation(self) -> bool:
        """Test tool parameter validation."""
        try:
            # Test validate_model_data with various parameter combinations
            test_cases = [
                {
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product",
                        "data": {"name": "Valid Product", "source_platform": "aliexpress", "price": 99.99}
                    },
                    "should_succeed": True
                },
                {
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product",
                        "data": {"name": "Invalid Product"}  # Missing required field
                    },
                    "should_succeed": True  # Should return validation error
                },
                {
                    "name": "serialize_model_to_database",
                    "arguments": {
                        "model_name": "Product",
                        "data": {"name": "Test Product", "source_platform": "aliexpress"},
                        "database_type": "postgresql"
                    },
                    "should_succeed": True
                },
                {
                    "name": "serialize_model_to_database",
                    "arguments": {
                        "model_name": "Product",
                        "data": {"name": "Test Product", "source_platform": "aliexpress"},
                        "database_type": "clickhouse"
                    },
                    "should_succeed": True
                },
                {
                    "name": "serialize_model_to_database",
                    "arguments": {
                        "model_name": "Product",
                        "data": {"name": "Test Product", "source_platform": "aliexpress"},
                        "database_type": "elasticsearch"
                    },
                    "should_succeed": True
                }
            ]
            
            for i, test_case in enumerate(test_cases):
                logger.info(f"Testing parameter validation case {i+1}: {test_case['name']}")
                
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": test_case["name"],
                        "arguments": test_case["arguments"]
                    },
                    timeout=10
                )
                
                assert response.status_code == 200
                
                result = response.json()
                assert "content" in result
                
                # Parse the response content
                content = result["content"]
                if isinstance(content, list) and content:
                    content = content[0]
                
                if isinstance(content, dict) and "text" in content:
                    try:
                        response_data = json.loads(content["text"])
                        logger.info(f"✅ Parameter validation case {i+1} successful")
                    except json.JSONDecodeError:
                        # Response might be plain text, which is also acceptable
                        logger.info(f"✅ Parameter validation case {i+1} successful (text response)")
                else:
                    logger.info(f"✅ Parameter validation case {i+1} successful (direct response)")
            
            logger.info("✅ Tool parameter validation test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Tool parameter validation test failed: {e}")
            return False
    
    def test_error_handling_inspector_format(self) -> bool:
        """Test error handling in MCP Inspector format."""
        try:
            # Test invalid tool name
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "non_existent_tool",
                    "arguments": {}
                },
                timeout=10
            )
            # Should return 400 or 404 for invalid tool
            assert response.status_code in [400, 404, 500]
            
            # Test invalid parameters
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "invalid_param": "test"
                    }
                },
                timeout=10
            )
            # Should handle invalid parameters gracefully
            assert response.status_code in [200, 400, 422]
            
            # Test malformed JSON
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_product_model",
                    "arguments": "invalid_json"
                },
                timeout=10
            )
            # Should handle malformed JSON gracefully
            assert response.status_code in [200, 400, 422]
            
            logger.info("✅ Error handling inspector format test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error handling inspector format test failed: {e}")
            return False
    
    def test_performance_under_load(self) -> bool:
        """Test performance under load for MCP Inspector."""
        try:
            # Test concurrent tool calls
            import concurrent.futures
            import threading
            
            def make_tool_call(tool_name: str, arguments: dict = None) -> bool:
                try:
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": tool_name,
                            "arguments": arguments or {}
                        },
                        timeout=10
                    )
                    return response.status_code == 200
                except Exception:
                    return False
            
            # Test concurrent calls
            tools_to_test = [
                "get_product_model",
                "get_user_model",
                "get_store_model",
                "get_market_trend_model",
                "get_customer_behavior_model"
            ]
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = []
                for tool_name in tools_to_test:
                    future = executor.submit(make_tool_call, tool_name)
                    futures.append(future)
                
                results = [future.result() for future in futures]
                success_count = sum(results)
                
                assert success_count >= len(tools_to_test) * 0.8  # At least 80% success rate
                logger.info(f"✅ Performance under load test passed - {success_count}/{len(tools_to_test)} successful")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Performance under load test failed: {e}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results."""
        logger.info("🧪 Starting Enterprise Data Models MCP Inspector tests...")
        
        tests = [
            ("MCP Inspector Connection", self.test_mcp_inspector_connection),
            ("Tools List Inspector Format", self.test_tools_list_inspector_format),
            ("Individual Tool Calls", self.test_individual_tool_calls),
            ("Tool Parameter Validation", self.test_tool_parameter_validation),
            ("Error Handling Inspector Format", self.test_error_handling_inspector_format),
            ("Performance Under Load", self.test_performance_under_load),
        ]
        
        results = {}
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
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


def main():
    """Main function to run tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Enterprise Data Models MCP Inspector Integration")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run tests
    tester = TestEnterpriseDataModelsMCPInspector(args.url)
    results = tester.run_all_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
