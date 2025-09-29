"""
Integration Servers LangGraph Agent Load Testing

This module provides comprehensive load testing for the Integration Servers LangGraph agent,
testing performance under various load conditions.
"""

import asyncio
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any
import pytest
from unittest.mock import Mock, patch

from components.mcp.integration_servers_langgraph.core import IntegrationServersAgent


class IntegrationServersAgentLoadTester:
    """Load tester for Integration Servers LangGraph agent."""
    
    def __init__(self, openai_api_key: str = "test-key"):
        """Initialize the load tester."""
        self.openai_api_key = openai_api_key
        self.results = []
    
    def create_agent(self) -> IntegrationServersAgent:
        """Create a new agent instance."""
        return IntegrationServersAgent(
            openai_api_key=self.openai_api_key,
            mcp_servers={"integration_servers": "http://localhost:8000/mcp"}
        )
    
    def test_single_agent_request(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Test a single agent request."""
        start_time = time.time()
        
        try:
            agent = self.create_agent()
            
            # Mock the graph to avoid actual LLM calls
            with patch.object(agent, 'graph') as mock_graph:
                # Mock successful response
                mock_response = Mock()
                mock_response.content = f"Integration setup completed for: {message}"
                mock_graph.ainvoke.return_value = {
                    "messages": [mock_response],
                    "current_task": "integration",
                    "integration_context": context or {},
                    "error_count": 0
                }
                
                result = agent.run(message, context)
                end_time = time.time()
                
                return {
                    "message": message,
                    "response": result,
                    "response_time": end_time - start_time,
                    "success": True,
                    "error": None
                }
                
        except Exception as e:
            end_time = time.time()
            return {
                "message": message,
                "response": None,
                "response_time": end_time - start_time,
                "success": False,
                "error": str(e)
            }
    
    def test_concurrent_agent_requests(self, messages: List[str], contexts: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Test concurrent agent requests."""
        if contexts is None:
            contexts = [{}] * len(messages)
        
        results = []
        
        with ThreadPoolExecutor(max_workers=min(len(messages), 20)) as executor:
            futures = [
                executor.submit(self.test_single_agent_request, message, context)
                for message, context in zip(messages, contexts)
            ]
            
            for future in as_completed(futures):
                results.append(future.result())
        
        return results
    
    def test_mixed_workload(self, num_requests: int) -> List[Dict[str, Any]]:
        """Test mixed workload with different types of requests."""
        messages = [
            "Integrate Shopify with our system and configure webhooks for order updates.",
            "Set up Stripe payment processing with webhook handling for payment events.",
            "Configure FedEx shipping integration with real-time tracking capabilities.",
            "Sync product data from WooCommerce to our central database.",
            "Create webhooks for order status updates across all integrated platforms.",
            "Check the current system health status and provide performance recommendations."
        ]
        
        contexts = [
            {"platform": "shopify", "type": "ecommerce"},
            {"platform": "stripe", "type": "payment"},
            {"platform": "fedex", "type": "shipping"},
            {"platform": "woocommerce", "type": "ecommerce"},
            {"platform": "all", "type": "webhook"},
            {"platform": "system", "type": "monitoring"}
        ]
        
        # Repeat messages and contexts to reach num_requests
        extended_messages = []
        extended_contexts = []
        
        for i in range(num_requests):
            extended_messages.append(messages[i % len(messages)])
            extended_contexts.append(contexts[i % len(contexts)])
        
        return self.test_concurrent_agent_requests(extended_messages, extended_contexts)
    
    def test_ecommerce_integration_workload(self, num_requests: int) -> List[Dict[str, Any]]:
        """Test e-commerce integration workload."""
        messages = [
            "Integrate Shopify with our system and configure webhooks for order updates, inventory changes, and customer data synchronization.",
            "Set up WooCommerce integration for our WordPress store with product synchronization and order management.",
            "Configure Magento integration with real-time inventory updates and customer data sync.",
            "Set up BigCommerce integration with webhook handling for order and inventory events.",
            "Integrate PrestaShop with our system and configure automated data synchronization."
        ]
        
        contexts = [
            {"platform": "shopify", "type": "ecommerce", "store_url": "https://example.myshopify.com"},
            {"platform": "woocommerce", "type": "ecommerce", "store_url": "https://example.com"},
            {"platform": "magento", "type": "ecommerce", "store_url": "https://example.com/magento"},
            {"platform": "bigcommerce", "type": "ecommerce", "store_url": "https://example.mybigcommerce.com"},
            {"platform": "prestashop", "type": "ecommerce", "store_url": "https://example.com/prestashop"}
        ]
        
        # Repeat messages and contexts to reach num_requests
        extended_messages = []
        extended_contexts = []
        
        for i in range(num_requests):
            extended_messages.append(messages[i % len(messages)])
            extended_contexts.append(contexts[i % len(contexts)])
        
        return self.test_concurrent_agent_requests(extended_messages, extended_contexts)
    
    def test_payment_integration_workload(self, num_requests: int) -> List[Dict[str, Any]]:
        """Test payment integration workload."""
        messages = [
            "Set up Stripe payment processing with webhook handling for payment events, refunds, and subscription management.",
            "Configure PayPal payment processing including Express Checkout and webhook handling.",
            "Integrate Square payment processing with real-time payment notifications and refund handling.",
            "Set up Authorize.Net payment processing with webhook events and transaction management.",
            "Configure Braintree payment processing with subscription management and webhook handling."
        ]
        
        contexts = [
            {"platform": "stripe", "type": "payment", "api_key": "sk_test_123"},
            {"platform": "paypal", "type": "payment", "client_id": "test_client_id"},
            {"platform": "square", "type": "payment", "application_id": "test_app_id"},
            {"platform": "authorize_net", "type": "payment", "api_login_id": "test_login_id"},
            {"platform": "braintree", "type": "payment", "merchant_id": "test_merchant_id"}
        ]
        
        # Repeat messages and contexts to reach num_requests
        extended_messages = []
        extended_contexts = []
        
        for i in range(num_requests):
            extended_messages.append(messages[i % len(messages)])
            extended_contexts.append(contexts[i % len(contexts)])
        
        return self.test_concurrent_agent_requests(extended_messages, extended_contexts)
    
    def test_shipping_integration_workload(self, num_requests: int) -> List[Dict[str, Any]]:
        """Test shipping integration workload."""
        messages = [
            "Configure FedEx shipping integration with real-time rate calculation, label generation, and tracking capabilities.",
            "Set up UPS shipping integration with rate shopping, label printing, and tracking capabilities.",
            "Integrate DHL shipping with real-time tracking and delivery notifications.",
            "Configure USPS shipping integration with rate calculation and label generation.",
            "Set up Canada Post shipping integration with tracking and delivery confirmation."
        ]
        
        contexts = [
            {"platform": "fedex", "type": "shipping", "account_number": "123456789"},
            {"platform": "ups", "type": "shipping", "account_number": "987654321"},
            {"platform": "dhl", "type": "shipping", "account_number": "456789123"},
            {"platform": "usps", "type": "shipping", "account_number": "789123456"},
            {"platform": "canada_post", "type": "shipping", "account_number": "321654987"}
        ]
        
        # Repeat messages and contexts to reach num_requests
        extended_messages = []
        extended_contexts = []
        
        for i in range(num_requests):
            extended_messages.append(messages[i % len(messages)])
            extended_contexts.append(contexts[i % len(contexts)])
        
        return self.test_concurrent_agent_requests(extended_messages, extended_contexts)
    
    def analyze_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze test results and generate performance metrics."""
        if not results:
            return {}
        
        response_times = [r["response_time"] for r in results if r["success"]]
        success_count = sum(1 for r in results if r["success"])
        error_count = len(results) - success_count
        
        analysis = {
            "total_requests": len(results),
            "successful_requests": success_count,
            "failed_requests": error_count,
            "success_rate": success_count / len(results) if results else 0,
            "error_rate": error_count / len(results) if results else 0
        }
        
        if response_times:
            analysis.update({
                "response_time_stats": {
                    "min": min(response_times),
                    "max": max(response_times),
                    "mean": statistics.mean(response_times),
                    "median": statistics.median(response_times),
                    "p95": self._percentile(response_times, 95),
                    "p99": self._percentile(response_times, 99)
                }
            })
        
        # Group by message type
        message_stats = {}
        for result in results:
            message = result["message"]
            message_type = self._categorize_message(message)
            
            if message_type not in message_stats:
                message_stats[message_type] = {"total": 0, "success": 0, "response_times": []}
            
            message_stats[message_type]["total"] += 1
            if result["success"]:
                message_stats[message_type]["success"] += 1
                message_stats[message_type]["response_times"].append(result["response_time"])
        
        # Calculate per-message-type statistics
        for message_type, stats in message_stats.items():
            if stats["response_times"]:
                stats["avg_response_time"] = statistics.mean(stats["response_times"])
                stats["success_rate"] = stats["success"] / stats["total"]
            else:
                stats["avg_response_time"] = 0
                stats["success_rate"] = 0
        
        analysis["message_type_stats"] = message_stats
        
        return analysis
    
    def _categorize_message(self, message: str) -> str:
        """Categorize message by type."""
        message_lower = message.lower()
        
        if "shopify" in message_lower or "woocommerce" in message_lower or "magento" in message_lower:
            return "ecommerce_integration"
        elif "stripe" in message_lower or "paypal" in message_lower or "square" in message_lower:
            return "payment_integration"
        elif "fedex" in message_lower or "ups" in message_lower or "dhl" in message_lower:
            return "shipping_integration"
        elif "sync" in message_lower or "synchronization" in message_lower:
            return "data_sync"
        elif "webhook" in message_lower:
            return "webhook_management"
        elif "health" in message_lower or "status" in message_lower or "monitor" in message_lower:
            return "monitoring"
        else:
            return "general"
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile of data."""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def print_analysis(self, analysis: Dict[str, Any]):
        """Print analysis results in a readable format."""
        print("\n" + "="*60)
        print("INTEGRATION SERVERS LANGGRAPH AGENT LOAD TEST RESULTS")
        print("="*60)
        
        print(f"Total Requests: {analysis['total_requests']}")
        print(f"Successful Requests: {analysis['successful_requests']}")
        print(f"Failed Requests: {analysis['failed_requests']}")
        print(f"Success Rate: {analysis['success_rate']:.2%}")
        print(f"Error Rate: {analysis['error_rate']:.2%}")
        
        if "response_time_stats" in analysis:
            stats = analysis["response_time_stats"]
            print(f"\nResponse Time Statistics (seconds):")
            print(f"  Min: {stats['min']:.3f}")
            print(f"  Max: {stats['max']:.3f}")
            print(f"  Mean: {stats['mean']:.3f}")
            print(f"  Median: {stats['median']:.3f}")
            print(f"  95th Percentile: {stats['p95']:.3f}")
            print(f"  99th Percentile: {stats['p99']:.3f}")
        
        if "message_type_stats" in analysis:
            print(f"\nPer-Message-Type Statistics:")
            for message_type, stats in analysis["message_type_stats"].items():
                print(f"  {message_type}:")
                print(f"    Total: {stats['total']}")
                print(f"    Success Rate: {stats['success_rate']:.2%}")
                print(f"    Avg Response Time: {stats['avg_response_time']:.3f}s")
        
        print("="*60)


class TestIntegrationServersAgentLoadTesting:
    """Test cases for Integration Servers agent load testing."""
    
    @pytest.fixture
    def load_tester(self):
        """Create a load tester instance."""
        return IntegrationServersAgentLoadTester()
    
    def test_single_agent_request_performance(self, load_tester):
        """Test single agent request performance."""
        result = load_tester.test_single_agent_request("Integrate Shopify with our system")
        assert result["success"]
        assert result["response_time"] < 2.0  # Should respond within 2 seconds
    
    def test_light_load(self, load_tester):
        """Test light load (10 concurrent requests)."""
        messages = ["Integrate Shopify with our system"] * 10
        results = load_tester.test_concurrent_agent_requests(messages)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.95  # 95% success rate
        assert analysis["response_time_stats"]["p95"] < 3.0  # 95% under 3 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_medium_load(self, load_tester):
        """Test medium load (50 concurrent requests)."""
        messages = ["Integrate Shopify with our system"] * 50
        results = load_tester.test_concurrent_agent_requests(messages)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.90  # 90% success rate
        assert analysis["response_time_stats"]["p95"] < 5.0  # 95% under 5 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_heavy_load(self, load_tester):
        """Test heavy load (100 concurrent requests)."""
        messages = ["Integrate Shopify with our system"] * 100
        results = load_tester.test_concurrent_agent_requests(messages)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.80  # 80% success rate
        assert analysis["response_time_stats"]["p95"] < 10.0  # 95% under 10 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_mixed_workload_light(self, load_tester):
        """Test mixed workload with light load."""
        results = load_tester.test_mixed_workload(20)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.90  # 90% success rate
        assert analysis["response_time_stats"]["p95"] < 4.0  # 95% under 4 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_mixed_workload_medium(self, load_tester):
        """Test mixed workload with medium load."""
        results = load_tester.test_mixed_workload(100)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.85  # 85% success rate
        assert analysis["response_time_stats"]["p95"] < 6.0  # 95% under 6 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_ecommerce_integration_workload(self, load_tester):
        """Test e-commerce integration workload."""
        results = load_tester.test_ecommerce_integration_workload(50)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.90  # 90% success rate
        assert analysis["response_time_stats"]["p95"] < 4.0  # 95% under 4 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_payment_integration_workload(self, load_tester):
        """Test payment integration workload."""
        results = load_tester.test_payment_integration_workload(50)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.90  # 90% success rate
        assert analysis["response_time_stats"]["p95"] < 4.0  # 95% under 4 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_shipping_integration_workload(self, load_tester):
        """Test shipping integration workload."""
        results = load_tester.test_shipping_integration_workload(50)
        analysis = load_tester.analyze_results(results)
        
        assert analysis["success_rate"] >= 0.90  # 90% success rate
        assert analysis["response_time_stats"]["p95"] < 4.0  # 95% under 4 seconds
        
        load_tester.print_analysis(analysis)
    
    def test_agent_initialization_performance(self, load_tester):
        """Test agent initialization performance."""
        start_time = time.time()
        agent = load_tester.create_agent()
        end_time = time.time()
        
        initialization_time = end_time - start_time
        assert initialization_time < 1.0  # Should initialize within 1 second
        
        # Test that agent is functional
        result = load_tester.test_single_agent_request("Test message")
        assert result["success"]


def run_agent_load_test():
    """Run a comprehensive agent load test."""
    print("Starting Integration Servers LangGraph Agent Load Test...")
    
    load_tester = IntegrationServersAgentLoadTester()
    
    # Run load tests
    test_scenarios = [
        ("Light Load (10 requests)", lambda: load_tester.test_concurrent_agent_requests(["Integrate Shopify with our system"] * 10)),
        ("Medium Load (50 requests)", lambda: load_tester.test_concurrent_agent_requests(["Integrate Shopify with our system"] * 50)),
        ("Heavy Load (100 requests)", lambda: load_tester.test_concurrent_agent_requests(["Integrate Shopify with our system"] * 100)),
        ("Mixed Workload Light (20 requests)", lambda: load_tester.test_mixed_workload(20)),
        ("Mixed Workload Medium (100 requests)", lambda: load_tester.test_mixed_workload(100)),
        ("E-commerce Integration Workload (50 requests)", lambda: load_tester.test_ecommerce_integration_workload(50)),
        ("Payment Integration Workload (50 requests)", lambda: load_tester.test_payment_integration_workload(50)),
        ("Shipping Integration Workload (50 requests)", lambda: load_tester.test_shipping_integration_workload(50)),
    ]
    
    for scenario_name, test_func in test_scenarios:
        print(f"\n🧪 Running {scenario_name}...")
        try:
            results = test_func()
            analysis = load_tester.analyze_results(results)
            load_tester.print_analysis(analysis)
        except Exception as e:
            print(f"❌ {scenario_name} failed: {e}")
    
    print("\n🎉 Agent load testing completed!")


if __name__ == "__main__":
    run_agent_load_test()
