"""
Advanced Business Tools LangGraph Agent Load Testing
"""

import asyncio
import time
import statistics
from typing import Dict, Any, List
from concurrent.futures import ThreadPoolExecutor, as_completed
import os

# Mock OpenAI API key if not set
if not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = "test-key-for-testing"

from test.integration.langgraph_agent.test_advanced_business_tools_agent import AdvancedBusinessToolsAgent


class AdvancedBusinessToolsAgentLoadTester:
    """Load testing client for Advanced Business Tools LangGraph Agent."""
    
    def __init__(self, mcp_servers: Dict[str, str] = None):
        """Initialize the agent load tester."""
        self.mcp_servers = mcp_servers or {
            "advanced_business_tools": "http://localhost:8000/mcp"
        }
        self.agent = None
    
    def _create_agent(self) -> AdvancedBusinessToolsAgent:
        """Create a new agent instance."""
        return AdvancedBusinessToolsAgent(self.mcp_servers)
    
    async def test_single_agent_request(self, message: str) -> Dict[str, Any]:
        """Test a single agent request."""
        start_time = time.time()
        
        try:
            # Create a new agent instance for each request to avoid state issues
            agent = self._create_agent()
            response = await agent.run(message)
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            return {
                "success": response is not None and not response.startswith("Error:"),
                "response_time_ms": response_time,
                "response_length": len(response) if response else 0,
                "message": message,
                "error": None
            }
            
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            return {
                "success": False,
                "response_time_ms": response_time,
                "response_length": 0,
                "message": message,
                "error": str(e)
            }
    
    async def run_agent_load_test(self, 
                                 messages: List[str], 
                                 concurrent_users: int = 5) -> Dict[str, Any]:
        """Run load test with specified parameters."""
        print(f"🧪 Agent Load Testing")
        print(f"   Messages: {len(messages)}")
        print(f"   Concurrent Users: {concurrent_users}")
        
        results = []
        start_time = time.time()
        
        # Create tasks for concurrent execution
        tasks = []
        for message in messages:
            task = self.test_single_agent_request(message)
            tasks.append(task)
        
        # Run tasks with concurrency limit
        semaphore = asyncio.Semaphore(concurrent_users)
        
        async def limited_request(message):
            async with semaphore:
                return await self.test_single_agent_request(message)
        
        # Execute all tasks
        limited_tasks = [limited_request(msg) for msg in messages]
        results = await asyncio.gather(*limited_tasks, return_exceptions=True)
        
        # Filter out exceptions and convert to proper format
        valid_results = []
        for result in results:
            if isinstance(result, dict):
                valid_results.append(result)
            else:
                # Handle exceptions
                valid_results.append({
                    "success": False,
                    "response_time_ms": 0,
                    "response_length": 0,
                    "message": "unknown",
                    "error": str(result)
                })
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Calculate statistics
        successful_requests = [r for r in valid_results if r["success"]]
        failed_requests = [r for r in valid_results if not r["success"]]
        
        response_times = [r["response_time_ms"] for r in successful_requests]
        response_lengths = [r["response_length"] for r in successful_requests]
        
        stats = {
            "total_requests": len(valid_results),
            "successful_requests": len(successful_requests),
            "failed_requests": len(failed_requests),
            "success_rate": len(successful_requests) / len(valid_results) if valid_results else 0,
            "total_time_seconds": total_time,
            "requests_per_second": len(valid_results) / total_time if total_time > 0 else 0,
            "response_times": {
                "min_ms": min(response_times) if response_times else 0,
                "max_ms": max(response_times) if response_times else 0,
                "avg_ms": statistics.mean(response_times) if response_times else 0,
                "median_ms": statistics.median(response_times) if response_times else 0,
                "p95_ms": self._percentile(response_times, 95) if response_times else 0,
                "p99_ms": self._percentile(response_times, 99) if response_times else 0
            },
            "response_lengths": {
                "min_chars": min(response_lengths) if response_lengths else 0,
                "max_chars": max(response_lengths) if response_lengths else 0,
                "avg_chars": statistics.mean(response_lengths) if response_lengths else 0,
                "median_chars": statistics.median(response_lengths) if response_lengths else 0
            },
            "errors": [r["error"] for r in failed_requests if r["error"]]
        }
        
        return stats
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        sorted_data = sorted(data)
        index = int((percentile / 100) * len(sorted_data))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    async def run_comprehensive_agent_load_test(self) -> Dict[str, Any]:
        """Run comprehensive load test for the agent."""
        print("🚀 Advanced Business Tools LangGraph Agent Load Test")
        print("=" * 60)
        
        # Define test scenarios
        test_scenarios = [
            {
                "name": "Cross-Domain Analytics",
                "messages": [
                    "Analyze cross-domain insights between product intelligence and market intelligence for the last 30 days, focusing on correlation patterns and trend analysis.",
                    "What are the key correlations between product performance and market trends?",
                    "How do customer intelligence and market intelligence interact in our business?",
                    "Show me cross-domain patterns across all intelligence domains.",
                    "Analyze the relationship between operational data and business outcomes."
                ],
                "concurrent_users": 3
            },
            {
                "name": "Predictive Analytics",
                "messages": [
                    "Generate predictive analytics for sales forecasting over the next 90 days using ensemble models with confidence intervals and feature importance analysis.",
                    "Predict customer churn for the next quarter with confidence intervals.",
                    "Forecast inventory demand for the holiday season.",
                    "What will be the revenue trends for the next 6 months?",
                    "Predict market demand for our new product line."
                ],
                "concurrent_users": 2
            },
            {
                "name": "Business Process Automation",
                "messages": [
                    "Create an automated workflow for inventory management with semi-automated triggers when stock levels fall below 10 units, including supplier notification and monitoring.",
                    "Design a customer onboarding automation workflow.",
                    "Create a workflow for automated report generation and distribution.",
                    "Set up automated alerts for performance anomalies.",
                    "Design a workflow for automated data quality checks."
                ],
                "concurrent_users": 2
            },
            {
                "name": "Advanced Reporting",
                "messages": [
                    "Generate a comprehensive executive dashboard report combining data from PostgreSQL and ClickHouse, including AI-powered insights and performance recommendations.",
                    "Create a sales performance report with visualizations.",
                    "Generate a customer analytics report with segmentation insights.",
                    "Create a financial performance dashboard.",
                    "Generate a market analysis report with competitive insights."
                ],
                "concurrent_users": 2
            },
            {
                "name": "Data Integration",
                "messages": [
                    "Integrate data from multiple sources (PostgreSQL, ClickHouse, ElasticSearch) with real-time processing, including data quality checks and performance monitoring.",
                    "Set up data synchronization between our CRM and analytics systems.",
                    "Integrate social media data with our customer intelligence platform.",
                    "Create a real-time data pipeline for operational metrics.",
                    "Integrate third-party market data with our internal systems."
                ],
                "concurrent_users": 2
            },
            {
                "name": "System Health and Monitoring",
                "messages": [
                    "Check the current system health status and provide performance recommendations for the Advanced Business Tools server.",
                    "What is the current performance of our analytics systems?",
                    "Show me the health status of all connected databases.",
                    "What are the current system metrics and alerts?",
                    "Provide recommendations for system optimization."
                ],
                "concurrent_users": 5
            }
        ]
        
        all_results = {}
        
        for scenario in test_scenarios:
            print(f"\n📊 Testing {scenario['name']}...")
            
            result = await self.run_agent_load_test(
                scenario["messages"],
                scenario["concurrent_users"]
            )
            
            all_results[scenario["name"]] = result
            
            # Print results
            print(f"   ✅ Success Rate: {result['success_rate']:.2%}")
            print(f"   ⚡ Requests/sec: {result['requests_per_second']:.2f}")
            print(f"   ⏱️  Avg Response: {result['response_times']['avg_ms']:.2f}ms")
            print(f"   📈 P95 Response: {result['response_times']['p95_ms']:.2f}ms")
            print(f"   🚨 P99 Response: {result['response_times']['p99_ms']:.2f}ms")
            print(f"   📝 Avg Response Length: {result['response_lengths']['avg_chars']:.0f} chars")
            
            if result["failed_requests"] > 0:
                print(f"   ❌ Failed Requests: {result['failed_requests']}")
        
        # Overall summary
        print("\n📊 Overall Agent Load Test Summary:")
        print("=" * 40)
        
        total_requests = sum(r["total_requests"] for r in all_results.values())
        total_successful = sum(r["successful_requests"] for r in all_results.values())
        overall_success_rate = total_successful / total_requests if total_requests > 0 else 0
        
        all_response_times = []
        all_response_lengths = []
        for result in all_results.values():
            all_response_times.extend([r for r in result["response_times"].values() if r > 0])
            all_response_lengths.extend([r for r in result["response_lengths"].values() if r > 0])
        
        print(f"   Total Requests: {total_requests}")
        print(f"   Successful Requests: {total_successful}")
        print(f"   Overall Success Rate: {overall_success_rate:.2%}")
        
        if all_response_times:
            print(f"   Overall Avg Response: {statistics.mean(all_response_times):.2f}ms")
            print(f"   Overall P95 Response: {self._percentile(all_response_times, 95):.2f}ms")
            print(f"   Overall P99 Response: {self._percentile(all_response_times, 99):.2f}ms")
        
        if all_response_lengths:
            print(f"   Overall Avg Response Length: {statistics.mean(all_response_lengths):.0f} chars")
        
        # Performance recommendations
        print("\n💡 Agent Performance Recommendations:")
        
        slow_scenarios = []
        for scenario_name, result in all_results.items():
            if result["response_times"]["p95_ms"] > 5000:  # 5 seconds
                slow_scenarios.append((scenario_name, result["response_times"]["p95_ms"]))
        
        if slow_scenarios:
            print("   ⚠️  Scenarios with P95 response time > 5s:")
            for scenario_name, p95_time in slow_scenarios:
                print(f"      - {scenario_name}: {p95_time:.2f}ms")
        else:
            print("   ✅ All scenarios meet performance targets (P95 < 5s)")
        
        high_error_scenarios = []
        for scenario_name, result in all_results.items():
            if result["success_rate"] < 0.90:
                high_error_scenarios.append((scenario_name, result["success_rate"]))
        
        if high_error_scenarios:
            print("   ⚠️  Scenarios with success rate < 90%:")
            for scenario_name, success_rate in high_error_scenarios:
                print(f"      - {scenario_name}: {success_rate:.2%}")
        else:
            print("   ✅ All scenarios meet reliability targets (success rate > 90%)")
        
        # Response quality analysis
        short_responses = []
        for scenario_name, result in all_results.items():
            if result["response_lengths"]["avg_chars"] < 50:
                short_responses.append((scenario_name, result["response_lengths"]["avg_chars"]))
        
        if short_responses:
            print("   ⚠️  Scenarios with short average responses (< 50 chars):")
            for scenario_name, avg_length in short_responses:
                print(f"      - {scenario_name}: {avg_length:.0f} chars")
        else:
            print("   ✅ All scenarios provide adequate response length")
        
        return all_results


async def main():
    """Main function for running agent load tests."""
    load_tester = AdvancedBusinessToolsAgentLoadTester()
    await load_tester.run_comprehensive_agent_load_test()


if __name__ == "__main__":
    asyncio.run(main())
