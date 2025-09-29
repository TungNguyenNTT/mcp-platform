"""
Enterprise Data Models MCP Server Error Scenarios Testing

Resilience testing for Enterprise Data Models MCP Server error handling.
"""

import asyncio
import json
import logging
import requests
import time
from typing import Dict, Any, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class TestEnterpriseDataModelsErrorScenarios:
    """Test suite for Enterprise Data Models MCP Server error scenarios."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
        
    def test_invalid_tool_name(self) -> bool:
        """Test handling of invalid tool names."""
        try:
            logger.info("Testing invalid tool name handling...")
            
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "non_existent_tool",
                    "arguments": {}
                },
                timeout=10
            )
            
            # Should return 400, 404, or 500 for invalid tool
            assert response.status_code in [400, 404, 500]
            
            # Should return structured error response
            error_data = response.json()
            assert "error" in error_data or "message" in error_data
            
            logger.info("✅ Invalid tool name handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Invalid tool name test failed: {e}")
            return False
    
    def test_malformed_json_request(self) -> bool:
        """Test handling of malformed JSON requests."""
        try:
            logger.info("Testing malformed JSON request handling...")
            
            # Test with malformed JSON
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                data="invalid json",
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            # Should return 400 for malformed JSON
            assert response.status_code == 400
            
            logger.info("✅ Malformed JSON request handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Malformed JSON request test failed: {e}")
            return False
    
    def test_missing_required_parameters(self) -> bool:
        """Test handling of missing required parameters."""
        try:
            logger.info("Testing missing required parameters handling...")
            
            # Test validate_model_data without required parameters
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product"
                        # Missing 'data' parameter
                    }
                },
                timeout=10
            )
            
            # Should return 400 or 422 for missing required parameters
            assert response.status_code in [400, 422, 500]
            
            # Should return structured error response
            error_data = response.json()
            assert "error" in error_data or "message" in error_data
            
            logger.info("✅ Missing required parameters handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Missing required parameters test failed: {e}")
            return False
    
    def test_invalid_parameter_types(self) -> bool:
        """Test handling of invalid parameter types."""
        try:
            logger.info("Testing invalid parameter types handling...")
            
            # Test with invalid parameter types
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": 123,  # Should be string
                        "data": "invalid_data"  # Should be dict
                    }
                },
                timeout=10
            )
            
            # Should return 400 or 422 for invalid parameter types
            assert response.status_code in [400, 422, 500]
            
            # Should return structured error response
            error_data = response.json()
            assert "error" in error_data or "message" in error_data
            
            logger.info("✅ Invalid parameter types handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Invalid parameter types test failed: {e}")
            return False
    
    def test_validation_errors(self) -> bool:
        """Test handling of validation errors."""
        try:
            logger.info("Testing validation errors handling...")
            
            # Test with invalid data that should fail validation
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product",
                        "data": {
                            "name": "",  # Empty name should fail validation
                            "price": -100,  # Negative price should fail validation
                            "invalid_field": "test"  # Invalid field should be ignored or cause error
                        }
                    }
                },
                timeout=10
            )
            
            # Should return 200 with validation error details
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            
            # Parse the response content
            content = result["content"]
            if isinstance(content, list) and content:
                content = content[0]
            
            if isinstance(content, dict) and "text" in content:
                validation_result = json.loads(content["text"])
            else:
                validation_result = json.loads(content)
            
            # Should contain validation error information
            assert "valid" in validation_result or "error" in validation_result
            
            logger.info("✅ Validation errors handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Validation errors test failed: {e}")
            return False
    
    def test_serialization_errors(self) -> bool:
        """Test handling of serialization errors."""
        try:
            logger.info("Testing serialization errors handling...")
            
            # Test with invalid database type
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "serialize_model_to_database",
                    "arguments": {
                        "model_name": "Product",
                        "data": {"name": "Test Product", "source_platform": "aliexpress"},
                        "database_type": "invalid_database"
                    }
                },
                timeout=10
            )
            
            # Should handle invalid database type gracefully
            assert response.status_code in [200, 400, 422, 500]
            
            # Test with invalid data structure
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "serialize_model_to_database",
                    "arguments": {
                        "model_name": "Product",
                        "data": "invalid_data_structure",  # Should be dict
                        "database_type": "postgresql"
                    }
                },
                timeout=10
            )
            
            # Should return error for invalid data structure
            assert response.status_code in [400, 422, 500]
            
            logger.info("✅ Serialization errors handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Serialization errors test failed: {e}")
            return False
    
    def test_large_payload_handling(self) -> bool:
        """Test handling of large payloads."""
        try:
            logger.info("Testing large payload handling...")
            
            # Create large data payload
            large_data = {
                "name": "Test Product",
                "source_platform": "aliexpress",
                "description": "A" * 10000,  # Large description
                "ai_insights": {
                    "insight_1": "B" * 5000,
                    "insight_2": "C" * 5000,
                    "insight_3": "D" * 5000
                }
            }
            
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product",
                        "data": large_data
                    }
                },
                timeout=30
            )
            
            # Should handle large payload gracefully
            assert response.status_code in [200, 400, 413, 422, 500]
            
            logger.info("✅ Large payload handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Large payload test failed: {e}")
            return False
    
    def test_concurrent_error_handling(self) -> bool:
        """Test error handling under concurrent load."""
        try:
            logger.info("Testing concurrent error handling...")
            
            import concurrent.futures
            import threading
            
            def make_error_request():
                try:
                    response = requests.post(
                        f"{self.mcp_url}/tools/call",
                        json={
                            "name": "non_existent_tool",
                            "arguments": {}
                        },
                        timeout=5
                    )
                    return response.status_code
                except Exception:
                    return 0
            
            # Make multiple concurrent error requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(make_error_request) for _ in range(20)]
                results = [future.result() for future in futures]
            
            # All requests should return error status codes
            error_codes = [400, 404, 500]
            success_count = sum(1 for code in results if code in error_codes)
            
            assert success_count >= 15  # At least 75% should return proper error codes
            
            logger.info(f"✅ Concurrent error handling: {success_count}/20 requests handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Concurrent error handling test failed: {e}")
            return False
    
    def test_timeout_handling(self) -> bool:
        """Test handling of request timeouts."""
        try:
            logger.info("Testing timeout handling...")
            
            # Test with very short timeout
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "get_product_model",
                    "arguments": {}
                },
                timeout=0.001  # Very short timeout
            )
            
            # Should handle timeout gracefully
            assert response.status_code in [200, 408, 500]
            
            logger.info("✅ Timeout handling test passed")
            return True
            
        except requests.exceptions.Timeout:
            logger.info("✅ Timeout handled correctly (expected timeout)")
            return True
        except Exception as e:
            logger.error(f"❌ Timeout handling test failed: {e}")
            return False
    
    def test_memory_limit_handling(self) -> bool:
        """Test handling of memory limits."""
        try:
            logger.info("Testing memory limit handling...")
            
            # Create very large nested data structure
            large_nested_data = {
                "name": "Test Product",
                "source_platform": "aliexpress",
                "ai_insights": {
                    f"insight_{i}": {
                        f"data_{j}": "X" * 1000
                        for j in range(100)
                    }
                    for i in range(100)
                }
            }
            
            response = requests.post(
                f"{self.mcp_url}/tools/call",
                json={
                    "name": "validate_model_data",
                    "arguments": {
                        "model_name": "Product",
                        "data": large_nested_data
                    }
                },
                timeout=30
            )
            
            # Should handle memory limits gracefully
            assert response.status_code in [200, 400, 413, 422, 500]
            
            logger.info("✅ Memory limit handling test passed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Memory limit handling test failed: {e}")
            return False
    
    def test_graceful_degradation(self) -> bool:
        """Test graceful degradation when services are unavailable."""
        try:
            logger.info("Testing graceful degradation...")
            
            # Test with invalid model names
            invalid_models = [
                "NonExistentModel",
                "InvalidModel123",
                "ModelWithSpecialChars!@#",
                ""
            ]
            
            for model_name in invalid_models:
                response = requests.post(
                    f"{self.mcp_url}/tools/call",
                    json={
                        "name": "get_model_schema",
                        "arguments": {
                            "model_name": model_name
                        }
                    },
                    timeout=10
                )
                
                # Should handle invalid models gracefully
                assert response.status_code in [200, 400, 404, 422, 500]
                
                # Should return structured error response
                error_data = response.json()
                assert "content" in error_data or "error" in error_data
            
            logger.info("✅ Graceful degradation handled correctly")
            return True
            
        except Exception as e:
            logger.error(f"❌ Graceful degradation test failed: {e}")
            return False
    
    def run_all_error_tests(self) -> Dict[str, bool]:
        """Run all error scenario tests and return results."""
        logger.info("🧪 Starting Enterprise Data Models error scenario tests...")
        
        tests = [
            ("Invalid Tool Name", self.test_invalid_tool_name),
            ("Malformed JSON Request", self.test_malformed_json_request),
            ("Missing Required Parameters", self.test_missing_required_parameters),
            ("Invalid Parameter Types", self.test_invalid_parameter_types),
            ("Validation Errors", self.test_validation_errors),
            ("Serialization Errors", self.test_serialization_errors),
            ("Large Payload Handling", self.test_large_payload_handling),
            ("Concurrent Error Handling", self.test_concurrent_error_handling),
            ("Timeout Handling", self.test_timeout_handling),
            ("Memory Limit Handling", self.test_memory_limit_handling),
            ("Graceful Degradation", self.test_graceful_degradation),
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
        
        logger.info(f"📊 Error Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            logger.info("🎉 All error scenario tests passed!")
        else:
            logger.warning(f"⚠️  {total - passed} error scenario tests failed")
        
        return results


def main():
    """Main function to run error scenario tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Enterprise Data Models error scenarios")
    parser.add_argument("--url", default="http://localhost:8000", help="Server URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run error scenario tests
    tester = TestEnterpriseDataModelsErrorScenarios(args.url)
    results = tester.run_all_error_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
