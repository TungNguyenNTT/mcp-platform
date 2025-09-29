#!/usr/bin/env python3
"""
Load testing for Dropshipping Automation MCP Server
Tests server performance under various load conditions
"""

import asyncio
import json
import time
import statistics
import sys
from pathlib import Path
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_mcp_adapters import MultiServerMCPClient

@dataclass
class LoadTestResult:
    """Result of a load test"""
    test_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    p95_response_time: float
    p99_response_time: float
    requests_per_second: float
    errors: List[str]

class LoadTester:
    """Load tester for Dropshipping Automation MCP Server"""
    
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
    
    async def single_request_test(self, tool_name: str, args: Dict[str, Any]) -> Tuple[bool, float, str]:
        """Test a single request"""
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
    
    async def concurrent_requests_test(
        self, 
        tool_name: str, 
        args: Dict[str, Any], 
        num_requests: int,
        concurrency: int = 10
    ) -> LoadTestResult:
        """Test concurrent requests"""
        print(f"🔄 Testing {num_requests} concurrent requests (concurrency: {concurrency})...")
        
        # Create semaphore to limit concurrency
        semaphore = asyncio.Semaphore(concurrency)
        
        async def limited_request():
            async with semaphore:
                return await self.single_request_test(tool_name, args)
        
        # Create tasks
        tasks = [limited_request() for _ in range(num_requests)]
        
        # Execute all requests
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Analyze results
        successful = []
        failed = []
        errors = []
        
        for result in results:
            if isinstance(result, Exception):
                failed.append(0.0)  # No response time for exceptions
                errors.append(str(result))
            elif isinstance(result, tuple):
                success, response_time, error = result
                if success:
                    successful.append(response_time)
                else:
                    failed.append(response_time)
                    if error:
                        errors.append(error)
            else:
                failed.append(0.0)
                errors.append("Unknown result type")
        
        # Calculate metrics
        total_requests = len(results)
        successful_requests = len(successful)
        failed_requests = len(failed)
        
        if successful:
            avg_response_time = statistics.mean(successful)
            min_response_time = min(successful)
            max_response_time = max(successful)
            p95_response_time = statistics.quantiles(successful, n=20)[18]  # 95th percentile
            p99_response_time = statistics.quantiles(successful, n=100)[98]  # 99th percentile
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
            p95_response_time = 0.0
            p99_response_time = 0.0
        
        requests_per_second = total_requests / total_time if total_time > 0 else 0
        
        return LoadTestResult(
            test_name=f"Concurrent Requests ({num_requests} requests, {concurrency} concurrency)",
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            requests_per_second=requests_per_second,
            errors=errors[:10]  # Limit to first 10 errors
        )
    
    async def sustained_load_test(
        self, 
        tool_name: str, 
        args: Dict[str, Any], 
        duration_seconds: int = 60,
        requests_per_second: float = 1.0
    ) -> LoadTestResult:
        """Test sustained load over time"""
        print(f"⏱️  Testing sustained load for {duration_seconds}s at {requests_per_second} req/s...")
        
        response_times = []
        successful_requests = 0
        failed_requests = 0
        errors = []
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        # Calculate interval between requests
        interval = 1.0 / requests_per_second
        
        while time.time() < end_time:
            request_start = time.time()
            success, response_time, error = await self.single_request_test(tool_name, args)
            
            if success:
                successful_requests += 1
                response_times.append(response_time)
            else:
                failed_requests += 1
                if error:
                    errors.append(error)
            
            # Wait for next request
            elapsed = time.time() - request_start
            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
        total_requests = successful_requests + failed_requests
        
        if response_times:
            avg_response_time = statistics.mean(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
            p95_response_time = statistics.quantiles(response_times, n=20)[18]
            p99_response_time = statistics.quantiles(response_times, n=100)[98]
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
            p95_response_time = 0.0
            p99_response_time = 0.0
        
        actual_rps = total_requests / duration_seconds
        
        return LoadTestResult(
            test_name=f"Sustained Load ({duration_seconds}s at {requests_per_second} req/s)",
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            requests_per_second=actual_rps,
            errors=errors[:10]
        )
    
    async def burst_load_test(
        self, 
        tool_name: str, 
        args: Dict[str, Any], 
        burst_size: int = 50,
        burst_interval: float = 1.0,
        num_bursts: int = 5
    ) -> LoadTestResult:
        """Test burst load patterns"""
        print(f"💥 Testing burst load ({num_bursts} bursts of {burst_size} requests)...")
        
        all_response_times = []
        total_successful = 0
        total_failed = 0
        all_errors = []
        
        for burst_num in range(num_bursts):
            print(f"  Burst {burst_num + 1}/{num_bursts}...")
            
            # Create burst of concurrent requests
            tasks = [
                self.single_request_test(tool_name, args) 
                for _ in range(burst_size)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process burst results
            burst_successful = 0
            burst_failed = 0
            burst_errors = []
            
            for result in results:
                if isinstance(result, Exception):
                    burst_failed += 1
                    all_errors.append(str(result))
                elif isinstance(result, tuple):
                    success, response_time, error = result
                    if success:
                        burst_successful += 1
                        all_response_times.append(response_time)
                    else:
                        burst_failed += 1
                        if error:
                            all_errors.append(error)
            
            total_successful += burst_successful
            total_failed += burst_failed
            
            print(f"    Burst {burst_num + 1}: {burst_successful}/{burst_size} successful")
            
            # Wait between bursts
            if burst_num < num_bursts - 1:
                await asyncio.sleep(burst_interval)
        
        total_requests = total_successful + total_failed
        
        if all_response_times:
            avg_response_time = statistics.mean(all_response_times)
            min_response_time = min(all_response_times)
            max_response_time = max(all_response_times)
            p95_response_time = statistics.quantiles(all_response_times, n=20)[18]
            p99_response_time = statistics.quantiles(all_response_times, n=100)[98]
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
            p95_response_time = 0.0
            p99_response_time = 0.0
        
        return LoadTestResult(
            test_name=f"Burst Load ({num_bursts} bursts of {burst_size} requests)",
            total_requests=total_requests,
            successful_requests=total_successful,
            failed_requests=total_failed,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            requests_per_second=0.0,  # Not applicable for burst tests
            errors=all_errors[:10]
        )
    
    def print_test_result(self, result: LoadTestResult):
        """Print formatted test result"""
        print(f"\n📊 {result.test_name}")
        print("-" * 50)
        print(f"Total Requests: {result.total_requests}")
        print(f"Successful: {result.successful_requests} ({result.successful_requests/result.total_requests*100:.1f}%)")
        print(f"Failed: {result.failed_requests} ({result.failed_requests/result.total_requests*100:.1f}%)")
        print(f"Average Response Time: {result.avg_response_time:.3f}s")
        print(f"Min Response Time: {result.min_response_time:.3f}s")
        print(f"Max Response Time: {result.max_response_time:.3f}s")
        print(f"95th Percentile: {result.p95_response_time:.3f}s")
        print(f"99th Percentile: {result.p99_response_time:.3f}s")
        if result.requests_per_second > 0:
            print(f"Requests per Second: {result.requests_per_second:.2f}")
        
        if result.errors:
            print(f"\nErrors ({len(result.errors)} shown):")
            for error in result.errors:
                print(f"  - {error}")
    
    async def run_all_load_tests(self) -> bool:
        """Run all load tests"""
        print("🚀 Starting Dropshipping Automation Server Load Tests")
        print("=" * 70)
        
        # Connect to server
        if not await self.connect():
            return False
        
        # Test configuration
        test_tools = [
            ("get_system_status", {}),
            ("get_health_status", {}),
            ("get_metrics_summary", {}),
            ("automate_dropshipping_workflow", {
                "workflow_name": "load_test_workflow",
                "workflow_type": "test",
                "workflow_config": {
                    "platforms": ["shopify"],
                    "automation_level": "basic"
                }
            })
        ]
        
        all_results = []
        
        for tool_name, args in test_tools:
            print(f"\n🔧 Testing tool: {tool_name}")
            
            try:
                # Test 1: Concurrent requests
                result1 = await self.concurrent_requests_test(tool_name, args, 20, 5)
                self.print_test_result(result1)
                all_results.append(result1)
                
                # Test 2: Sustained load
                result2 = await self.sustained_load_test(tool_name, args, 30, 2.0)
                self.print_test_result(result2)
                all_results.append(result2)
                
                # Test 3: Burst load
                result3 = await self.burst_load_test(tool_name, args, 10, 0.5, 3)
                self.print_test_result(result3)
                all_results.append(result3)
                
            except Exception as e:
                print(f"❌ Load test failed for {tool_name}: {e}")
                continue
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 LOAD TEST SUMMARY")
        print("=" * 70)
        
        if all_results:
            total_requests = sum(r.total_requests for r in all_results)
            total_successful = sum(r.successful_requests for r in all_results)
            total_failed = sum(r.failed_requests for r in all_results)
            
            success_rate = total_successful / total_requests * 100 if total_requests > 0 else 0
            
            print(f"Total Requests: {total_requests}")
            print(f"Success Rate: {success_rate:.1f}%")
            print(f"Failed Requests: {total_failed}")
            
            # Performance metrics
            all_response_times = []
            for result in all_results:
                if result.successful_requests > 0:
                    # Estimate response times from successful requests
                    estimated_times = [result.avg_response_time] * result.successful_requests
                    all_response_times.extend(estimated_times)
            
            if all_response_times:
                overall_avg = statistics.mean(all_response_times)
                overall_p95 = statistics.quantiles(all_response_times, n=20)[18]
                overall_p99 = statistics.quantiles(all_response_times, n=100)[98]
                
                print(f"\nPerformance Metrics:")
                print(f"Average Response Time: {overall_avg:.3f}s")
                print(f"95th Percentile: {overall_p95:.3f}s")
                print(f"99th Percentile: {overall_p99:.3f}s")
                
                # Performance assessment
                if overall_avg < 0.1:  # 100ms
                    print("✅ Excellent performance (sub-100ms average)")
                elif overall_avg < 0.5:  # 500ms
                    print("✅ Good performance (sub-500ms average)")
                elif overall_avg < 1.0:  # 1s
                    print("⚠️  Acceptable performance (sub-1s average)")
                else:
                    print("❌ Poor performance (>1s average)")
            
            # Success rate assessment
            if success_rate >= 99:
                print("✅ Excellent reliability (99%+ success rate)")
            elif success_rate >= 95:
                print("✅ Good reliability (95%+ success rate)")
            elif success_rate >= 90:
                print("⚠️  Acceptable reliability (90%+ success rate)")
            else:
                print("❌ Poor reliability (<90% success rate)")
            
            return success_rate >= 90 and (not all_response_times or overall_avg < 1.0)
        else:
            print("❌ No test results available")
            return False

async def main():
    """Main test function"""
    tester = LoadTester()
    success = await tester.run_all_load_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
