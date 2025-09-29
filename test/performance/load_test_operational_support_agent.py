"""
Load testing for Operational Support LangGraph Agent
Tests agent performance under various load conditions.
"""

import asyncio
import time
import statistics
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from components.mcp.operational_support_langgraph.agent import OperationalSupportLangGraphAgent


class OperationalSupportAgentLoadTester:
    """Load tester for Operational Support LangGraph Agent."""
    
    def __init__(self):
        """Initialize the agent load tester."""
        self.agent = None
        self.results = []
    
    def initialize_agent(self):
        """Initialize the agent."""
        try:
            self.agent = OperationalSupportLangGraphAgent()
            return True
        except Exception as e:
            print(f"❌ Failed to initialize agent: {e}")
            return False
    
    def make_agent_call(self, query: str) -> Dict[str, Any]:
        """Make a single agent call and measure response time."""
        start_time = time.time()
        try:
            response = self.agent.run(query)
            response_time = time.time() - start_time
            
            return {
                "query": query,
                "success": True,
                "response_time": response_time,
                "response_length": len(response),
                "timestamp": start_time
            }
        except Exception as e:
            response_time = time.time() - start_time
            return {
                "query": query,
                "success": False,
                "response_time": response_time,
                "error": str(e),
                "timestamp": start_time
            }
    
    async def make_agent_call_async(self, query: str) -> Dict[str, Any]:
        """Make an async agent call and measure response time."""
        start_time = time.time()
        try:
            response = await self.agent.arun(query)
            response_time = time.time() - start_time
            
            return {
                "query": query,
                "success": True,
                "response_time": response_time,
                "response_length": len(response),
                "timestamp": start_time
            }
        except Exception as e:
            response_time = time.time() - start_time
            return {
                "query": query,
                "success": False,
                "response_time": response_time,
                "error": str(e),
                "timestamp": start_time
            }
    
    def run_single_user_test(self, duration_seconds: int = 60) -> Dict[str, Any]:
        """Run single user load test."""
        print(f"🔄 Running single user agent test for {duration_seconds} seconds...")
        
        queries = [
            "Get inventory status overview",
            "Check system health",
            "Analyze supplier performance",
            "Review order fulfillment metrics",
            "Monitor quality control status"
        ]
        
        results = []
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            for query in queries:
                result = self.make_agent_call(query)
                results.append(result)
                time.sleep(1)  # 1 request per second per query
        
        return self._analyze_results(results, "single_user_agent")
    
    async def run_concurrent_user_test(self, num_users: int = 10, duration_seconds: int = 60) -> Dict[str, Any]:
        """Run concurrent user load test."""
        print(f"🔄 Running {num_users} concurrent users agent test for {duration_seconds} seconds...")
        
        queries = [
            "Get comprehensive inventory status",
            "Optimize logistics for US to Canada shipping",
            "Analyze supplier performance metrics",
            "Process pending orders and provide recommendations",
            "Monitor product quality across all batches"
        ]
        
        async def user_worker(user_id: int):
            """Worker function for each user."""
            results = []
            start_time = time.time()
            
            while time.time() - start_time < duration_seconds:
                for query in queries:
                    result = await self.make_agent_call_async(query)
                    result["user_id"] = user_id
                    results.append(result)
                    await asyncio.sleep(2)  # 2 seconds between requests per user
            
            return results
        
        # Run concurrent users
        all_results = []
        tasks = [user_worker(i) for i in range(num_users)]
        
        try:
            user_results = await asyncio.gather(*tasks, return_exceptions=True)
            for result in user_results:
                if isinstance(result, list):
                    all_results.extend(result)
                else:
                    print(f"❌ User worker failed: {result}")
        except Exception as e:
            print(f"❌ Concurrent test failed: {e}")
        
        return self._analyze_results(all_results, f"concurrent_{num_users}_users_agent")
    
    def run_query_complexity_test(self) -> Dict[str, Any]:
        """Run test with queries of varying complexity."""
        print("🔄 Running query complexity test...")
        
        queries = [
            {
                "query": "Get health status",
                "complexity": "simple",
                "expected_tools": 1
            },
            {
                "query": "Analyze inventory status and identify low stock items",
                "complexity": "medium",
                "expected_tools": 2
            },
            {
                "query": "Provide comprehensive operational analysis including inventory, suppliers, orders, and quality control with specific recommendations for improvement",
                "complexity": "complex",
                "expected_tools": 5
            }
        ]
        
        results = []
        for query_info in queries:
            # Run each query multiple times
            for i in range(5):
                result = self.make_agent_call(query_info["query"])
                result["complexity"] = query_info["complexity"]
                result["expected_tools"] = query_info["expected_tools"]
                results.append(result)
                time.sleep(0.5)
        
        return self._analyze_complexity_results(results)
    
    def run_memory_usage_test(self, num_iterations: int = 100) -> Dict[str, Any]:
        """Run memory usage test."""
        print(f"🔄 Running memory usage test with {num_iterations} iterations...")
        
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        queries = [
            "Get inventory status",
            "Check system health",
            "Analyze supplier performance"
        ]
        
        results = []
        memory_usage = []
        
        for i in range(num_iterations):
            query = queries[i % len(queries)]
            result = self.make_agent_call(query)
            result["iteration"] = i
            results.append(result)
            
            # Measure memory usage
            current_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_usage.append(current_memory)
            
            if i % 10 == 0:
                print(f"   Iteration {i}, Memory: {current_memory:.1f}MB")
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        return {
            "test_type": "memory_usage",
            "iterations": num_iterations,
            "initial_memory_mb": initial_memory,
            "final_memory_mb": final_memory,
            "memory_increase_mb": memory_increase,
            "memory_increase_percent": (memory_increase / initial_memory) * 100 if initial_memory > 0 else 0,
            "max_memory_mb": max(memory_usage),
            "avg_memory_mb": statistics.mean(memory_usage),
            "results": self._analyze_results(results, "memory_usage")
        }
    
    def _analyze_results(self, results: List[Dict[str, Any]], test_type: str) -> Dict[str, Any]:
        """Analyze test results."""
        if not results:
            return {"test_type": test_type, "error": "No results to analyze"}
        
        successful_results = [r for r in results if r["success"]]
        failed_results = [r for r in results if not r["success"]]
        
        response_times = [r["response_time"] for r in successful_results]
        response_lengths = [r.get("response_length", 0) for r in successful_results]
        
        analysis = {
            "test_type": test_type,
            "total_requests": len(results),
            "successful_requests": len(successful_results),
            "failed_requests": len(failed_results),
            "success_rate": len(successful_results) / len(results) if results else 0,
            "response_times": {
                "min": min(response_times) if response_times else 0,
                "max": max(response_times) if response_times else 0,
                "mean": statistics.mean(response_times) if response_times else 0,
                "median": statistics.median(response_times) if response_times else 0,
                "p95": self._percentile(response_times, 95) if response_times else 0,
                "p99": self._percentile(response_times, 99) if response_times else 0
            },
            "response_lengths": {
                "min": min(response_lengths) if response_lengths else 0,
                "max": max(response_lengths) if response_lengths else 0,
                "mean": statistics.mean(response_lengths) if response_lengths else 0,
                "median": statistics.median(response_lengths) if response_lengths else 0
            },
            "requests_per_second": len(results) / (max(r["timestamp"] for r in results) - min(r["timestamp"] for r in results)) if results else 0,
            "errors": [r.get("error") for r in failed_results if "error" in r]
        }
        
        return analysis
    
    def _analyze_complexity_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze query complexity test results."""
        complexity_groups = {}
        
        for result in results:
            complexity = result.get("complexity", "unknown")
            if complexity not in complexity_groups:
                complexity_groups[complexity] = []
            complexity_groups[complexity].append(result)
        
        analysis = {
            "test_type": "query_complexity",
            "complexity_groups": {}
        }
        
        for complexity, group_results in complexity_groups.items():
            analysis["complexity_groups"][complexity] = self._analyze_results(group_results, f"complexity_{complexity}")
        
        return analysis
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def print_results(self, results: Dict[str, Any]):
        """Print test results in a formatted way."""
        print(f"\n📊 {results['test_type'].replace('_', ' ').title()} Results")
        print("=" * 50)
        
        if "error" in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"Total Requests: {results['total_requests']}")
        print(f"Successful: {results['successful_requests']}")
        print(f"Failed: {results['failed_requests']}")
        print(f"Success Rate: {results['success_rate']:.2%}")
        print(f"Requests/Second: {results['requests_per_second']:.2f}")
        
        print(f"\nResponse Times:")
        print(f"  Min: {results['response_times']['min']:.3f}s")
        print(f"  Max: {results['response_times']['max']:.3f}s")
        print(f"  Mean: {results['response_times']['mean']:.3f}s")
        print(f"  Median: {results['response_times']['median']:.3f}s")
        print(f"  P95: {results['response_times']['p95']:.3f}s")
        print(f"  P99: {results['response_times']['p99']:.3f}s")
        
        if 'response_lengths' in results:
            print(f"\nResponse Lengths:")
            print(f"  Min: {results['response_lengths']['min']} chars")
            print(f"  Max: {results['response_lengths']['max']} chars")
            print(f"  Mean: {results['response_lengths']['mean']:.1f} chars")
            print(f"  Median: {results['response_lengths']['median']:.1f} chars")
        
        if results['errors']:
            print(f"\nErrors: {len(set(results['errors']))} unique errors")
        
        # Performance assessment
        if results['success_rate'] >= 0.95 and results['response_times']['p95'] <= 5.0:
            print("✅ Performance: EXCELLENT")
        elif results['success_rate'] >= 0.90 and results['response_times']['p95'] <= 10.0:
            print("✅ Performance: GOOD")
        elif results['success_rate'] >= 0.80 and results['response_times']['p95'] <= 20.0:
            print("⚠️  Performance: ACCEPTABLE")
        else:
            print("❌ Performance: POOR")


async def run_agent_load_tests():
    """Run comprehensive agent load tests."""
    print("🚀 Operational Support LangGraph Agent Load Testing")
    print("=" * 60)
    
    # Initialize tester
    tester = OperationalSupportAgentLoadTester()
    if not tester.initialize_agent():
        return
    
    print("✅ Agent initialized, starting load tests...")
    
    # Run different types of tests
    tests = [
        ("Single User Test", lambda: tester.run_single_user_test(60)),
        ("Query Complexity Test", lambda: tester.run_query_complexity_test()),
        ("Memory Usage Test", lambda: tester.run_memory_usage_test(50)),
        ("10 Concurrent Users", lambda: asyncio.run(tester.run_concurrent_user_test(10, 60))),
        ("25 Concurrent Users", lambda: asyncio.run(tester.run_concurrent_user_test(25, 60)))
    ]
    
    all_results = {}
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name}...")
        try:
            result = test_func()
            all_results[test_name] = result
            tester.print_results(result)
        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
            all_results[test_name] = {"error": str(e)}
    
    # Summary
    print(f"\n📋 Agent Load Testing Summary")
    print("=" * 35)
    
    for test_name, result in all_results.items():
        if "error" in result:
            print(f"❌ {test_name}: FAILED")
        else:
            success_rate = result.get("success_rate", 0)
            p95_response = result.get("response_times", {}).get("p95", 0)
            
            if success_rate >= 0.95 and p95_response <= 5.0:
                status = "✅ EXCELLENT"
            elif success_rate >= 0.90 and p95_response <= 10.0:
                status = "✅ GOOD"
            elif success_rate >= 0.80 and p95_response <= 20.0:
                status = "⚠️  ACCEPTABLE"
            else:
                status = "❌ POOR"
            
            print(f"{status} {test_name}: {success_rate:.1%} success, {p95_response:.3f}s P95")


def run_load_tests():
    """Run load tests synchronously."""
    asyncio.run(run_agent_load_tests())


if __name__ == "__main__":
    run_load_tests()
