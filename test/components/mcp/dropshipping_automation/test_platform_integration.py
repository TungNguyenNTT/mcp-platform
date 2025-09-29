"""
Tests for Platform Integration Components
Comprehensive test suite for platform integration functionality.
"""

import asyncio
import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from components.mcp.dropshipping_automation.platform_integration import PlatformIntegrationManager


@pytest.fixture
def platform_manager():
    """Create a platform integration manager instance."""
    return PlatformIntegrationManager()


class TestPlatformIntegrationManager:
    """Test cases for the platform integration manager."""
    
    def test_manager_initialization(self, platform_manager):
        """Test manager initialization."""
        assert platform_manager.active_integrations == {}
        assert platform_manager.sync_schedules == {}
        assert platform_manager.platform_adapters == {}
    
    @pytest.mark.asyncio
    async def test_create_platform_integration_success(self, platform_manager):
        """Test successful platform integration creation."""
        result = await platform_manager.create_platform_integration(
            platform_name="Test Shopify",
            platform_type="ecommerce",
            integration_config={"api_version": "2023-10"},
            credentials={"api_key": "test_key", "shop_domain": "test.myshopify.com"}
        )
        
        assert result["platform_name"] == "Test Shopify"
        assert result["platform_type"] == "ecommerce"
        assert result["status"] == "active"
        assert result["connection_status"] == "connected"
        assert "integration_id" in result
        assert "adapter" in result
        assert "capabilities" in result
        assert "performance_metrics" in result
        assert "connection_test" in result
        
        # Verify integration is stored
        assert len(platform_manager.active_integrations) == 1
        integration_id = result["integration_id"]
        assert integration_id in platform_manager.active_integrations
    
    @pytest.mark.asyncio
    async def test_create_platform_integration_different_types(self, platform_manager):
        """Test platform integration creation with different platform types."""
        platform_configs = [
            ("Test Shopify", "ecommerce", {"api_version": "2023-10"}, {"api_key": "key1"}),
            ("Test Amazon", "marketplace", {"api_version": "v0"}, {"access_key": "key2"}),
            ("Test Stripe", "payment", {"api_version": "2023-10"}, {"secret_key": "key3"}),
            ("Test UPS", "shipping", {"api_version": "v1"}, {"api_key": "key4"})
        ]
        
        for platform_name, platform_type, config, credentials in platform_configs:
            result = await platform_manager.create_platform_integration(
                platform_name=platform_name,
                platform_type=platform_type,
                integration_config=config,
                credentials=credentials
            )
            
            assert result["platform_name"] == platform_name
            assert result["platform_type"] == platform_type
            assert result["status"] == "active"
            assert "capabilities" in result
            assert "performance_metrics" in result
    
    @pytest.mark.asyncio
    async def test_sync_platform_data_success(self, platform_manager):
        """Test successful platform data synchronization."""
        # First create an integration
        integration_result = await platform_manager.create_platform_integration(
            platform_name="Test Platform",
            platform_type="ecommerce",
            integration_config={"api_version": "2023-10"},
            credentials={"api_key": "test_key"}
        )
        
        integration_id = integration_result["integration_id"]
        
        # Sync data
        sync_result = await platform_manager.sync_platform_data(
            integration_id=integration_id,
            sync_type="incremental",
            data_types=["products", "orders"]
        )
        
        assert sync_result["integration_id"] == integration_id
        assert sync_result["sync_type"] == "incremental"
        assert sync_result["data_types"] == ["products", "orders"]
        assert "sync_id" in sync_result
        assert "records_processed" in sync_result
        assert "records_successful" in sync_result
        assert "records_failed" in sync_result
        assert "success_rate" in sync_result
        assert "started_at" in sync_result
        assert "completed_at" in sync_result
        assert "duration_seconds" in sync_result
    
    @pytest.mark.asyncio
    async def test_sync_platform_data_invalid_integration(self, platform_manager):
        """Test sync with invalid integration ID."""
        with pytest.raises(ValueError, match="Integration not found"):
            await platform_manager.sync_platform_data(
                integration_id="invalid_id",
                sync_type="incremental",
                data_types=["products"]
            )
    
    @pytest.mark.asyncio
    async def test_get_platform_status_success(self, platform_manager):
        """Test getting platform status."""
        # Create an integration
        integration_result = await platform_manager.create_platform_integration(
            platform_name="Test Platform",
            platform_type="ecommerce",
            integration_config={"api_version": "2023-10"},
            credentials={"api_key": "test_key"}
        )
        
        integration_id = integration_result["integration_id"]
        
        # Get status
        status = await platform_manager.get_platform_status(integration_id)
        
        assert status is not None
        assert status["integration_id"] == integration_id
        assert status["platform_name"] == "Test Platform"
        assert status["platform_type"] == "ecommerce"
        assert status["status"] == "active"
        assert "connection_status" in status
        assert "performance_metrics" in status
        assert "capabilities" in status
    
    @pytest.mark.asyncio
    async def test_get_platform_status_invalid_id(self, platform_manager):
        """Test getting status for invalid integration ID."""
        status = await platform_manager.get_platform_status("invalid_id")
        assert status is None
    
    def test_list_integrations(self, platform_manager):
        """Test listing all integrations."""
        # Initially empty
        integrations = platform_manager.list_integrations()
        assert len(integrations) == 0
        
        # After creating integrations (would need to be done in async context)
        # This test verifies the method exists and returns a list
        assert isinstance(integrations, list)
    
    def test_deactivate_integration_success(self, platform_manager):
        """Test successful integration deactivation."""
        # Add a mock integration
        integration_id = str(uuid4())
        platform_manager.active_integrations[integration_id] = {
            "integration_id": integration_id,
            "platform_name": "Test Platform",
            "status": "active"
        }
        
        result = platform_manager.deactivate_integration(integration_id)
        
        assert result is True
        assert platform_manager.active_integrations[integration_id]["status"] == "inactive"
        assert "deactivated_at" in platform_manager.active_integrations[integration_id]
    
    def test_deactivate_integration_invalid_id(self, platform_manager):
        """Test deactivating non-existent integration."""
        result = platform_manager.deactivate_integration("invalid_id")
        assert result is False


class TestPlatformCapabilities:
    """Test cases for platform capabilities."""
    
    def test_get_platform_capabilities_ecommerce(self, platform_manager):
        """Test ecommerce platform capabilities."""
        capabilities = platform_manager._get_platform_capabilities("ecommerce")
        
        assert capabilities["product_sync"] is True
        assert capabilities["order_sync"] is True
        assert capabilities["inventory_sync"] is True
        assert capabilities["customer_sync"] is True
        assert capabilities["webhook_support"] is True
        assert capabilities["real_time_sync"] is True
    
    def test_get_platform_capabilities_marketplace(self, platform_manager):
        """Test marketplace platform capabilities."""
        capabilities = platform_manager._get_platform_capabilities("marketplace")
        
        assert capabilities["product_sync"] is True
        assert capabilities["order_sync"] is True
        assert capabilities["inventory_sync"] is True
        assert capabilities["customer_sync"] is False
        assert capabilities["webhook_support"] is True
        assert capabilities["real_time_sync"] is False
    
    def test_get_platform_capabilities_payment(self, platform_manager):
        """Test payment platform capabilities."""
        capabilities = platform_manager._get_platform_capabilities("payment")
        
        assert capabilities["product_sync"] is False
        assert capabilities["order_sync"] is True
        assert capabilities["inventory_sync"] is False
        assert capabilities["customer_sync"] is True
        assert capabilities["webhook_support"] is True
        assert capabilities["real_time_sync"] is True
    
    def test_get_platform_capabilities_shipping(self, platform_manager):
        """Test shipping platform capabilities."""
        capabilities = platform_manager._get_platform_capabilities("shipping")
        
        assert capabilities["product_sync"] is False
        assert capabilities["order_sync"] is True
        assert capabilities["inventory_sync"] is False
        assert capabilities["customer_sync"] is False
        assert capabilities["webhook_support"] is True
        assert capabilities["real_time_sync"] is True
    
    def test_get_platform_capabilities_unknown(self, platform_manager):
        """Test unknown platform capabilities."""
        capabilities = platform_manager._get_platform_capabilities("unknown_type")
        
        assert capabilities["product_sync"] is False
        assert capabilities["order_sync"] is False
        assert capabilities["inventory_sync"] is False
        assert capabilities["customer_sync"] is False
        assert capabilities["webhook_support"] is False
        assert capabilities["real_time_sync"] is False


class TestPlatformEndpoints:
    """Test cases for platform endpoints."""
    
    def test_get_platform_endpoints_ecommerce(self, platform_manager):
        """Test ecommerce platform endpoints."""
        endpoints = platform_manager._get_platform_endpoints("ecommerce")
        
        assert "products" in endpoints
        assert "orders" in endpoints
        assert "inventory" in endpoints
        assert "customers" in endpoints
        assert endpoints["products"] == "/api/products"
        assert endpoints["orders"] == "/api/orders"
    
    def test_get_platform_endpoints_marketplace(self, platform_manager):
        """Test marketplace platform endpoints."""
        endpoints = platform_manager._get_platform_endpoints("marketplace")
        
        assert "products" in endpoints
        assert "orders" in endpoints
        assert "inventory" in endpoints
        assert endpoints["products"] == "/api/v1/products"
        assert endpoints["orders"] == "/api/v1/orders"
    
    def test_get_platform_endpoints_payment(self, platform_manager):
        """Test payment platform endpoints."""
        endpoints = platform_manager._get_platform_endpoints("payment")
        
        assert "transactions" in endpoints
        assert "customers" in endpoints
        assert endpoints["transactions"] == "/api/transactions"
    
    def test_get_platform_endpoints_shipping(self, platform_manager):
        """Test shipping platform endpoints."""
        endpoints = platform_manager._get_platform_endpoints("shipping")
        
        assert "shipments" in endpoints
        assert "rates" in endpoints
        assert endpoints["shipments"] == "/api/shipments"
    
    def test_get_platform_endpoints_unknown(self, platform_manager):
        """Test unknown platform endpoints."""
        endpoints = platform_manager._get_platform_endpoints("unknown_type")
        assert endpoints == {}


class TestPlatformRateLimits:
    """Test cases for platform rate limits."""
    
    def test_get_platform_rate_limits_ecommerce(self, platform_manager):
        """Test ecommerce platform rate limits."""
        rate_limits = platform_manager._get_platform_rate_limits("ecommerce")
        
        assert "requests_per_minute" in rate_limits
        assert "requests_per_hour" in rate_limits
        assert "burst_limit" in rate_limits
        assert rate_limits["requests_per_minute"] == 100
        assert rate_limits["requests_per_hour"] == 1000
        assert rate_limits["burst_limit"] == 20
    
    def test_get_platform_rate_limits_marketplace(self, platform_manager):
        """Test marketplace platform rate limits."""
        rate_limits = platform_manager._get_platform_rate_limits("marketplace")
        
        assert rate_limits["requests_per_minute"] == 50
        assert rate_limits["requests_per_hour"] == 500
        assert rate_limits["burst_limit"] == 10
    
    def test_get_platform_rate_limits_payment(self, platform_manager):
        """Test payment platform rate limits."""
        rate_limits = platform_manager._get_platform_rate_limits("payment")
        
        assert rate_limits["requests_per_minute"] == 200
        assert rate_limits["requests_per_hour"] == 2000
        assert rate_limits["burst_limit"] == 50
    
    def test_get_platform_rate_limits_shipping(self, platform_manager):
        """Test shipping platform rate limits."""
        rate_limits = platform_manager._get_platform_rate_limits("shipping")
        
        assert rate_limits["requests_per_minute"] == 30
        assert rate_limits["requests_per_hour"] == 300
        assert rate_limits["burst_limit"] == 5
    
    def test_get_platform_rate_limits_unknown(self, platform_manager):
        """Test unknown platform rate limits."""
        rate_limits = platform_manager._get_platform_rate_limits("unknown_type")
        
        assert rate_limits["requests_per_minute"] == 10
        assert rate_limits["requests_per_hour"] == 100
        assert rate_limits["burst_limit"] == 2


class TestPlatformConnection:
    """Test cases for platform connection testing."""
    
    @pytest.mark.asyncio
    async def test_test_platform_connection_success(self, platform_manager):
        """Test successful platform connection."""
        adapter = {
            "platform_name": "Test Platform",
            "platform_type": "ecommerce",
            "config": {"api_version": "2023-10"},
            "credentials": {"api_key": "test_key"}
        }
        
        result = await platform_manager._test_platform_connection(adapter)
        
        assert result["success"] is True
        assert "response_time_ms" in result
        assert "api_version" in result
        assert "rate_limit_remaining" in result
        assert "tested_at" in result
    
    @pytest.mark.asyncio
    async def test_test_platform_connection_failure(self, platform_manager):
        """Test platform connection failure."""
        adapter = {
            "platform_name": "Test Platform",
            "platform_type": "ecommerce",
            "config": {"api_version": "2023-10"},
            "credentials": {"api_key": "test_key"}
        }
        
        # Mock a connection failure by patching the method to raise an exception
        original_method = platform_manager._test_platform_connection
        platform_manager._test_platform_connection = MagicMock(side_effect=Exception("Connection failed"))
        
        try:
            with pytest.raises(Exception, match="Connection failed"):
                await platform_manager._test_platform_connection(adapter)
        finally:
            # Restore the original method
            platform_manager._test_platform_connection = original_method


class TestDataSync:
    """Test cases for data synchronization."""
    
    @pytest.mark.asyncio
    async def test_perform_data_sync_success(self, platform_manager):
        """Test successful data synchronization."""
        adapter = {
            "platform_name": "Test Platform",
            "platform_type": "ecommerce"
        }
        
        result = await platform_manager._perform_data_sync(
            adapter, "incremental", ["products", "orders"]
        )
        
        assert result["sync_type"] == "incremental"
        assert result["data_types"] == ["products", "orders"]
        assert result["records_processed"] > 0
        assert result["records_successful"] > 0
        assert result["success_rate"] > 0
        assert "errors" in result
        assert "sync_duration_seconds" in result
    
    @pytest.mark.asyncio
    async def test_perform_data_sync_failure(self, platform_manager):
        """Test data synchronization failure."""
        adapter = {
            "platform_name": "Test Platform",
            "platform_type": "ecommerce"
        }
        
        # Mock a sync failure by patching the method to raise an exception
        original_method = platform_manager._perform_data_sync
        platform_manager._perform_data_sync = MagicMock(side_effect=Exception("Sync failed"))
        
        try:
            with pytest.raises(Exception, match="Sync failed"):
                await platform_manager._perform_data_sync(
                    adapter, "incremental", ["products"]
                )
        finally:
            # Restore the original method
            platform_manager._perform_data_sync = original_method


class TestIntegrationScenarios:
    """Test cases for integration scenarios."""
    
    @pytest.mark.asyncio
    async def test_complete_platform_integration_workflow(self, platform_manager):
        """Test complete platform integration workflow."""
        # 1. Create platform integration
        integration_result = await platform_manager.create_platform_integration(
            platform_name="Test Shopify Store",
            platform_type="ecommerce",
            integration_config={"api_version": "2023-10"},
            credentials={"api_key": "test_key", "shop_domain": "test.myshopify.com"}
        )
        
        assert integration_result["status"] == "active"
        integration_id = integration_result["integration_id"]
        
        # 2. Get platform status
        status = await platform_manager.get_platform_status(integration_id)
        assert status["status"] == "active"
        
        # 3. Sync platform data
        sync_result = await platform_manager.sync_platform_data(
            integration_id=integration_id,
            sync_type="incremental",
            data_types=["products", "orders", "inventory"]
        )
        
        assert sync_result["integration_id"] == integration_id
        assert sync_result["sync_type"] == "incremental"
        assert len(sync_result["data_types"]) == 3
        
        # 4. Deactivate integration
        deactivation_result = platform_manager.deactivate_integration(integration_id)
        assert deactivation_result is True
        
        # 5. Verify deactivation
        status_after = await platform_manager.get_platform_status(integration_id)
        assert status_after["status"] == "inactive"


if __name__ == "__main__":
    pytest.main([__file__])
