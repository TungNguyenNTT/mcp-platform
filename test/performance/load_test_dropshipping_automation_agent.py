#!/usr/bin/env python3
"""
Load testing for Dropshipping Automation LangGraph Agent
Tests agent performance under various load conditions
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

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_mcp_adapters import MultiServerMCPClient

@dataclass
class AgentLoadTestResult:
    """Result of an agent load test"""
    test_name: str
    total_queries: int
    successful_queries: int
    failed_queries: int
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    p95_response_time: float
    p99_response_time: float
    queries_per_second: float
    errors: List[str]

class DropshippingAutomationAgent:
    """LangGraph Agent for Dropshipping Automation"""
    
    def __init__(self, mcp_client: MultiServerMCPClient, api_key: str = "test-key"):
        self.mcp_client = mcp_client
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=api_key,
            temperature=0.1
        )
        self.tools = []
        self.graph = None
        
    async def initialize(self):
        """Initialize the agent with MCP tools"""
        try:
            # Get available tools from MCP server
            tools = await self.mcp_client.get_tools()
            self.tools = tools
            
            # Create tool node
            tool_node = ToolNode(tools)
            
            # Define the graph
            def should_continue(state: Dict[str, Any]) -> str:
                messages = state["messages"]
                last_message = messages[-1]
                if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                    return "tools"
                return END
            
            def call_model(state: Dict[str, Any]) -> Dict[str, Any]:
                messages = state["messages"]
                response = self.llm.invoke(messages)
                return {"messages": [response]}
            
            # Build the graph
            workflow = StateGraph({"messages": list})
            workflow.add_node("agent", call_model)
            workflow.add_node("tools", tool_node)
            workflow.add_edge("tools", "agent")
            workflow.add_conditional_edges("agent", should_continue)
            workflow.set_entry_point("agent")
            
            self.graph = workflow.compile()
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize agent: {e}")
            return False
    
    async def run_query(self, query: str) -> Tuple[bool, float, str]:
        """Run a query through the agent"""
        start_time = time.time()
        try:
            messages = [HumanMessage(content=query)]
            result = await self.graph.ainvoke({"messages": messages})
            end_time = time.time()
            response_time = end_time - start_time
            return True, response_time, ""
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            return False, response_time, str(e)

class AgentLoadTester:
    """Load tester for Dropshipping Automation LangGraph Agent"""
    
    def __init__(self, server_url: str = "http://localhost:8000/mcp", api_key: str = "test-key"):
        self.server_url = server_url
        self.api_key = api_key
        self.client = None
        self.agent = None
        
    async def connect(self) -> bool:
        """Connect to MCP server and initialize agent"""
        try:
            # Connect to MCP server
            self.client = MultiServerMCPClient()
            await self.client.connect(self.server_url)
            print(f"✅ Connected to MCP server at {self.server_url}")
            
            # Initialize agent
            self.agent = DropshippingAutomationAgent(self.client, self.api_key)
            if not await self.agent.initialize():
                return False
            
            print(f"✅ Agent initialized with {len(self.agent.tools)} tools")
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect: {e}")
            return False
    
    async def concurrent_queries_test(
        self, 
        queries: List[str], 
        concurrency: int = 5
    ) -> AgentLoadTestResult:
        """Test concurrent queries"""
        print(f"🔄 Testing {len(queries)} concurrent queries (concurrency: {concurrency})...")
        
        # Create semaphore to limit concurrency
        semaphore = asyncio.Semaphore(concurrency)
        
        async def limited_query(query):
            async with semaphore:
                return await self.agent.run_query(query)
        
        # Create tasks
        tasks = [limited_query(query) for query in queries]
        
        # Execute all queries
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        total_time = time.time() - start_time
        
        # Analyze results
        successful = []
        failed = []
        errors = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed.append(0.0)
                errors.append(f"Query {i+1}: {str(result)}")
            elif isinstance(result, tuple):
                success, response_time, error = result
                if success:
                    successful.append(response_time)
                else:
                    failed.append(response_time)
                    if error:
                        errors.append(f"Query {i+1}: {error}")
            else:
                failed.append(0.0)
                errors.append(f"Query {i+1}: Unknown result type")
        
        # Calculate metrics
        total_queries = len(results)
        successful_queries = len(successful)
        failed_queries = len(failed)
        
        if successful:
            avg_response_time = statistics.mean(successful)
            min_response_time = min(successful)
            max_response_time = max(successful)
            p95_response_time = statistics.quantiles(successful, n=20)[18]
            p99_response_time = statistics.quantiles(successful, n=100)[98]
        else:
            avg_response_time = 0.0
            min_response_time = 0.0
            max_response_time = 0.0
            p95_response_time = 0.0
            p99_response_time = 0.0
        
        queries_per_second = total_queries / total_time if total_time > 0 else 0
        
        return AgentLoadTestResult(
            test_name=f"Concurrent Queries ({len(queries)} queries, {concurrency} concurrency)",
            total_queries=total_queries,
            successful_queries=successful_queries,
            failed_queries=failed_queries,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            queries_per_second=queries_per_second,
            errors=errors[:10]
        )
    
    async def sustained_load_test(
        self, 
        queries: List[str], 
        duration_seconds: int = 60,
        queries_per_second: float = 0.5
    ) -> AgentLoadTestResult:
        """Test sustained load over time"""
        print(f"⏱️  Testing sustained load for {duration_seconds}s at {queries_per_second} qps...")
        
        response_times = []
        successful_queries = 0
        failed_queries = 0
        errors = []
        
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        # Calculate interval between queries
        interval = 1.0 / queries_per_second
        query_index = 0
        
        while time.time() < end_time:
            query_start = time.time()
            query = queries[query_index % len(queries)]
            query_index += 1
            
            success, response_time, error = await self.agent.run_query(query)
            
            if success:
                successful_queries += 1
                response_times.append(response_time)
            else:
                failed_queries += 1
                if error:
                    errors.append(error)
            
            # Wait for next query
            elapsed = time.time() - query_start
            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
        total_queries = successful_queries + failed_queries
        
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
        
        actual_qps = total_queries / duration_seconds
        
        return AgentLoadTestResult(
            test_name=f"Sustained Load ({duration_seconds}s at {queries_per_second} qps)",
            total_queries=total_queries,
            successful_queries=successful_queries,
            failed_queries=failed_queries,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            queries_per_second=actual_qps,
            errors=errors[:10]
        )
    
    async def burst_load_test(
        self, 
        queries: List[str], 
        burst_size: int = 10,
        burst_interval: float = 2.0,
        num_bursts: int = 5
    ) -> AgentLoadTestResult:
        """Test burst load patterns"""
        print(f"💥 Testing burst load ({num_bursts} bursts of {burst_size} queries)...")
        
        all_response_times = []
        total_successful = 0
        total_failed = 0
        all_errors = []
        
        for burst_num in range(num_bursts):
            print(f"  Burst {burst_num + 1}/{num_bursts}...")
            
            # Select queries for this burst
            burst_queries = queries[:burst_size] if len(queries) >= burst_size else queries * (burst_size // len(queries) + 1)
            burst_queries = burst_queries[:burst_size]
            
            # Create burst of concurrent queries
            tasks = [
                self.agent.run_query(query) 
                for query in burst_queries
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process burst results
            burst_successful = 0
            burst_failed = 0
            burst_errors = []
            
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    burst_failed += 1
                    all_errors.append(f"Burst {burst_num + 1}, Query {i + 1}: {str(result)}")
                elif isinstance(result, tuple):
                    success, response_time, error = result
                    if success:
                        burst_successful += 1
                        all_response_times.append(response_time)
                    else:
                        burst_failed += 1
                        if error:
                            all_errors.append(f"Burst {burst_num + 1}, Query {i + 1}: {error}")
            
            total_successful += burst_successful
            total_failed += burst_failed
            
            print(f"    Burst {burst_num + 1}: {burst_successful}/{burst_size} successful")
            
            # Wait between bursts
            if burst_num < num_bursts - 1:
                await asyncio.sleep(burst_interval)
        
        total_queries = total_successful + total_failed
        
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
        
        return AgentLoadTestResult(
            test_name=f"Burst Load ({num_bursts} bursts of {burst_size} queries)",
            total_queries=total_queries,
            successful_queries=total_successful,
            failed_queries=total_failed,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            queries_per_second=0.0,  # Not applicable for burst tests
            errors=all_errors[:10]
        )
    
    def print_test_result(self, result: AgentLoadTestResult):
        """Print formatted test result"""
        print(f"\n📊 {result.test_name}")
        print("-" * 50)
        print(f"Total Queries: {result.total_queries}")
        print(f"Successful: {result.successful_queries} ({result.successful_queries/result.total_queries*100:.1f}%)")
        print(f"Failed: {result.failed_queries} ({result.failed_queries/result.total_queries*100:.1f}%)")
        print(f"Average Response Time: {result.avg_response_time:.3f}s")
        print(f"Min Response Time: {result.min_response_time:.3f}s")
        print(f"Max Response Time: {result.max_response_time:.3f}s")
        print(f"95th Percentile: {result.p95_response_time:.3f}s")
        print(f"99th Percentile: {result.p99_response_time:.3f}s")
        if result.queries_per_second > 0:
            print(f"Queries per Second: {result.queries_per_second:.2f}")
        
        if result.errors:
            print(f"\nErrors ({len(result.errors)} shown):")
            for error in result.errors:
                print(f"  - {error}")
    
    async def run_all_load_tests(self) -> bool:
        """Run all agent load tests"""
        print("🚀 Starting Dropshipping Automation Agent Load Tests")
        print("=" * 70)
        
        # Connect and initialize
        if not await self.connect():
            return False
        
        # Test queries
        test_queries = [
            "Automate a complete dropshipping workflow for a new product launch including inventory management, order processing, and customer communication.",
            "Integrate with Shopify and WooCommerce platforms to sync product data, manage inventory levels, and process orders automatically.",
            "Analyze our current dropshipping processes and provide recommendations for improving efficiency, reducing costs, and increasing profit margins.",
            "Handle a scenario where a supplier is out of stock for a popular product and automatically find alternative suppliers or notify customers.",
            "Monitor the performance of our dropshipping automation system and identify bottlenecks or areas for improvement.",
            "Analyze our dropshipping business processes and suggest optimizations for better customer experience and operational efficiency.",
            "Check the current system health status and provide performance recommendations for the Dropshipping Automation server.",
            "Optimize our order fulfillment process to reduce shipping times and improve customer satisfaction.",
            "Set up automated alerts for inventory levels and supplier performance issues.",
            "Create a comprehensive dashboard for monitoring all dropshipping operations and key performance indicators."
        ]
        
        all_results = []
        
        try:
            # Test 1: Concurrent queries
            result1 = await self.concurrent_queries_test(test_queries[:5], 3)
            self.print_test_result(result1)
            all_results.append(result1)
            
            # Test 2: Sustained load
            result2 = await self.sustained_load_test(test_queries, 30, 0.5)
            self.print_test_result(result2)
            all_results.append(result2)
            
            # Test 3: Burst load
            result3 = await self.burst_load_test(test_queries[:3], 5, 1.0, 3)
            self.print_test_result(result3)
            all_results.append(result3)
            
        except Exception as e:
            print(f"❌ Load test failed: {e}")
            return False
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 AGENT LOAD TEST SUMMARY")
        print("=" * 70)
        
        if all_results:
            total_queries = sum(r.total_queries for r in all_results)
            total_successful = sum(r.successful_queries for r in all_results)
            total_failed = sum(r.failed_queries for r in all_results)
            
            success_rate = total_successful / total_queries * 100 if total_queries > 0 else 0
            
            print(f"Total Queries: {total_queries}")
            print(f"Success Rate: {success_rate:.1f}%")
            print(f"Failed Queries: {total_failed}")
            
            # Performance metrics
            all_response_times = []
            for result in all_results:
                if result.successful_queries > 0:
                    # Estimate response times from successful queries
                    estimated_times = [result.avg_response_time] * result.successful_queries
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
                if overall_avg < 2.0:  # 2 seconds
                    print("✅ Excellent performance (sub-2s average)")
                elif overall_avg < 5.0:  # 5 seconds
                    print("✅ Good performance (sub-5s average)")
                elif overall_avg < 10.0:  # 10 seconds
                    print("⚠️  Acceptable performance (sub-10s average)")
                else:
                    print("❌ Poor performance (>10s average)")
            
            # Success rate assessment
            if success_rate >= 95:
                print("✅ Excellent reliability (95%+ success rate)")
            elif success_rate >= 90:
                print("✅ Good reliability (90%+ success rate)")
            elif success_rate >= 80:
                print("⚠️  Acceptable reliability (80%+ success rate)")
            else:
                print("❌ Poor reliability (<80% success rate)")
            
            return success_rate >= 80 and (not all_response_times or overall_avg < 10.0)
        else:
            print("❌ No test results available")
            return False

async def main():
    """Main test function"""
    import os
    api_key = os.getenv("OPENAI_API_KEY", "test-key")
    tester = AgentLoadTester(api_key=api_key)
    success = await tester.run_all_load_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
