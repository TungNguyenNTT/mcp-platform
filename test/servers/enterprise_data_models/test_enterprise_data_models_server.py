"""
Enterprise Data Models MCP Server Tests

Comprehensive tests for Enterprise Data Models MCP Server functionality.
"""

import asyncio
import json
import logging
import pytest
import requests
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class TestEnterpriseDataModelsMCPServer:
    """Test suite for Enterprise Data Models MCP Server."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        self.health_url = f"{base_url}/health"
        
    def test_health_check(self) -> bool:
        """Test server health check endpoint."""
        try:
            response = requests.get(self.health_url, timeout=5)
            assert response.status_code == 200
            
            health_data = response.json()
            assert health_data["status"] == "healthy"
            assert "timestamp" in health_data
            
            logger.info("✅ Health check passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Health check failed: {e}")
            return False
    
    def test_mcp_tools_list(self) -> bool:
        """Test MCP tools list endpoint."""
        try:
            # Test tools list
            response = requests.post(
                f"{self.mcp_url}/tools/list",
                json={},
                timeout=10
            )
            assert response.status_code == 200
            
            tools_data = response.json()
            assert "tools" in tools_data
            
            tools = tools_data["tools"]
            assert len(tools) >= 20  # Should have 20+ tools
            
            # Check for key tools
            tool_names = [tool["name"] for tool in tools]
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
            
            logger.info(f"✅ MCP tools list passed - {len(tools)} tools available")
            return True
            
        except Exception as e:
            logger.error(f"❌ MCP tools list failed: {e}")
            return False
    
    def test_get_product_model(self) -> bool:
        """Test get_product_model tool."""
        try:
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_product_model",
                    "arguments": {}
                },
                timeout=10
            )
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict):
                assert "text" in content
                model_data = json.loads(content["text"])
            else:
                model_data = json.loads(content)
            
            assert "model_name" in model_data
            assert model_data["model_name"] == "Product"
            assert "field_count" in model_data
            
            logger.info("✅ get_product_model test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ get_product_model test failed: {e}")
            return False
    
    def test_validate_model_data(self) -> bool:
        """Test validate_model_data tool."""
        try:
            test_data = {
                "name": "Test Product",
                "source_platform": "aliexpress",
                "price": 99.99,
                "category": "Electronics"
            }
            
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product",
                        "data": test_data
                    }
                },
                timeout=10
            )
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict):
                assert "text" in content
                validation_result = json.loads(content["text"])
            else:
                validation_result = json.loads(content)
            
            assert "model_name" in validation_result
            assert validation_result["model_name"] == "Product"
            
            logger.info("✅ validate_model_data test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ validate_model_data test failed: {e}")
            return False
    
    def test_serialize_model_to_database(self) -> bool:
        """Test serialize_model_to_database tool."""
        try:
            test_data = {
                "name": "Test Product",
                "source_platform": "aliexpress",
                "price": 99.99
            }
            
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "serialize_model_to_database",
                    "arguments": {
                        "model_name": "Product",
                        "data": test_data,
                        "database_type": "postgresql"
                    }
                },
                timeout=10
            )
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict):
                assert "text" in content
                serialization_result = json.loads(content["text"])
            else:
                serialization_result = json.loads(content)
            
            assert "model_name" in serialization_result
            assert "database_type" in serialization_result
            assert serialization_result["database_type"] == "postgresql"
            
            logger.info("✅ serialize_model_to_database test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ serialize_model_to_database test failed: {e}")
            return False
    
    def test_get_model_schema(self) -> bool:
        """Test get_model_schema tool."""
        try:
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_model_schema",
                    "arguments": {
                        "model_name": "Product"
                    }
                },
                timeout=10
            )
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict):
                assert "text" in content
                schema_result = json.loads(content["text"])
            else:
                schema_result = json.loads(content)
            
            assert "model_name" in schema_result
            assert "schema" in schema_result
            assert schema_result["model_name"] == "Product"
            
            logger.info("✅ get_model_schema test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ get_model_schema test failed: {e}")
            return False
    
    def test_get_health_status(self) -> bool:
        """Test get_health_status tool."""
        try:
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_health_status",
                    "arguments": {}
                },
                timeout=10
            )
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict):
                assert "text" in content
                health_result = json.loads(content["text"])
            else:
                health_result = json.loads(content)
            
            assert "overall_status" in health_result
            assert "status_code" in health_result
            assert health_result["status_code"] == 200
            
            logger.info("✅ get_health_status test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ get_health_status test failed: {e}")
            return False
    
    def test_performance_metrics(self) -> bool:
        """Test performance metrics tools."""
        try:
            # Test get_model_performance_metrics
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_model_performance_metrics",
                    "arguments": {}
                },
                timeout=10
            )
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict):
                assert "text" in content
                metrics_result = json.loads(content["text"])
            else:
                metrics_result = json.loads(content)
            
            assert "performance_metrics" in metrics_result
            
            # Test get_metrics_summary
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_metrics_summary",
                    "arguments": {}
                },
                timeout=10
            )
            assert response.status_code == 200
            
            logger.info("✅ performance metrics test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ performance metrics test failed: {e}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results."""
        logger.info("🧪 Starting Enterprise Data Models MCP Server tests...")
        
        tests = [
            ("Health Check", self.test_health_check),
            ("MCP Tools List", self.test_mcp_tools_list),
            ("Get Product Model", self.test_get_product_model),
            ("Validate Model Data", self.test_validate_model_data),
            ("Serialize Model to Database", self.test_serialize_model_to_database),
            ("Get Model Schema", self.test_get_model_schema),
            ("Get Health Status", self.test_get_health_status),
            ("Performance Metrics", self.test_performance_metrics),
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
    
    parser = argparse.ArgumentParser(description="Test Enterprise Data Models MCP Server")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run tests
    tester = TestEnterpriseDataModelsMCPServer(args.url)
    results = tester.run_all_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
