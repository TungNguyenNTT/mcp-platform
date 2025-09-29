#!/usr/bin/env python3
"""
Error scenario testing for Dropshipping Automation Server
Tests various error conditions and recovery mechanisms
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_mcp_adapters import MultiServerMCPClient

@dataclass
class ErrorTestResult:
    """Result of an error scenario test"""
    scenario_name: str
    expected_error: bool
    actual_error: bool
    error_type: str
    error_message: str
    recovery_successful: bool
    response_time: float

class ErrorScenarioTester:
    """Tester for error scenarios and recovery"""
    
    def __init__(self, server_url: str = "http://localhost:8000/mcp"):
        self.server_url = server_url
        self.client = None
        
    async def connect(self) -> bool:
        """Connect to MCP server"""
        try:
            self.client = MultiServerMCPClient()
            await self.client.connect(self.server_url)
            print(f"✅ Connected to MCP server at {self.server_url}")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to MCP server: {e}")
            return False
    
    async def test_invalid_tool_name(self) -> ErrorTestResult:
        """Test calling non-existent tool"""
        print("🧪 Testing invalid tool name...")
        
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("nonexistent_tool", {})
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Invalid Tool Name",
                expected_error=True,
                actual_error=False,
                error_type="No Error",
                error_message="Tool call succeeded unexpectedly",
                recovery_successful=False,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Invalid Tool Name",
                expected_error=True,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=True,
                response_time=response_time
            )
    
    async def test_invalid_parameters(self) -> ErrorTestResult:
        """Test calling tool with invalid parameters"""
        print("🧪 Testing invalid parameters...")
        
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("automate_dropshipping_workflow", {
                "invalid_param": "invalid_value",
                "another_invalid": 123
            })
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Invalid Parameters",
                expected_error=True,
                actual_error=False,
                error_type="No Error",
                error_message="Tool call succeeded with invalid parameters",
                recovery_successful=False,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Invalid Parameters",
                expected_error=True,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=True,
                response_time=response_time
            )
    
    async def test_missing_required_parameters(self) -> ErrorTestResult:
        """Test calling tool without required parameters"""
        print("🧪 Testing missing required parameters...")
        
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("automate_dropshipping_workflow", {})
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Missing Required Parameters",
                expected_error=True,
                actual_error=False,
                error_type="No Error",
                error_message="Tool call succeeded without required parameters",
                recovery_successful=False,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Missing Required Parameters",
                expected_error=True,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=True,
                response_time=response_time
            )
    
    async def test_invalid_data_types(self) -> ErrorTestResult:
        """Test calling tool with wrong data types"""
        print("🧪 Testing invalid data types...")
        
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("automate_dropshipping_workflow", {
                "workflow_name": 123,  # Should be string
                "workflow_type": ["invalid"],  # Should be string
                "workflow_config": "invalid"  # Should be object
            })
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Invalid Data Types",
                expected_error=True,
                actual_error=False,
                error_type="No Error",
                error_message="Tool call succeeded with wrong data types",
                recovery_successful=False,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Invalid Data Types",
                expected_error=True,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=True,
                response_time=response_time
            )
    
    async def test_large_payload(self) -> ErrorTestResult:
        """Test calling tool with very large payload"""
        print("🧪 Testing large payload...")
        
        # Create a very large workflow config
        large_config = {
            "platforms": ["shopify", "woocommerce", "amazon", "ebay"] * 100,
            "automation_level": "full",
            "data": "x" * 10000  # 10KB string
        }
        
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("automate_dropshipping_workflow", {
                "workflow_name": "large_payload_test",
                "workflow_type": "test",
                "workflow_config": large_config
            })
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Large Payload",
                expected_error=False,  # Should handle large payloads gracefully
                actual_error=False,
                error_type="No Error",
                error_message="Large payload handled successfully",
                recovery_successful=True,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Large Payload",
                expected_error=False,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=False,
                response_time=response_time
            )
    
    async def test_malformed_json(self) -> ErrorTestResult:
        """Test sending malformed JSON (this might not be testable via MCP client)"""
        print("🧪 Testing malformed JSON...")
        
        # This test might not be applicable with MCP client as it handles JSON parsing
        # But we can test with invalid parameter values that might cause JSON issues
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("automate_dropshipping_workflow", {
                "workflow_name": "test",
                "workflow_type": "test",
                "workflow_config": {
                    "nested": {
                        "deeply": {
                            "nested": "value"
                        }
                    }
                }
            })
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Malformed JSON",
                expected_error=False,
                actual_error=False,
                error_type="No Error",
                error_message="Nested JSON handled successfully",
                recovery_successful=True,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Malformed JSON",
                expected_error=False,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=False,
                response_time=response_time
            )
    
    async def test_concurrent_error_handling(self) -> ErrorTestResult:
        """Test error handling under concurrent load"""
        print("🧪 Testing concurrent error handling...")
        
        async def error_request():
            try:
                return await self.client.call_tool("nonexistent_tool", {})
            except Exception as e:
                return str(e)
        
        # Create multiple concurrent error requests
        start_time = asyncio.get_event_loop().time()
        tasks = [error_request() for _ in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = asyncio.get_event_loop().time()
        response_time = end_time - start_time
        
        # Analyze results
        errors = [r for r in results if isinstance(r, str) and "error" in r.lower()]
        success_count = len(errors)
        total_count = len(results)
        
        return ErrorTestResult(
            scenario_name="Concurrent Error Handling",
            expected_error=True,
            actual_error=success_count > 0,
            error_type="Concurrent Errors",
            error_message=f"{success_count}/{total_count} requests handled errors properly",
            recovery_successful=success_count == total_count,
            response_time=response_time
        )
    
    async def test_recovery_after_error(self) -> ErrorTestResult:
        """Test recovery after an error"""
        print("🧪 Testing recovery after error...")
        
        # First, cause an error
        try:
            await self.client.call_tool("nonexistent_tool", {})
        except:
            pass  # Expected error
        
        # Then, try a valid request
        start_time = asyncio.get_event_loop().time()
        try:
            result = await self.client.call_tool("get_system_status", {})
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Recovery After Error",
                expected_error=False,
                actual_error=False,
                error_type="No Error",
                error_message="System recovered successfully after error",
                recovery_successful=True,
                response_time=response_time
            )
        except Exception as e:
            end_time = asyncio.get_event_loop().time()
            response_time = end_time - start_time
            
            return ErrorTestResult(
                scenario_name="Recovery After Error",
                expected_error=False,
                actual_error=True,
                error_type=type(e).__name__,
                error_message=str(e),
                recovery_successful=False,
                response_time=response_time
            )
    
    def print_test_result(self, result: ErrorTestResult):
        """Print formatted test result"""
        print(f"\n📊 {result.scenario_name}")
        print("-" * 50)
        print(f"Expected Error: {'Yes' if result.expected_error else 'No'}")
        print(f"Actual Error: {'Yes' if result.actual_error else 'No'}")
        print(f"Error Type: {result.error_type}")
        print(f"Error Message: {result.error_message}")
        print(f"Recovery Successful: {'Yes' if result.recovery_successful else 'No'}")
        print(f"Response Time: {result.response_time:.3f}s")
        
        # Status assessment
        if result.expected_error and result.actual_error and result.recovery_successful:
            print("✅ Test PASSED - Error handled correctly")
        elif not result.expected_error and not result.actual_error:
            print("✅ Test PASSED - No error as expected")
        elif result.expected_error and not result.actual_error:
            print("❌ Test FAILED - Expected error but got success")
        elif not result.expected_error and result.actual_error:
            print("❌ Test FAILED - Unexpected error occurred")
        else:
            print("⚠️  Test PARTIAL - Error occurred but recovery failed")
    
    async def run_all_error_tests(self) -> bool:
        """Run all error scenario tests"""
        print("🚀 Starting Dropshipping Automation Error Scenario Tests")
        print("=" * 70)
        
        # Connect to server
        if not await self.connect():
            return False
        
        # Run all error tests
        error_tests = [
            self.test_invalid_tool_name,
            self.test_invalid_parameters,
            self.test_missing_required_parameters,
            self.test_invalid_data_types,
            self.test_large_payload,
            self.test_malformed_json,
            self.test_concurrent_error_handling,
            self.test_recovery_after_error
        ]
        
        results = []
        for test_func in error_tests:
            try:
                result = await test_func()
                self.print_test_result(result)
                results.append(result)
            except Exception as e:
                print(f"❌ Test {test_func.__name__} failed with exception: {e}")
                results.append(None)
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 ERROR SCENARIO TEST SUMMARY")
        print("=" * 70)
        
        if results:
            valid_results = [r for r in results if r is not None]
            if valid_results:
                passed_tests = 0
                total_tests = len(valid_results)
                
                for result in valid_results:
                    if result.expected_error and result.actual_error and result.recovery_successful:
                        passed_tests += 1
                    elif not result.expected_error and not result.actual_error:
                        passed_tests += 1
                
                success_rate = passed_tests / total_tests * 100
                print(f"Tests Passed: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
                
                if success_rate >= 80:
                    print("✅ Error handling is working well")
                    return True
                elif success_rate >= 60:
                    print("⚠️  Error handling needs improvement")
                    return False
                else:
                    print("❌ Error handling is not working properly")
                    return False
            else:
                print("❌ No valid test results")
                return False
        else:
            print("❌ No test results available")
            return False

async def main():
    """Main test function"""
    tester = ErrorScenarioTester()
    success = await tester.run_all_error_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
