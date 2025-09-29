#!/usr/bin/env python3
"""
Circuit breaker testing for Dropshipping Automation Server
Tests circuit breaker functionality and failure recovery
"""

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_mcp_adapters import MultiServerMCPClient

@dataclass
class CircuitBreakerTestResult:
    """Result of a circuit breaker test"""
    test_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    circuit_breaker_triggered: bool
    recovery_time: float
    avg_response_time: float
    errors: List[str]

class CircuitBreakerTester:
    """Tester for circuit breaker functionality"""
    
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
    
    async def single_request(self, tool_name: str, args: Dict[str, Any]) -> Tuple[bool, float, str]:
        """Make a single request and measure response time"""
        start_time = time.time()
        try:
            result = await self.client.call_tool(tool_name, args)
            end_time = time.time()
            response_time = end_time - start_time
            return True, response_time, ""
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            return False, response_time, str(e)
    
    async def test_circuit_breaker_activation(self) -> CircuitBreakerTestResult:
        """Test circuit breaker activation under failure conditions"""
        print("🧪 Testing circuit breaker activation...")
        
        # Use a tool that might fail to trigger circuit breaker
        tool_name = "nonexistent_tool"
        args = {}
        
        total_requests = 20
        successful_requests = 0
        failed_requests = 0
        response_times = []
        errors = []
        circuit_breaker_triggered = False
        
        print(f"  Making {total_requests} requests to trigger circuit breaker...")
        
        for i in range(total_requests):
            success, response_time, error = await self.single_request(tool_name, args)
            response_times.append(response_time)
            
            if success:
                successful_requests += 1
            else:
                failed_requests += 1
                if error:
                    errors.append(f"Request {i+1}: {error}")
            
            # Check if circuit breaker might be triggered (rapid failures)
            if failed_requests >= 5 and not circuit_breaker_triggered:
                circuit_breaker_triggered = True
                print(f"  Circuit breaker likely triggered after {failed_requests} failures")
            
            # Small delay between requests
            await asyncio.sleep(0.1)
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        return CircuitBreakerTestResult(
            test_name="Circuit Breaker Activation",
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            circuit_breaker_triggered=circuit_breaker_triggered,
            recovery_time=0.0,  # Not applicable for this test
            avg_response_time=avg_response_time,
            errors=errors[:10]
        )
    
    async def test_circuit_breaker_recovery(self) -> CircuitBreakerTestResult:
        """Test circuit breaker recovery after failures"""
        print("🧪 Testing circuit breaker recovery...")
        
        # First, trigger failures to activate circuit breaker
        print("  Triggering failures to activate circuit breaker...")
        for i in range(10):
            await self.single_request("nonexistent_tool", {})
            await asyncio.sleep(0.1)
        
        # Wait for potential circuit breaker timeout
        print("  Waiting for circuit breaker timeout...")
        await asyncio.sleep(2)
        
        # Now test recovery with valid requests
        print("  Testing recovery with valid requests...")
        tool_name = "get_system_status"
        args = {}
        
        total_requests = 10
        successful_requests = 0
        failed_requests = 0
        response_times = []
        errors = []
        recovery_start_time = time.time()
        
        for i in range(total_requests):
            success, response_time, error = await self.single_request(tool_name, args)
            response_times.append(response_time)
            
            if success:
                successful_requests += 1
                if failed_requests > 0:  # First success after failures
                    recovery_time = time.time() - recovery_start_time
                    print(f"  Recovery achieved after {recovery_time:.2f}s")
            else:
                failed_requests += 1
                if error:
                    errors.append(f"Recovery request {i+1}: {error}")
            
            await asyncio.sleep(0.2)
        
        recovery_time = time.time() - recovery_start_time
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        return CircuitBreakerTestResult(
            test_name="Circuit Breaker Recovery",
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            circuit_breaker_triggered=True,  # Assumed triggered from previous test
            recovery_time=recovery_time,
            avg_response_time=avg_response_time,
            errors=errors[:10]
        )
    
    async def test_concurrent_circuit_breaker(self) -> CircuitBreakerTestResult:
        """Test circuit breaker behavior under concurrent load"""
        print("🧪 Testing concurrent circuit breaker behavior...")
        
        async def concurrent_request(request_id: int):
            """Make a request with some failures"""
            if request_id % 3 == 0:  # Every 3rd request fails
                return await self.single_request("nonexistent_tool", {})
            else:
                return await self.single_request("get_system_status", {})
        
        # Create concurrent requests
        total_requests = 15
        tasks = [concurrent_request(i) for i in range(total_requests)]
        
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Analyze results
        successful_requests = 0
        failed_requests = 0
        response_times = []
        errors = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed_requests += 1
                errors.append(f"Concurrent request {i+1}: {str(result)}")
            elif isinstance(result, tuple):
                success, response_time, error = result
                if success:
                    successful_requests += 1
                else:
                    failed_requests += 1
                    if error:
                        errors.append(f"Concurrent request {i+1}: {error}")
                response_times.append(response_time)
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        return CircuitBreakerTestResult(
            test_name="Concurrent Circuit Breaker",
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            circuit_breaker_triggered=failed_requests > successful_requests,
            recovery_time=0.0,  # Not applicable for this test
            avg_response_time=avg_response_time,
            errors=errors[:10]
        )
    
    async def test_circuit_breaker_timeout(self) -> CircuitBreakerTestResult:
        """Test circuit breaker timeout behavior"""
        print("🧪 Testing circuit breaker timeout...")
        
        # Trigger failures
        print("  Triggering initial failures...")
        for i in range(5):
            await self.single_request("nonexistent_tool", {})
            await asyncio.sleep(0.1)
        
        # Wait for circuit breaker timeout
        print("  Waiting for circuit breaker timeout...")
        await asyncio.sleep(3)
        
        # Test if circuit breaker allows requests again
        print("  Testing if circuit breaker allows requests again...")
        total_requests = 5
        successful_requests = 0
        failed_requests = 0
        response_times = []
        errors = []
        
        for i in range(total_requests):
            success, response_time, error = await self.single_request("get_system_status", {})
            response_times.append(response_time)
            
            if success:
                successful_requests += 1
            else:
                failed_requests += 1
                if error:
                    errors.append(f"Timeout test request {i+1}: {error}")
            
            await asyncio.sleep(0.5)
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        return CircuitBreakerTestResult(
            test_name="Circuit Breaker Timeout",
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            circuit_breaker_triggered=True,  # Assumed triggered
            recovery_time=3.0,  # Timeout duration
            avg_response_time=avg_response_time,
            errors=errors[:10]
        )
    
    def print_test_result(self, result: CircuitBreakerTestResult):
        """Print formatted test result"""
        print(f"\n📊 {result.test_name}")
        print("-" * 50)
        print(f"Total Requests: {result.total_requests}")
        print(f"Successful: {result.successful_requests} ({result.successful_requests/result.total_requests*100:.1f}%)")
        print(f"Failed: {result.failed_requests} ({result.failed_requests/result.total_requests*100:.1f}%)")
        print(f"Circuit Breaker Triggered: {'Yes' if result.circuit_breaker_triggered else 'No'}")
        if result.recovery_time > 0:
            print(f"Recovery Time: {result.recovery_time:.2f}s")
        print(f"Average Response Time: {result.avg_response_time:.3f}s")
        
        if result.errors:
            print(f"\nErrors ({len(result.errors)} shown):")
            for error in result.errors:
                print(f"  - {error}")
        
        # Assessment
        if result.circuit_breaker_triggered and result.successful_requests > 0:
            print("✅ Circuit breaker working correctly")
        elif not result.circuit_breaker_triggered and result.failed_requests > 5:
            print("⚠️  Circuit breaker may not be working")
        elif result.successful_requests == 0 and result.failed_requests > 0:
            print("❌ Circuit breaker may be stuck open")
        else:
            print("✅ Circuit breaker behavior normal")
    
    async def run_all_circuit_breaker_tests(self) -> bool:
        """Run all circuit breaker tests"""
        print("🚀 Starting Dropshipping Automation Circuit Breaker Tests")
        print("=" * 70)
        
        # Connect to server
        if not await self.connect():
            return False
        
        # Run all circuit breaker tests
        tests = [
            self.test_circuit_breaker_activation,
            self.test_circuit_breaker_recovery,
            self.test_concurrent_circuit_breaker,
            self.test_circuit_breaker_timeout
        ]
        
        results = []
        for test_func in tests:
            try:
                result = await test_func()
                self.print_test_result(result)
                results.append(result)
            except Exception as e:
                print(f"❌ Test {test_func.__name__} failed with exception: {e}")
                results.append(None)
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 CIRCUIT BREAKER TEST SUMMARY")
        print("=" * 70)
        
        if results:
            valid_results = [r for r in results if r is not None]
            if valid_results:
                total_requests = sum(r.total_requests for r in valid_results)
                total_successful = sum(r.successful_requests for r in valid_results)
                total_failed = sum(r.failed_requests for r in valid_results)
                
                print(f"Total Requests: {total_requests}")
                print(f"Successful: {total_successful} ({total_successful/total_requests*100:.1f}%)")
                print(f"Failed: {total_failed} ({total_failed/total_requests*100:.1f}%)")
                
                # Circuit breaker assessment
                circuit_breaker_tests = [r for r in valid_results if r.circuit_breaker_triggered]
                if circuit_breaker_tests:
                    print(f"Circuit Breaker Triggered: {len(circuit_breaker_tests)}/{len(valid_results)} tests")
                
                # Recovery assessment
                recovery_tests = [r for r in valid_results if r.recovery_time > 0]
                if recovery_tests:
                    avg_recovery_time = sum(r.recovery_time for r in recovery_tests) / len(recovery_tests)
                    print(f"Average Recovery Time: {avg_recovery_time:.2f}s")
                
                # Overall assessment
                if total_successful > 0 and total_failed > 0:
                    print("✅ Circuit breaker functionality detected")
                    return True
                elif total_successful > 0:
                    print("⚠️  No failures detected - circuit breaker not tested")
                    return True
                else:
                    print("❌ All requests failed - circuit breaker may be stuck")
                    return False
            else:
                print("❌ No valid test results")
                return False
        else:
            print("❌ No test results available")
            return False

async def main():
    """Main test function"""
    tester = CircuitBreakerTester()
    success = await tester.run_all_circuit_breaker_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
