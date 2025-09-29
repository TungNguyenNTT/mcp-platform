"""
Tests for Integration Servers MCP Server Core
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from bases.mcp.integration_servers.core import IntegrationServersMCPServer
from components.mcp.integration_servers.models import (
    EcommerceIntegrationRequest,
    PaymentIntegrationRequest,
    ShippingIntegrationRequest,
)


class TestIntegrationServersMCPServer:
    """Test cases for Integration Servers MCP Server."""
    
    @pytest.fixture
    def server(self):
        """Create a test server instance."""
        return IntegrationServersMCPServer()
    
    @pytest.fixture
    def mock_ecommerce_request(self):
        """Create a mock e-commerce integration request."""
        return EcommerceIntegrationRequest(
            platform_name="Shopify",
            api_credentials={
                "api_key": "test_key",
                "api_secret": "test_secret",
                "shop_domain": "test-shop.myshopify.com"
            },
            integration_config={},
            webhook_events=["orders/create", "orders/updated"],
            sync_frequency_minutes=60
        )
    
    @pytest.fixture
    def mock_payment_request(self):
        """Create a mock payment integration request."""
        return PaymentIntegrationRequest(
            platform_name="Stripe",
            api_credentials={
                "secret_key": "sk_test_123",
                "publishable_key": "pk_test_123"
            },
            integration_config={},
            webhook_events=["payment_intent.succeeded"],
            sync_frequency_minutes=30
        )
    
    @pytest.fixture
    def mock_shipping_request(self):
        """Create a mock shipping integration request."""
        return ShippingIntegrationRequest(
            platform_name="FedEx",
            api_credentials={
                "api_key": "test_key",
                "api_secret": "test_secret",
                "account_number": "123456789"
            },
            integration_config={},
            webhook_events=["shipment.created"],
            sync_frequency_minutes=120
        )
    
    @pytest.mark.asyncio
    async def test_integrate_ecommerce_platforms_success(self, server, mock_ecommerce_request):
        """Test successful e-commerce platform integration."""
        with patch.object(server.service, 'integrate_ecommerce_platform') as mock_integrate:
            mock_integrate.return_value = MagicMock(
                model_dump=lambda: {
                    "success": True,
                    "message": "Integration successful",
                    "data": {"platform_id": str(uuid4())}
                }
            )
            
            result = await server.integrate_ecommerce_platforms(
                platform_name="Shopify",
                api_credentials={"api_key": "test", "api_secret": "test"},
                integration_config={},
                webhook_events=["orders/create"],
                sync_frequency_minutes=60
            )
            
            assert result["success"] is True
            assert "platform_id" in result["data"]
            mock_integrate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_integrate_payment_processors_success(self, server, mock_payment_request):
        """Test successful payment processor integration."""
        with patch.object(server.service, 'integrate_payment_processor') as mock_integrate:
            mock_integrate.return_value = MagicMock(
                model_dump=lambda: {
                    "success": True,
                    "message": "Integration successful",
                    "data": {"platform_id": str(uuid4())}
                }
            )
            
            result = await server.integrate_payment_processors(
                processor_name="Stripe",
                api_credentials={"secret_key": "sk_test_123"},
                integration_config={},
                webhook_events=["payment_intent.succeeded"],
                sync_frequency_minutes=30
            )
            
            assert result["success"] is True
            assert "platform_id" in result["data"]
            mock_integrate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_integrate_shipping_providers_success(self, server, mock_shipping_request):
        """Test successful shipping provider integration."""
        with patch.object(server.service, 'integrate_shipping_provider') as mock_integrate:
            mock_integrate.return_value = MagicMock(
                model_dump=lambda: {
                    "success": True,
                    "message": "Integration successful",
                    "data": {"platform_id": str(uuid4())}
                }
            )
            
            result = await server.integrate_shipping_providers(
                provider_name="FedEx",
                api_credentials={"api_key": "test", "api_secret": "test"},
                integration_config={},
                webhook_events=["shipment.created"],
                sync_frequency_minutes=120
            )
            
            assert result["success"] is True
            assert "platform_id" in result["data"]
            mock_integrate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_sync_platform_data_success(self, server):
        """Test successful platform data synchronization."""
        with patch.object(server.service, 'sync_platform_data') as mock_sync:
            mock_sync.return_value = MagicMock(
                model_dump=lambda: {
                    "job_id": str(uuid4()),
                    "status": "running",
                    "progress": 0.0,
                    "records_processed": 0,
                    "records_failed": 0,
                    "errors": []
                }
            )
            
            result = await server.sync_platform_data(
                platform_id=str(uuid4()),
                sync_type="incremental",
                sync_config={},
                force_sync=False,
                record_filters=None
            )
            
            assert "job_id" in result
            assert result["status"] == "running"
            mock_sync.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_manage_integration_webhooks_success(self, server):
        """Test successful webhook management."""
        with patch.object(server.service, 'manage_integration_webhooks') as mock_manage:
            mock_manage.return_value = MagicMock(
                model_dump=lambda: {
                    "success": True,
                    "message": "Webhook created successfully",
                    "data": {"webhook_id": str(uuid4())}
                }
            )
            
            result = await server.manage_integration_webhooks(
                platform_id=str(uuid4()),
                webhook_name="Test Webhook",
                webhook_url="https://example.com/webhook",
                webhook_events=["orders/create"],
                webhook_secret="test_secret",
                is_active=True
            )
            
            assert result["success"] is True
            assert "webhook_id" in result["data"]
            mock_manage.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_query_integration_data_success(self, server):
        """Test successful integration data query."""
        with patch.object(server.service, 'query_integration_data') as mock_query:
            mock_query.return_value = {
                "query": "SELECT * FROM platforms",
                "results": [{"id": "1", "name": "Test Platform"}],
                "row_count": 1,
                "execution_time": 0.05,
                "error": None
            }
            
            result = await server.query_integration_data(
                query="SELECT * FROM platforms",
                platform_id=None,
                platform_type=None,
                limit=100,
                offset=0
            )
            
            assert result["row_count"] == 1
            assert len(result["results"]) == 1
            mock_query.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_integration_config_success(self, server):
        """Test successful integration configuration update."""
        with patch.object(server.service, 'update_integration_config') as mock_update:
            mock_update.return_value = MagicMock(
                model_dump=lambda: {
                    "success": True,
                    "message": "Configuration updated successfully",
                    "data": {"platform_id": str(uuid4()), "config": {"test": "value"}}
                }
            )
            
            result = await server.update_integration_config(
                platform_id=str(uuid4()),
                config={"test": "value"}
            )
            
            assert result["success"] is True
            assert "platform_id" in result["data"]
            mock_update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_sync_integration_metrics_success(self, server):
        """Test successful integration metrics synchronization."""
        with patch.object(server.service, 'sync_integration_metrics') as mock_sync:
            mock_sync.return_value = {
                "success": True,
                "metrics_synced": 150,
                "time_range": {
                    "start": "2024-01-01T00:00:00Z",
                    "end": "2024-01-01T23:59:59Z"
                },
                "aggregation_level": "hourly",
                "timestamp": "2024-01-01T12:00:00Z"
            }
            
            result = await server.sync_integration_metrics(platform_id=None)
            
            assert result["success"] is True
            assert result["metrics_synced"] == 150
            mock_sync.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_integration_analytics_success(self, server):
        """Test successful integration analytics processing."""
        with patch.object(server.service, 'process_integration_analytics') as mock_process:
            mock_process.return_value = MagicMock(
                model_dump=lambda: {
                    "analysis_type": "sync_performance",
                    "platform_id": str(uuid4()),
                    "results": {"analytics": [{"metric": "success_rate", "value": 95.5}]},
                    "insights": ["Performance is good"],
                    "recommendations": ["Continue current practices"],
                    "forecast_data": None
                }
            )
            
            result = await server.process_integration_analytics(
                analysis_type="sync_performance",
                platform_id=str(uuid4()),
                start_date="2024-01-01",
                end_date="2024-01-31",
                analysis_config={},
                include_forecast=False
            )
            
            assert result["analysis_type"] == "sync_performance"
            assert len(result["insights"]) > 0
            mock_process.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, server):
        """Test successful metrics summary retrieval."""
        with patch.object(server.service, 'get_metrics_summary') as mock_metrics:
            mock_metrics.return_value = {
                "system_metrics": {"cpu_usage_percent": 45.2},
                "integration_metrics": {"total_integrations": 15},
                "business_metrics": {"platforms_connected": 5},
                "timestamp": "2024-01-01T12:00:00Z"
            }
            
            result = await server.get_metrics_summary(duration_minutes=60)
            
            assert "system_metrics" in result
            assert "integration_metrics" in result
            assert result["integration_metrics"]["total_integrations"] == 15
            mock_metrics.assert_called_once_with(60)
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, server):
        """Test successful health status retrieval."""
        with patch.object(server.service, 'get_health_status') as mock_health:
            mock_health.return_value = {
                "overall_status": "healthy",
                "timestamp": "2024-01-01T12:00:00Z",
                "components": {
                    "database": {"status": "healthy"},
                    "services": {"ecommerce_integration": "healthy"}
                }
            }
            
            result = await server.get_health_status()
            
            assert result["overall_status"] == "healthy"
            assert "components" in result
            mock_health.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations_success(self, server):
        """Test successful performance recommendations retrieval."""
        result = await server.get_performance_recommendations()
        
        assert "recommendations" in result
        assert "total_recommendations" in result
        assert "high_priority" in result
        assert "medium_priority" in result
        assert "low_priority" in result
        assert isinstance(result["recommendations"], list)
    
    @pytest.mark.asyncio
    async def test_get_system_status_success(self, server):
        """Test successful system status retrieval."""
        with patch.object(server.service, 'get_health_status') as mock_health, \
             patch.object(server.service, 'get_metrics_summary') as mock_metrics:
            
            mock_health.return_value = {"overall_status": "healthy", "components": {}}
            mock_metrics.return_value = {"system_metrics": {}, "integration_metrics": {}}
            
            result = await server.get_system_status()
            
            assert "system_overview" in result
            assert "components" in result
            assert "metrics" in result
            assert result["system_overview"]["name"] == "Integration Servers MCP Server"
    
    @pytest.mark.asyncio
    async def test_integration_error_handling(self, server):
        """Test error handling in integration operations."""
        with patch.object(server.service, 'integrate_ecommerce_platform') as mock_integrate:
            mock_integrate.side_effect = Exception("Integration failed")
            
            with pytest.raises(Exception):
                await server.integrate_ecommerce_platforms(
                    platform_name="Test Platform",
                    api_credentials={"api_key": "test"},
                    integration_config={},
                    webhook_events=[],
                    sync_frequency_minutes=60
                )
    
    def test_server_initialization(self):
        """Test server initialization."""
        server = IntegrationServersMCPServer()
        
        assert server.name == "Integration Servers MCP Server"
        assert server.mcp is not None
        assert server.service is not None
        assert hasattr(server, '_setup_tools')
        assert hasattr(server, '_setup_monitoring_tools')
