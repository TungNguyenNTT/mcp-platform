"""
Customer Intelligence LangGraph Agent Load Testing
Tests the Customer Intelligence LangGraph Agent under load conditions.
"""

import asyncio
import os
import time
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters import MultiServerMCPClient
import structlog

logger = structlog.get_logger(__name__)


class CustomerIntelligenceAgentLoadTester:
    """Customer Intelligence LangGraph Agent Load Tester."""
    
    def __init__(self, openai_api_key: str, concurrent_agents: int = 5):
        """Initialize the agent load tester."""
        self.openai_api_key = openai_api_key
        self.concurrent_agents = concurrent_agents
        self.results = []
        
    async def create_agent(self) -> dict:
        """Create a single agent instance."""
        try:
            llm = ChatOpenAI(
                model="gpt-4o-mini",
                api_key=self.openai_api_key,
                temperature=0.1
            )
            
            mcp_client = MultiServerMCPClient()
            await mcp_client.add_server(
                name="customer_intelligence",
                transport="http",
                url="http://localhost:8000/mcp"
            )
            
            tools = await mcp_client.get_tools()
            llm_with_tools = llm.bind_tools(tools)
            
            return {
                "llm": llm,
                "mcp_client": mcp_client,
                "llm_with_tools": llm_with_tools,
                "tools": tools
            }
            
        except Exception as e:
            logger.error("Failed to create agent", error=str(e))
            return None
    
    async def single_agent_request(self, agent: dict, message: str) -> dict:
        """Execute a single request with an agent."""
        start_time = time.time()
        
        try:
            messages = [HumanMessage(content=message)]
            response = await agent["llm_with_tools"].ainvoke(messages)
            
            end_time = time.time()
            response_time = end_time - start_time
            
            result = {
                "message": message,
                "response_time": response_time,
                "success": True,
                "timestamp": start_time,
                "response_length": len(response.content) if hasattr(response, 'content') else 0
            }
            
            return result
            
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            
            result = {
                "message": message,
                "response_time": response_time,
                "success": False,
                "error": str(e),
                "timestamp": start_time
            }
            
            return result
    
    async def load_test_scenario(self, scenario_name: str, messages: list, duration_seconds: int = 60) -> dict:
        """Run a load test scenario with multiple agents."""
        logger.info(f"Starting agent load test scenario: {scenario_name}")
        
        # Create agents
        agents = []
        for i in range(self.concurrent_agents):
            agent = await self.create_agent()
            if agent:
                agents.append(agent)
            else:
                logger.error(f"Failed to create agent {i}")
        
        if not agents:
            logger.error("No agents created successfully")
            return {}
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        # Run concurrent requests
        tasks = []
        request_count = 0
        
        while time.time() < end_time:
            # Create batch of concurrent requests
            batch_tasks = []
            for _ in range(self.concurrent_agents):
                if time.time() >= end_time:
                    break
                
                # Select random message
                message = messages[request_count % len(messages)]
                agent = agents[request_count % len(agents)]
                
                task = self.single_agent_request(agent, message)
                batch_tasks.append(task)
                request_count += 1
            
            # Execute batch
            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            
            # Process results
            for result in batch_results:
                if isinstance(result, Exception):
                    logger.error(f"Agent request failed with exception: {result}")
                else:
                    self.results.append(result)
            
            # Small delay between batches
            await asyncio.sleep(0.1)
        
        # Clean up agents
        for agent in agents:
            try:
                await agent["mcp_client"].close()
            except Exception as e:
                logger.error(f"Error closing agent: {e}")
        
        # Calculate statistics
        scenario_results = [r for r in self.results if r.get("message") in messages]
        
        if scenario_results:
            response_times = [r["response_time"] for r in scenario_results]
            success_count = sum(1 for r in scenario_results if r["success"])
            total_requests = len(scenario_results)
            
            stats = {
                "scenario": scenario_name,
                "duration": duration_seconds,
                "total_requests": total_requests,
                "successful_requests": success_count,
                "failed_requests": total_requests - success_count,
                "success_rate": (success_count / total_requests) * 100 if total_requests > 0 else 0,
                "avg_response_time": sum(response_times) / len(response_times) if response_times else 0,
                "min_response_time": min(response_times) if response_times else 0,
                "max_response_time": max(response_times) if response_times else 0,
                "requests_per_second": total_requests / duration_seconds,
                "concurrent_agents": self.concurrent_agents
            }
            
            # Calculate percentiles
            if response_times:
                sorted_times = sorted(response_times)
                n = len(sorted_times)
                stats["p50_response_time"] = sorted_times[int(n * 0.5)]
                stats["p95_response_time"] = sorted_times[int(n * 0.95)]
                stats["p99_response_time"] = sorted_times[int(n * 0.99)]
            else:
                stats["p50_response_time"] = 0
                stats["p95_response_time"] = 0
                stats["p99_response_time"] = 0
            
            logger.info(f"Agent load test scenario completed: {scenario_name}", **stats)
            return stats
        else:
            logger.error(f"No results for scenario: {scenario_name}")
            return {}
    
    async def test_customer_360_analysis_load(self) -> dict:
        """Test customer 360 analysis under load."""
        messages = [
            f"Get a comprehensive 360-degree view of customer 'CUST-{i:05d}' including their profile, sentiment, behavior patterns, and support history."
            for i in range(50)
        ]
        
        return await self.load_test_scenario("Customer 360 Analysis Load", messages, 30)
    
    async def test_sentiment_analysis_load(self) -> dict:
        """Test sentiment analysis under load."""
        messages = [
            f"Analyze the sentiment of customer 'CUST-{i:05d}' over the last 30 days and provide recommendations for improving their experience."
            for i in range(50)
        ]
        
        return await self.load_test_scenario("Sentiment Analysis Load", messages, 30)
    
    async def test_customer_segmentation_load(self) -> dict:
        """Test customer segmentation under load."""
        messages = [
            "Segment our customers based on lifetime value, purchase frequency, and engagement level to create targeted marketing campaigns.",
            "Create behavioral segments based on purchase patterns, browsing behavior, and support interactions.",
            "Identify high-value customer segments for premium service offerings."
        ]
        
        return await self.load_test_scenario("Customer Segmentation Load", messages, 30)
    
    async def test_behavior_prediction_load(self) -> dict:
        """Test behavior prediction under load."""
        messages = [
            f"Predict the next purchase behavior and churn risk for customer 'CUST-{i:05d}' and provide retention recommendations."
            for i in range(50)
        ]
        
        return await self.load_test_scenario("Behavior Prediction Load", messages, 30)
    
    async def test_support_automation_load(self) -> dict:
        """Test support automation under load."""
        messages = [
            f"Generate an automated support ticket for customer 'CUST-{i:05d}' who reported 'My order is late and I need it urgently'."
            for i in range(50)
        ]
        
        return await self.load_test_scenario("Support Automation Load", messages, 30)
    
    async def test_mixed_workload(self) -> dict:
        """Test mixed workload with various queries."""
        messages = [
            f"Get a comprehensive 360-degree view of customer 'CUST-{i:05d}'",
            f"Analyze the sentiment of customer 'CUST-{i:05d}' over the last 30 days",
            f"Predict the churn risk for customer 'CUST-{i:05d}'",
            f"Generate a support ticket for customer 'CUST-{i:05d}' with issue 'Product not working'",
            "Segment customers based on lifetime value and engagement",
            "Check the system health status and provide performance recommendations"
        ]
        
        return await self.load_test_scenario("Mixed Workload", messages, 60)
    
    async def test_complex_queries_load(self) -> dict:
        """Test complex multi-step queries under load."""
        messages = [
            "Create a complete customer analysis workflow: get customer profile, analyze sentiment, predict behavior, and generate recommendations for customer CUST-12345.",
            "Analyze customer CUST-67890's journey: get their profile, segment them, predict their next purchase, and create a personalized marketing strategy.",
            "For customer CUST-11111, generate a support ticket, analyze their sentiment, predict churn risk, and create a retention plan."
        ]
        
        return await self.load_test_scenario("Complex Queries Load", messages, 60)
    
    async def test_stress_conditions(self) -> dict:
        """Test under stress conditions with high concurrency."""
        logger.info("Starting agent stress test with high concurrency")
        
        # Increase concurrency for stress test
        original_concurrency = self.concurrent_agents
        self.concurrent_agents = 20
        
        messages = [
            f"Get customer 360 view for CUST-{i:05d}"
            for i in range(200)  # More test cases
        ]
        
        result = await self.load_test_scenario("Agent Stress Test", messages, 120)
        
        # Restore original concurrency
        self.concurrent_agents = original_concurrency
        
        return result
    
    async def run_all_load_tests(self) -> bool:
        """Run all agent load tests."""
        logger.info("Starting Customer Intelligence Agent Load Tests")
        
        # Check for OpenAI API key
        if not self.openai_api_key:
            logger.error("OpenAI API key not provided")
            return False
        
        tests = [
            self.test_customer_360_analysis_load,
            self.test_sentiment_analysis_load,
            self.test_customer_segmentation_load,
            self.test_behavior_prediction_load,
            self.test_support_automation_load,
            self.test_mixed_workload,
            self.test_complex_queries_load,
            self.test_stress_conditions,
        ]
        
        all_results = []
        
        for test in tests:
            try:
                result = await test()
                if result:
                    all_results.append(result)
            except Exception as e:
                logger.error(f"Agent load test {test.__name__} failed", error=str(e))
        
        # Analyze overall results
        if all_results:
            total_requests = sum(r.get("total_requests", 0) for r in all_results)
            total_successful = sum(r.get("successful_requests", 0) for r in all_results)
            avg_response_times = [r.get("avg_response_time", 0) for r in all_results if r.get("avg_response_time", 0) > 0]
            
            overall_stats = {
                "total_requests": total_requests,
                "total_successful": total_successful,
                "overall_success_rate": (total_successful / total_requests) * 100 if total_requests > 0 else 0,
                "avg_response_time": sum(avg_response_times) / len(avg_response_times) if avg_response_times else 0,
                "scenarios_tested": len(all_results)
            }
            
            logger.info("Agent Load Test Summary", **overall_stats)
            
            # Check performance thresholds
            performance_ok = True
            
            for result in all_results:
                if result.get("avg_response_time", 0) > 5.0:  # 5 second threshold for agent responses
                    logger.warning(f"Slow agent response time in {result['scenario']}: {result['avg_response_time']:.2f}s")
                    performance_ok = False
                
                if result.get("success_rate", 0) < 90:  # 90% success rate threshold for agents
                    logger.warning(f"Low agent success rate in {result['scenario']}: {result['success_rate']:.1f}%")
                    performance_ok = False
            
            if performance_ok:
                logger.info("🎉 All agent load tests passed performance thresholds!")
                return True
            else:
                logger.error("❌ Some agent load tests failed performance thresholds")
                return False
        else:
            logger.error("❌ No agent load test results generated")
            return False
    
    async def close(self):
        """Clean up resources."""
        pass


async def main():
    """Main entry point."""
    print("🚀 Customer Intelligence LangGraph Agent Load Testing")
    print("=" * 70)
    
    # Get OpenAI API key
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        print("❌ OPENAI_API_KEY environment variable not set")
        sys.exit(1)
    
    tester = CustomerIntelligenceAgentLoadTester(openai_api_key, concurrent_agents=5)
    
    try:
        success = await tester.run_all_load_tests()
        
        if success:
            print("\n🎉 All agent load tests passed! Agent performance is within acceptable limits.")
            sys.exit(0)
        else:
            print("\n❌ Some agent load tests failed. Please check the logs for performance issues.")
            sys.exit(1)
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main())
