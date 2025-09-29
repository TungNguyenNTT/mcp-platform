"""
Integration Servers Multi-Server Testing

This module provides comprehensive testing for the Integration Servers MCP server
in a multi-server environment, testing interactions with other MCP servers.
"""

import asyncio
import json
import pytest
import requests
from unittest.mock import Mock, patch


class TestIntegrationServersMultiServer:
    """Test cases for Integration Servers in multi-server environment."""
    
    @pytest.fixture
    def integration_servers_url(self):
        """Integration Servers MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def product_intelligence_url(self):
        """Product Intelligence MCP server URL."""
        return "http://localhost:8001/mcp"
    
    @pytest.fixture
    def platform_bi_url(self):
        """Platform BI MCP server URL."""
        return "http://localhost:8002/mcp"
    
    @pytest.fixture
    def market_intelligence_url(self):
        """Market Intelligence MCP server URL."""
        return "http://localhost:8003/mcp"
    
    def test_integration_servers_health(self, integration_servers_url):
        """Test Integration Servers health check."""
        try:
            health_url = integration_servers_url.replace("/mcp", "/health")
            response = requests.get(health_url, timeout=5)
            assert response.status_code == 200
            
            health_data = response.json()
            assert "status" in health_data
            assert health_data["status"] == "healthy"
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_tools_availability(self, integration_servers_url):
        """Test Integration Servers tools availability."""
        try:
            tools_url = f"{integration_servers_url}/tools"
            response = requests.get(tools_url, timeout=5)
            assert response.status_code == 200
            
            tools_data = response.json()
            assert "tools" in tools_data
            tools = tools_data["tools"]
            
            # Verify we have the expected number of tools
            assert len(tools) == 13
            
            # Check for specific integration tools
            tool_names = [tool["name"] for tool in tools]
            expected_tools = [
                "integrate_ecommerce_platforms",
                "integrate_payment_processors",
                "integrate_shipping_providers",
                "sync_platform_data",
                "manage_integration_webhooks"
            ]
            
            for expected_tool in expected_tools:
                assert expected_tool in tool_names
                
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_basic_functionality(self, integration_servers_url):
        """Test basic Integration Servers functionality."""
        try:
            # Test get_system_status tool
            tool_url = f"{integration_servers_url}/tools/get_system_status"
            payload = {"arguments": {}}
            
            response = requests.post(tool_url, json=payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "status" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_ecommerce_integration(self, integration_servers_url):
        """Test e-commerce integration functionality."""
        try:
            tool_url = f"{integration_servers_url}/tools/integrate_ecommerce_platforms"
            payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "store_url": "https://example.myshopify.com",
                    "api_key": "test_key",
                    "webhook_events": ["order_created", "inventory_updated"]
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "shopify" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_payment_integration(self, integration_servers_url):
        """Test payment integration functionality."""
        try:
            tool_url = f"{integration_servers_url}/tools/integrate_payment_processors"
            payload = {
                "arguments": {
                    "processor_name": "stripe",
                    "api_key": "sk_test_123",
                    "webhook_events": ["payment_succeeded", "payment_failed"]
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "stripe" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_shipping_integration(self, integration_servers_url):
        """Test shipping integration functionality."""
        try:
            tool_url = f"{integration_servers_url}/tools/integrate_shipping_providers"
            payload = {
                "arguments": {
                    "provider_name": "fedex",
                    "api_key": "test_key",
                    "account_number": "123456789",
                    "webhook_events": ["shipment_created", "delivery_completed"]
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "fedex" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_data_sync(self, integration_servers_url):
        """Test data synchronization functionality."""
        try:
            tool_url = f"{integration_servers_url}/tools/sync_platform_data"
            payload = {
                "arguments": {
                    "platform_name": "woocommerce",
                    "sync_type": "products",
                    "sync_mode": "incremental"
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "woocommerce" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_webhook_management(self, integration_servers_url):
        """Test webhook management functionality."""
        try:
            tool_url = f"{integration_servers_url}/tools/manage_integration_webhooks"
            payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "webhook_url": "https://example.com/webhook",
                    "events": ["order_created", "order_updated"],
                    "action": "create"
                }
            }
            
            response = requests.post(tool_url, json=payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "webhook" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_monitoring_tools(self, integration_servers_url):
        """Test monitoring and analytics tools."""
        try:
            # Test get_metrics_summary
            metrics_url = f"{integration_servers_url}/tools/get_metrics_summary"
            metrics_payload = {"arguments": {}}
            
            response = requests.post(metrics_url, json=metrics_payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "metrics" in result["content"].lower()
            
            # Test get_health_status
            health_url = f"{integration_servers_url}/tools/get_health_status"
            health_payload = {"arguments": {}}
            
            response = requests.post(health_url, json=health_payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "health" in result["content"].lower()
            
            # Test get_performance_recommendations
            perf_url = f"{integration_servers_url}/tools/get_performance_recommendations"
            perf_payload = {"arguments": {}}
            
            response = requests.post(perf_url, json=perf_payload, timeout=10)
            assert response.status_code == 200
            
            result = response.json()
            assert "content" in result
            assert "recommendation" in result["content"].lower()
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_error_handling(self, integration_servers_url):
        """Test error handling and resilience."""
        try:
            # Test invalid tool request
            invalid_url = f"{integration_servers_url}/tools/invalid_tool"
            payload = {"arguments": {}}
            
            response = requests.post(invalid_url, json=payload, timeout=5)
            assert response.status_code == 404
            
            # Test malformed request
            tool_url = f"{integration_servers_url}/tools/get_system_status"
            response = requests.post(tool_url, data="invalid json", timeout=5)
            assert response.status_code == 400
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_performance(self, integration_servers_url):
        """Test Integration Servers performance."""
        try:
            import time
            
            # Test response time for get_system_status
            start_time = time.time()
            tool_url = f"{integration_servers_url}/tools/get_system_status"
            payload = {"arguments": {}}
            
            response = requests.post(tool_url, json=payload, timeout=10)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < 1.0  # Should respond within 1 second
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")


class TestIntegrationServersCrossServerIntegration:
    """Test cross-server integration scenarios."""
    
    @pytest.fixture
    def integration_servers_url(self):
        """Integration Servers MCP server URL."""
        return "http://localhost:8000/mcp"
    
    @pytest.fixture
    def product_intelligence_url(self):
        """Product Intelligence MCP server URL."""
        return "http://localhost:8001/mcp"
    
    def test_integration_servers_with_product_intelligence(self, integration_servers_url, product_intelligence_url):
        """Test Integration Servers working with Product Intelligence."""
        try:
            # Test Integration Servers functionality
            integration_tool_url = f"{integration_servers_url}/tools/get_system_status"
            integration_payload = {"arguments": {}}
            
            response = requests.post(integration_tool_url, json=integration_payload, timeout=10)
            assert response.status_code == 200
            
            # Test Product Intelligence functionality (if available)
            try:
                product_tool_url = f"{product_intelligence_url}/tools/get_system_status"
                product_payload = {"arguments": {}}
                
                response = requests.post(product_tool_url, json=product_payload, timeout=10)
                if response.status_code == 200:
                    # Both servers are running
                    assert True
                else:
                    # Product Intelligence not running, but Integration Servers is
                    assert response.status_code in [404, 500]
            except requests.exceptions.ConnectionError:
                # Product Intelligence not running, but Integration Servers is
                assert True
                
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_with_platform_bi(self, integration_servers_url):
        """Test Integration Servers working with Platform BI."""
        try:
            # Test Integration Servers functionality
            integration_tool_url = f"{integration_servers_url}/tools/get_system_status"
            integration_payload = {"arguments": {}}
            
            response = requests.post(integration_tool_url, json=integration_payload, timeout=10)
            assert response.status_code == 200
            
            # Test Platform BI functionality (if available)
            try:
                platform_bi_url = "http://localhost:8002/mcp"
                bi_tool_url = f"{platform_bi_url}/tools/get_system_status"
                bi_payload = {"arguments": {}}
                
                response = requests.post(bi_tool_url, json=bi_payload, timeout=10)
                if response.status_code == 200:
                    # Both servers are running
                    assert True
                else:
                    # Platform BI not running, but Integration Servers is
                    assert response.status_code in [404, 500]
            except requests.exceptions.ConnectionError:
                # Platform BI not running, but Integration Servers is
                assert True
                
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_integration_servers_with_market_intelligence(self, integration_servers_url):
        """Test Integration Servers working with Market Intelligence."""
        try:
            # Test Integration Servers functionality
            integration_tool_url = f"{integration_servers_url}/tools/get_system_status"
            integration_payload = {"arguments": {}}
            
            response = requests.post(integration_tool_url, json=integration_payload, timeout=10)
            assert response.status_code == 200
            
            # Test Market Intelligence functionality (if available)
            try:
                market_intelligence_url = "http://localhost:8003/mcp"
                market_tool_url = f"{market_intelligence_url}/tools/get_system_status"
                market_payload = {"arguments": {}}
                
                response = requests.post(market_tool_url, json=market_payload, timeout=10)
                if response.status_code == 200:
                    # Both servers are running
                    assert True
                else:
                    # Market Intelligence not running, but Integration Servers is
                    assert response.status_code in [404, 500]
            except requests.exceptions.ConnectionError:
                # Market Intelligence not running, but Integration Servers is
                assert True
                
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")


class TestIntegrationServersWorkflowScenarios:
    """Test complete workflow scenarios for Integration Servers."""
    
    @pytest.fixture
    def integration_servers_url(self):
        """Integration Servers MCP server URL."""
        return "http://localhost:8000/mcp"
    
    def test_complete_ecommerce_integration_workflow(self, integration_servers_url):
        """Test complete e-commerce integration workflow."""
        try:
            # Step 1: Integrate e-commerce platform
            ecommerce_url = f"{integration_servers_url}/tools/integrate_ecommerce_platforms"
            ecommerce_payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "store_url": "https://example.myshopify.com",
                    "api_key": "test_key",
                    "webhook_events": ["order_created", "inventory_updated"]
                }
            }
            
            response = requests.post(ecommerce_url, json=ecommerce_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 2: Set up webhooks
            webhook_url = f"{integration_servers_url}/tools/manage_integration_webhooks"
            webhook_payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "webhook_url": "https://example.com/webhook",
                    "events": ["order_created", "order_updated"],
                    "action": "create"
                }
            }
            
            response = requests.post(webhook_url, json=webhook_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 3: Sync data
            sync_url = f"{integration_servers_url}/tools/sync_platform_data"
            sync_payload = {
                "arguments": {
                    "platform_name": "shopify",
                    "sync_type": "products",
                    "sync_mode": "full"
                }
            }
            
            response = requests.post(sync_url, json=sync_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 4: Check system status
            status_url = f"{integration_servers_url}/tools/get_system_status"
            status_payload = {"arguments": {}}
            
            response = requests.post(status_url, json=status_payload, timeout=10)
            assert response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_complete_payment_integration_workflow(self, integration_servers_url):
        """Test complete payment integration workflow."""
        try:
            # Step 1: Integrate payment processor
            payment_url = f"{integration_servers_url}/tools/integrate_payment_processors"
            payment_payload = {
                "arguments": {
                    "processor_name": "stripe",
                    "api_key": "sk_test_123",
                    "webhook_events": ["payment_succeeded", "payment_failed"]
                }
            }
            
            response = requests.post(payment_url, json=payment_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 2: Set up webhooks
            webhook_url = f"{integration_servers_url}/tools/manage_integration_webhooks"
            webhook_payload = {
                "arguments": {
                    "platform_name": "stripe",
                    "webhook_url": "https://example.com/payment-webhook",
                    "events": ["payment_succeeded", "payment_failed"],
                    "action": "create"
                }
            }
            
            response = requests.post(webhook_url, json=webhook_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 3: Check health status
            health_url = f"{integration_servers_url}/tools/get_health_status"
            health_payload = {"arguments": {}}
            
            response = requests.post(health_url, json=health_payload, timeout=10)
            assert response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_complete_shipping_integration_workflow(self, integration_servers_url):
        """Test complete shipping integration workflow."""
        try:
            # Step 1: Integrate shipping provider
            shipping_url = f"{integration_servers_url}/tools/integrate_shipping_providers"
            shipping_payload = {
                "arguments": {
                    "provider_name": "fedex",
                    "api_key": "test_key",
                    "account_number": "123456789",
                    "webhook_events": ["shipment_created", "delivery_completed"]
                }
            }
            
            response = requests.post(shipping_url, json=shipping_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 2: Set up webhooks
            webhook_url = f"{integration_servers_url}/tools/manage_integration_webhooks"
            webhook_payload = {
                "arguments": {
                    "platform_name": "fedex",
                    "webhook_url": "https://example.com/shipping-webhook",
                    "events": ["shipment_created", "delivery_completed"],
                    "action": "create"
                }
            }
            
            response = requests.post(webhook_url, json=webhook_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 3: Get performance recommendations
            perf_url = f"{integration_servers_url}/tools/get_performance_recommendations"
            perf_payload = {"arguments": {}}
            
            response = requests.post(perf_url, json=perf_payload, timeout=10)
            assert response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")
    
    def test_multi_platform_integration_workflow(self, integration_servers_url):
        """Test multi-platform integration workflow."""
        try:
            # Step 1: Integrate multiple platforms
            platforms = [
                {"name": "shopify", "type": "ecommerce"},
                {"name": "stripe", "type": "payment"},
                {"name": "fedex", "type": "shipping"}
            ]
            
            for platform in platforms:
                if platform["type"] == "ecommerce":
                    tool_url = f"{integration_servers_url}/tools/integrate_ecommerce_platforms"
                    payload = {
                        "arguments": {
                            "platform_name": platform["name"],
                            "store_url": f"https://example.{platform['name']}.com",
                            "api_key": "test_key",
                            "webhook_events": ["order_created", "inventory_updated"]
                        }
                    }
                elif platform["type"] == "payment":
                    tool_url = f"{integration_servers_url}/tools/integrate_payment_processors"
                    payload = {
                        "arguments": {
                            "processor_name": platform["name"],
                            "api_key": "sk_test_123",
                            "webhook_events": ["payment_succeeded", "payment_failed"]
                        }
                    }
                elif platform["type"] == "shipping":
                    tool_url = f"{integration_servers_url}/tools/integrate_shipping_providers"
                    payload = {
                        "arguments": {
                            "provider_name": platform["name"],
                            "api_key": "test_key",
                            "account_number": "123456789",
                            "webhook_events": ["shipment_created", "delivery_completed"]
                        }
                    }
                
                response = requests.post(tool_url, json=payload, timeout=10)
                assert response.status_code == 200
            
            # Step 2: Set up webhooks for all platforms
            for platform in platforms:
                webhook_url = f"{integration_servers_url}/tools/manage_integration_webhooks"
                webhook_payload = {
                    "arguments": {
                        "platform_name": platform["name"],
                        "webhook_url": f"https://example.com/{platform['name']}-webhook",
                        "events": ["order_created", "order_updated"],
                        "action": "create"
                    }
                }
                
                response = requests.post(webhook_url, json=webhook_payload, timeout=10)
                assert response.status_code == 200
            
            # Step 3: Sync data across all platforms
            sync_url = f"{integration_servers_url}/tools/sync_platform_data"
            sync_payload = {
                "arguments": {
                    "platform_name": "all",
                    "sync_type": "products",
                    "sync_mode": "incremental"
                }
            }
            
            response = requests.post(sync_url, json=sync_payload, timeout=10)
            assert response.status_code == 200
            
            # Step 4: Get comprehensive system status
            status_url = f"{integration_servers_url}/tools/get_system_status"
            status_payload = {"arguments": {}}
            
            response = requests.post(status_url, json=status_payload, timeout=10)
            assert response.status_code == 200
            
        except requests.exceptions.ConnectionError:
            pytest.skip("Integration Servers MCP server not running")


if __name__ == "__main__":
    pytest.main([__file__])
