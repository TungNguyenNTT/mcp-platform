"""
Enterprise Data Models LangGraph Agent Load Testing

Load testing for Enterprise Data Models LangGraph agent performance.
"""

import asyncio
import json
import logging
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, List, Tuple
from datetime import datetime

# Add project root to path
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from components.mcp.enterprise_data_models_langgraph.core import create_enterprise_data_models_agent

logger = logging.getLogger(__name__)


class LoadTestEnterpriseDataModelsLangGraphAgent:
    """Load testing suite for Enterprise Data Models LangGraph agent."""
    
    def __init__(self):
        self.agent = None
        self.results = []
        
    async def setup_agent(self):
        """Setup the agent for testing."""
        try:
            self.agent = create_enterprise_data_models_agent(
                model_name="gpt-4o-mini",
                temperature=0.1,
                use_mcp_server=False,  # Use mock tools for load testing
                max_iterations=5
            )
            logger.info("✅ Agent setup completed")
            return True
        except Exception as e:
            logger.error(f"❌ Agent setup failed: {e}")
            return False
    
    async def make_agent_request(self, message: str, timeout: int = 30) -> Tuple[bool, float, str, str]:
        """Make a single agent request and measure response time."""
        start_time = time.time()
        try:
            response = await asyncio.wait_for(
                self.agent.arun(message),
                timeout=timeout
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            
            success = response is not None and len(response) > 0
            error_msg = None if success else "Empty or None response"
            
            return success, response_time, error_msg, response or ""
            
        except asyncio.TimeoutError:
            end_time = time.time()
            response_time = end_time - start_time
            return False, response_time, "Request timeout", ""
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            return False, response_time, str(e), ""
    
    async def test_single_agent_performance(self, message: str, iterations: int = 10) -> Dict[str, Any]:
        """Test performance of a single agent request."""
        logger.info(f"Testing agent performance with message: '{message[:50]}...' ({iterations} iterations)")
        
        response_times = []
        success_count = 0
        errors = []
        responses = []
        
        for i in range(iterations):
            success, response_time, error, response = await self.make_agent_request(message)
            response_times.append(response_time)
            responses.append(response)
            
            if success:
                success_count += 1
            else:
                errors.append(error)
            
            # Small delay between requests
            await asyncio.sleep(0.1)
        
        # Calculate statistics
        avg_response_time = statistics.mean(response_times)
        median_response_time = statistics.median(response_times)
        min_response_time = min(response_times)
        max_response_time = max(response_times)
        p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 1 else avg_response_time
        p99_response_time = statistics.quantiles(response_times, n=100)[98] if len(response_times) > 1 else avg_response_time
        
        success_rate = (success_count / iterations) * 100
        
        result = {
            "message": message,
            "iterations": iterations,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "errors": errors,
            "sample_responses": responses[:3]  # Keep first 3 responses as samples
        }
        
        logger.info(f"✅ Agent performance: {success_rate:.1f}% success, {avg_response_time:.3f}s avg response time")
        return result
    
    async def test_concurrent_agent_requests(self, message: str, concurrent_users: int = 5, requests_per_user: int = 3) -> Dict[str, Any]:
        """Test concurrent agent request performance."""
        logger.info(f"Testing agent with {concurrent_users} concurrent users, {requests_per_user} requests each...")
        
        all_response_times = []
        success_count = 0
        total_requests = concurrent_users * requests_per_user
        errors = []
        responses = []
        
        async def user_requests():
            user_response_times = []
            user_success_count = 0
            user_errors = []
            user_responses = []
            
            for _ in range(requests_per_user):
                success, response_time, error, response = await self.make_agent_request(message)
                user_response_times.append(response_time)
                user_responses.append(response)
                
                if success:
                    user_success_count += 1
                else:
                    user_errors.append(error)
                
                # Small delay between requests
                await asyncio.sleep(0.05)
            
            return user_response_times, user_success_count, user_errors, user_responses
        
        # Execute concurrent requests
        tasks = [user_requests() for _ in range(concurrent_users)]
        results = await asyncio.gather(*tasks)
        
        for user_response_times, user_success_count, user_errors, user_responses in results:
            all_response_times.extend(user_response_times)
            success_count += user_success_count
            errors.extend(user_errors)
            responses.extend(user_responses)
        
        # Calculate statistics
        avg_response_time = statistics.mean(all_response_times)
        median_response_time = statistics.median(all_response_times)
        min_response_time = min(all_response_times)
        max_response_time = max(all_response_times)
        p95_response_time = statistics.quantiles(all_response_times, n=20)[18] if len(all_response_times) > 1 else avg_response_time
        p99_response_time = statistics.quantiles(all_response_times, n=100)[98] if len(all_response_times) > 1 else avg_response_time
        
        success_rate = (success_count / total_requests) * 100
        requests_per_second = total_requests / max(all_response_times) if all_response_times else 0
        
        result = {
            "message": message,
            "concurrent_users": concurrent_users,
            "requests_per_user": requests_per_user,
            "total_requests": total_requests,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "requests_per_second": requests_per_second,
            "errors": errors,
            "sample_responses": responses[:5]  # Keep first 5 responses as samples
        }
        
        logger.info(f"✅ Agent concurrent: {success_rate:.1f}% success, {avg_response_time:.3f}s avg, {requests_per_second:.1f} req/s")
        return result
    
    async def test_mixed_agent_workload(self, iterations: int = 30) -> Dict[str, Any]:
        """Test mixed agent workload performance."""
        logger.info(f"Testing mixed agent workload with {iterations} iterations...")
        
        # Define workload mix
        workload_mix = [
            ("Get the Product model schema and show me the available fields", 0.25),
            ("Create a new product instance with name 'Test Product' and price 99.99", 0.20),
            ("Validate this product data: {'name': 'Test', 'price': 50, 'category': 'Electronics'}", 0.20),
            ("Show me the MarketTrend model and its capabilities", 0.15),
            ("Get the universal framework models available", 0.10),
            ("Explain the data validation rules for the User model", 0.10)
        ]
        
        all_response_times = []
        success_count = 0
        message_stats = {}
        errors = []
        responses = []
        
        for i in range(iterations):
            # Select message based on workload mix
            import random
            rand = random.random()
            cumulative = 0
            selected_message = None
            
            for message, weight in workload_mix:
                cumulative += weight
                if rand <= cumulative:
                    selected_message = message
                    break
            
            # Make request
            success, response_time, error, response = await self.make_agent_request(selected_message)
            all_response_times.append(response_time)
            responses.append(response)
            
            if success:
                success_count += 1
            else:
                errors.append(f"{selected_message[:30]}...: {error}")
            
            # Track per-message stats
            if selected_message not in message_stats:
                message_stats[selected_message] = {"response_times": [], "success_count": 0}
            
            message_stats[selected_message]["response_times"].append(response_time)
            if success:
                message_stats[selected_message]["success_count"] += 1
            
            # Small delay between requests
            await asyncio.sleep(0.05)
        
        # Calculate overall statistics
        avg_response_time = statistics.mean(all_response_times)
        median_response_time = statistics.median(all_response_times)
        min_response_time = min(all_response_times)
        max_response_time = max(all_response_times)
        p95_response_time = statistics.quantiles(all_response_times, n=20)[18] if len(all_response_times) > 1 else avg_response_time
        p99_response_time = statistics.quantiles(all_response_times, n=100)[98] if len(all_response_times) > 1 else avg_response_time
        
        success_rate = (success_count / iterations) * 100
        
        # Calculate per-message statistics
        message_results = {}
        for message, stats in message_stats.items():
            if stats["response_times"]:
                message_results[message] = {
                    "success_count": stats["success_count"],
                    "total_requests": len(stats["response_times"]),
                    "success_rate": (stats["success_count"] / len(stats["response_times"])) * 100,
                    "avg_response_time": statistics.mean(stats["response_times"]),
                    "median_response_time": statistics.median(stats["response_times"]),
                    "min_response_time": min(stats["response_times"]),
                    "max_response_time": max(stats["response_times"])
                }
        
        result = {
            "iterations": iterations,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "message_results": message_results,
            "errors": errors,
            "sample_responses": responses[:5]  # Keep first 5 responses as samples
        }
        
        logger.info(f"✅ Mixed agent workload: {success_rate:.1f}% success, {avg_response_time:.3f}s avg response time")
        return result
    
    async def test_sustained_agent_load(self, message: str, duration_seconds: int = 60, requests_per_second: int = 2) -> Dict[str, Any]:
        """Test sustained agent load performance."""
        logger.info(f"Testing agent sustained load for {duration_seconds}s at {requests_per_second} req/s...")
        
        all_response_times = []
        success_count = 0
        errors = []
        responses = []
        start_time = time.time()
        request_count = 0
        
        # Calculate request interval
        request_interval = 1.0 / requests_per_second
        
        while time.time() - start_time < duration_seconds:
            request_start = time.time()
            
            success, response_time, error, response = await self.make_agent_request(message)
            all_response_times.append(response_time)
            responses.append(response)
            request_count += 1
            
            if success:
                success_count += 1
            else:
                errors.append(f"Request {request_count}: {error}")
            
            # Wait for next request interval
            elapsed = time.time() - request_start
            sleep_time = max(0, request_interval - elapsed)
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
        actual_duration = time.time() - start_time
        
        # Calculate statistics
        if all_response_times:
            avg_response_time = statistics.mean(all_response_times)
            median_response_time = statistics.median(all_response_times)
            min_response_time = min(all_response_times)
            max_response_time = max(all_response_times)
            p95_response_time = statistics.quantiles(all_response_times, n=20)[18] if len(all_response_times) > 1 else avg_response_time
            p99_response_time = statistics.quantiles(all_response_times, n=100)[98] if len(all_response_times) > 1 else avg_response_time
        else:
            avg_response_time = median_response_time = min_response_time = max_response_time = p95_response_time = p99_response_time = 0
        
        success_rate = (success_count / request_count) * 100 if request_count > 0 else 0
        actual_rps = request_count / actual_duration if actual_duration > 0 else 0
        
        result = {
            "message": message,
            "duration_seconds": actual_duration,
            "target_rps": requests_per_second,
            "actual_rps": actual_rps,
            "total_requests": request_count,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_response_time": avg_response_time,
            "median_response_time": median_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "p95_response_time": p95_response_time,
            "p99_response_time": p99_response_time,
            "errors": errors,
            "sample_responses": responses[:5]  # Keep first 5 responses as samples
        }
        
        logger.info(f"✅ Agent sustained load: {success_rate:.1f}% success, {actual_rps:.1f} req/s, {avg_response_time:.3f}s avg")
        return result
    
    async def test_agent_tool_usage(self) -> Dict[str, Any]:
        """Test agent tool usage patterns."""
        logger.info("Testing agent tool usage patterns...")
        
        # Test messages that should trigger specific tools
        tool_test_messages = [
            ("Get the Product model", "get_product_model"),
            ("Show me the User model", "get_user_model"),
            ("Validate this data", "validate_model_data"),
            ("Serialize to database", "serialize_model_to_database"),
            ("Get model schema", "get_model_schema"),
            ("Show performance metrics", "get_model_performance_metrics"),
            ("Get health status", "get_health_status")
        ]
        
        tool_usage_results = {}
        
        for message, expected_tool in tool_test_messages:
            logger.info(f"Testing tool usage for: {message}")
            
            success, response_time, error, response = await self.make_agent_request(message)
            
            # Analyze response for tool usage indicators
            tool_used = expected_tool in response.lower() if response else False
            
            tool_usage_results[message] = {
                "expected_tool": expected_tool,
                "success": success,
                "response_time": response_time,
                "tool_used": tool_used,
                "error": error,
                "response_length": len(response) if response else 0
            }
        
        result = {
            "tool_usage_results": tool_usage_results,
            "total_tests": len(tool_test_messages),
            "successful_tests": sum(1 for r in tool_usage_results.values() if r["success"]),
            "tools_used_correctly": sum(1 for r in tool_usage_results.values() if r["tool_used"])
        }
        
        logger.info(f"✅ Tool usage test: {result['successful_tests']}/{result['total_tests']} successful, {result['tools_used_correctly']} tools used correctly")
        return result
    
    async def run_all_load_tests(self) -> Dict[str, Any]:
        """Run all load tests and return comprehensive results."""
        logger.info("🧪 Starting Enterprise Data Models LangGraph Agent load tests...")
        
        # Setup agent
        if not await self.setup_agent():
            logger.error("Failed to setup agent, aborting tests")
            return {"error": "Failed to setup agent"}
        
        all_results = {}
        
        # Test individual agent performance
        logger.info("📊 Testing individual agent performance...")
        individual_tests = [
            "Get the Product model schema and show me the available fields",
            "Create a new product instance with name 'Test Product' and price 99.99",
            "Validate this product data: {'name': 'Test', 'price': 50, 'category': 'Electronics'}",
            "Show me the MarketTrend model and its capabilities",
            "Get the universal framework models available"
        ]
        
        individual_results = {}
        for message in individual_tests:
            result = await self.test_single_agent_performance(message, iterations=5)
            individual_results[message] = result
        
        all_results["individual_performance"] = individual_results
        
        # Test concurrent agent requests
        logger.info("📊 Testing concurrent agent request performance...")
        concurrent_results = {}
        for message in individual_tests[:3]:  # Test first 3 messages
            result = await self.test_concurrent_agent_requests(message, concurrent_users=3, requests_per_user=2)
            concurrent_results[message] = result
        
        all_results["concurrent_performance"] = concurrent_results
        
        # Test mixed agent workload
        logger.info("📊 Testing mixed agent workload performance...")
        mixed_result = await self.test_mixed_agent_workload(iterations=15)
        all_results["mixed_workload"] = mixed_result
        
        # Test sustained agent load
        logger.info("📊 Testing sustained agent load performance...")
        sustained_result = await self.test_sustained_agent_load(
            "Get the Product model and explain its features",
            duration_seconds=30,
            requests_per_second=1
        )
        all_results["sustained_load"] = sustained_result
        
        # Test agent tool usage
        logger.info("📊 Testing agent tool usage patterns...")
        tool_usage_result = await self.test_agent_tool_usage()
        all_results["tool_usage"] = tool_usage_result
        
        # Generate summary
        all_results["summary"] = self._generate_summary(all_results)
        
        logger.info("🎉 Agent load testing completed!")
        return all_results
    
    def _generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics from all test results."""
        summary = {
            "test_timestamp": datetime.now().isoformat(),
            "overall_performance": {},
            "performance_targets": {
                "target_avg_response_time_ms": 5000,  # 5 seconds for agent responses
                "target_success_rate_percent": 95.0
            },
            "recommendations": []
        }
        
        # Analyze individual performance
        individual_results = results.get("individual_performance", {})
        if individual_results:
            all_avg_times = [r["avg_response_time"] for r in individual_results.values()]
            all_success_rates = [r["success_rate"] for r in individual_results.values()]
            
            summary["overall_performance"]["avg_response_time_ms"] = statistics.mean(all_avg_times) * 1000
            summary["overall_performance"]["min_response_time_ms"] = min(all_avg_times) * 1000
            summary["overall_performance"]["max_response_time_ms"] = max(all_avg_times) * 1000
            summary["overall_performance"]["avg_success_rate_percent"] = statistics.mean(all_success_rates)
            summary["overall_performance"]["min_success_rate_percent"] = min(all_success_rates)
        
        # Analyze concurrent performance
        concurrent_results = results.get("concurrent_performance", {})
        if concurrent_results:
            concurrent_avg_times = [r["avg_response_time"] for r in concurrent_results.values()]
            concurrent_success_rates = [r["success_rate"] for r in concurrent_results.values()]
            
            summary["overall_performance"]["concurrent_avg_response_time_ms"] = statistics.mean(concurrent_avg_times) * 1000
            summary["overall_performance"]["concurrent_avg_success_rate_percent"] = statistics.mean(concurrent_success_rates)
        
        # Analyze mixed workload
        mixed_result = results.get("mixed_workload", {})
        if mixed_result:
            summary["overall_performance"]["mixed_workload_avg_response_time_ms"] = mixed_result["avg_response_time"] * 1000
            summary["overall_performance"]["mixed_workload_success_rate_percent"] = mixed_result["success_rate"]
        
        # Analyze sustained load
        sustained_result = results.get("sustained_load", {})
        if sustained_result:
            summary["overall_performance"]["sustained_load_avg_response_time_ms"] = sustained_result["avg_response_time"] * 1000
            summary["overall_performance"]["sustained_load_success_rate_percent"] = sustained_result["success_rate"]
            summary["overall_performance"]["sustained_load_actual_rps"] = sustained_result["actual_rps"]
        
        # Analyze tool usage
        tool_usage_result = results.get("tool_usage", {})
        if tool_usage_result:
            summary["overall_performance"]["tool_usage_success_rate"] = (tool_usage_result["successful_tests"] / tool_usage_result["total_tests"]) * 100
            summary["overall_performance"]["tool_usage_accuracy"] = (tool_usage_result["tools_used_correctly"] / tool_usage_result["total_tests"]) * 100
        
        # Generate recommendations
        avg_response_time_ms = summary["overall_performance"].get("avg_response_time_ms", 0)
        avg_success_rate = summary["overall_performance"].get("avg_success_rate_percent", 0)
        
        if avg_response_time_ms > 5000:
            summary["recommendations"].append("Consider optimizing agent response times - current average exceeds 5s target")
        
        if avg_success_rate < 95.0:
            summary["recommendations"].append("Investigate agent error causes - success rate below 95% target")
        
        if not summary["recommendations"]:
            summary["recommendations"].append("Agent performance meets all targets - system is performing well")
        
        return summary


async def main():
    """Main function to run load tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Load test Enterprise Data Models LangGraph Agent")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    parser.add_argument("--output", "-o", help="Output file for results")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    # Run load tests
    tester = LoadTestEnterpriseDataModelsLangGraphAgent()
    results = await tester.run_all_load_tests()
    
    # Save results if output file specified
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        logger.info(f"Results saved to {args.output}")
    
    # Print summary
    summary = results.get("summary", {})
    overall_perf = summary.get("overall_performance", {})
    
    print("\n" + "="*60)
    print("📊 AGENT LOAD TEST SUMMARY")
    print("="*60)
    print(f"Average Response Time: {overall_perf.get('avg_response_time_ms', 0):.1f}ms")
    print(f"Average Success Rate: {overall_perf.get('avg_success_rate_percent', 0):.1f}%")
    print(f"Concurrent Avg Response Time: {overall_perf.get('concurrent_avg_response_time_ms', 0):.1f}ms")
    print(f"Mixed Workload Success Rate: {overall_perf.get('mixed_workload_success_rate_percent', 0):.1f}%")
    print(f"Sustained Load RPS: {overall_perf.get('sustained_load_actual_rps', 0):.1f}")
    print(f"Tool Usage Success Rate: {overall_perf.get('tool_usage_success_rate', 0):.1f}%")
    print(f"Tool Usage Accuracy: {overall_perf.get('tool_usage_accuracy', 0):.1f}%")
    
    print("\n📋 RECOMMENDATIONS:")
    for rec in summary.get("recommendations", []):
        print(f"  • {rec}")
    
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
