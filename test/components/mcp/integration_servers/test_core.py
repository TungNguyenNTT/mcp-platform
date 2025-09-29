"""
Tests for Integration Servers Core Service
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from datetime import datetime, timezone

from components.mcp.integration_servers.core import IntegrationServersService
from components.mcp.integration_servers.models import (
    EcommerceIntegrationRequest,
    PaymentIntegrationRequest,
    ShippingIntegrationRequest,
    DataSyncRequest,
    WebhookManagementRequest,
    IntegrationQueryRequest,
    IntegrationMetricsRequest,
    IntegrationAnalyticsRequest,
)


class TestIntegrationServersService:
    """Test cases for Integration Servers Service."""
    
    @pytest.fixture
    def service(self):
        """Create a test service instance."""
        service = IntegrationServersService()
        # Mock the data access objects
        service.integration_data_access = MagicMock()
        service.analytics_data_access = MagicMock()
        service.db_manager = MagicMock()
        return service
    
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
    async def test_integrate_ecommerce_platform_success(self, service, mock_ecommerce_request):
        """Test successful e-commerce platform integration."""
        with patch.object(service.ecommerce_service, 'integrate_ecommerce_platform') as mock_integrate:
            mock_integrate.return_value = MagicMock(
                success=True,
                message="Integration successful",
                data={"platform_id": str(uuid4())}
            )
            
            result = await service.integrate_ecommerce_platform(mock_ecommerce_request)
            
            assert result.success is True
            assert "platform_id" in result.data
            mock_integrate.assert_called_once_with(mock_ecommerce_request)
    
    @pytest.mark.asyncio
    async def test_integrate_payment_processor_success(self, service, mock_payment_request):
        """Test successful payment processor integration."""
        with patch.object(service.payment_service, 'integrate_payment_processor') as mock_integrate:
            mock_integrate.return_value = MagicMock(
                success=True,
                message="Integration successful",
                data={"platform_id": str(uuid4())}
            )
            
            result = await service.integrate_payment_processor(mock_payment_request)
            
            assert result.success is True
            assert "platform_id" in result.data
            mock_integrate.assert_called_once_with(mock_payment_request)
    
    @pytest.mark.asyncio
    async def test_integrate_shipping_provider_success(self, service, mock_shipping_request):
        """Test successful shipping provider integration."""
        with patch.object(service.shipping_service, 'integrate_shipping_provider') as mock_integrate:
            mock_integrate.return_value = MagicMock(
                success=True,
                message="Integration successful",
                data={"platform_id": str(uuid4())}
            )
            
            result = await service.integrate_shipping_provider(mock_shipping_request)
            
            assert result.success is True
            assert "platform_id" in result.data
            mock_integrate.assert_called_once_with(mock_shipping_request)
    
    @pytest.mark.asyncio
    async def test_sync_platform_data_success(self, service):
        """Test successful platform data synchronization."""
        request = DataSyncRequest(
            platform_id=uuid4(),
            sync_type="incremental",
            sync_config={},
            force_sync=False,
            record_filters=None
        )
        
        with patch.object(service.sync_service, 'sync_platform_data') as mock_sync:
            mock_sync.return_value = MagicMock(
                job_id=uuid4(),
                status="running",
                progress=0.0,
                records_processed=0,
                records_failed=0,
                errors=[]
            )
            
            result = await service.sync_platform_data(request)
            
            assert result.job_id is not None
            assert result.status == "running"
            mock_sync.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_manage_integration_webhooks_success(self, service):
        """Test successful webhook management."""
        request = WebhookManagementRequest(
            platform_id=uuid4(),
            webhook_name="Test Webhook",
            webhook_url="https://example.com/webhook",
            webhook_events=["orders/create"],
            webhook_secret="test_secret",
            is_active=True
        )
        
        with patch.object(service.webhook_service, 'create_webhook') as mock_create:
            mock_create.return_value = MagicMock(
                success=True,
                message="Webhook created successfully",
                data={"webhook_id": str(uuid4())}
            )
            
            result = await service.manage_integration_webhooks(request)
            
            assert result.success is True
            assert "webhook_id" in result.data
            mock_create.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_query_integration_data_success(self, service):
        """Test successful integration data query."""
        request = IntegrationQueryRequest(
            platform_id=uuid4(),
            platform_type="ecommerce_platform",
            query="SELECT * FROM platforms",
            limit=100,
            offset=0
        )
        
        with patch.object(service, 'query_integration_data') as mock_query:
            mock_query.return_value = {
                "query": "SELECT * FROM platforms",
                "results": [{"id": "1", "name": "Test Platform"}],
                "row_count": 1,
                "execution_time": 0.05,
                "error": None
            }
            
            result = await service.query_integration_data(request)
            
            assert result["row_count"] == 1
            assert len(result["results"]) == 1
            mock_query.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_update_integration_config_success(self, service):
        """Test successful integration configuration update."""
        platform_id = uuid4()
        config = {"test": "value"}
        
        with patch.object(service.integration_data_access, 'get_integration_platform') as mock_get, \
             patch.object(service.integration_data_access, 'update_integration_platform') as mock_update:
            
            mock_platform = MagicMock()
            mock_platform.integration_config = {}
            mock_platform.updated_at = datetime.now(timezone.utc)
            mock_get.return_value = mock_platform
            mock_update.return_value = MagicMock(
                success=True,
                message="Configuration updated successfully",
                data={"platform_id": str(platform_id), "config": config}
            )
            
            result = await service.update_integration_config(platform_id, config)
            
            assert result.success is True
            assert "platform_id" in result.data
            mock_get.assert_called_once_with(platform_id)
            mock_update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_sync_integration_metrics_success(self, service):
        """Test successful integration metrics synchronization."""
        platform_id = uuid4()
        
        with patch.object(service.analytics_data_access, 'get_integration_metrics') as mock_metrics:
            mock_metrics.return_value = {
                "metrics": [{"platform_id": str(platform_id), "success_rate": 95.5}],
                "time_range": {
                    "start": "2024-01-01T00:00:00Z",
                    "end": "2024-01-01T23:59:59Z"
                },
                "aggregation_level": "hourly"
            }
            
            result = await service.sync_integration_metrics(platform_id)
            
            assert result["success"] is True
            assert "metrics_synced" in result
            mock_metrics.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_integration_analytics_success(self, service):
        """Test successful integration analytics processing."""
        request = IntegrationAnalyticsRequest(
            platform_id=uuid4(),
            analysis_type="sync_performance",
            start_date=datetime.now(timezone.utc),
            end_date=datetime.now(timezone.utc),
            analysis_config={},
            include_forecast=False
        )
        
        with patch.object(service.analytics_data_access, 'get_sync_analytics') as mock_analytics:
            mock_analytics.return_value = {
                "analytics": [{"platform_name": "Test Platform", "success_rate": 95.5}]
            }
            
            result = await service.process_integration_analytics(request)
            
            assert result.analysis_type == "sync_performance"
            assert len(result.insights) > 0
            assert len(result.recommendations) > 0
            mock_analytics.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, service):
        """Test successful health status retrieval."""
        with patch.object(service.db_manager, 'health_check') as mock_health:
            mock_health.return_value = {
                "postgres": {"status": "healthy", "response_time_ms": 25},
                "clickhouse": {"status": "healthy", "response_time_ms": 50}
            }
            
            result = await service.get_health_status()
            
            assert result["overall_status"] == "healthy"
            assert "components" in result
            assert "database" in result["components"]
            mock_health.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, service):
        """Test successful metrics summary retrieval."""
        result = await service.get_metrics_summary(duration_minutes=60)
        
        assert "system_metrics" in result
        assert "integration_metrics" in result
        assert "business_metrics" in result
        assert "timestamp" in result
        assert isinstance(result["system_metrics"], dict)
        assert isinstance(result["integration_metrics"], dict)
    
    @pytest.mark.asyncio
    async def test_generate_analytics_insights(self, service):
        """Test analytics insights generation."""
        analytics = {
            "analytics": [
                {"avg_success_rate": 95.5},
                {"avg_success_rate": 98.0}
            ]
        }
        
        insights = service._generate_analytics_insights(analytics, "sync_performance")
        
        assert isinstance(insights, list)
        assert len(insights) > 0
        assert any("performance" in insight.lower() for insight in insights)
    
    @pytest.mark.asyncio
    async def test_generate_analytics_recommendations(self, service):
        """Test analytics recommendations generation."""
        analytics = {"analytics": []}
        
        recommendations = service._generate_analytics_recommendations(analytics, "sync_performance")
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert any("sync" in rec.lower() for rec in recommendations)
    
    @pytest.mark.asyncio
    async def test_integration_error_handling(self, service, mock_ecommerce_request):
        """Test error handling in integration operations."""
        with patch.object(service.ecommerce_service, 'integrate_ecommerce_platform') as mock_integrate:
            mock_integrate.side_effect = Exception("Integration failed")
            
            result = await service.integrate_ecommerce_platform(mock_ecommerce_request)
            
            assert result.success is False
            assert "Integration failed" in result.message
    
    @pytest.mark.asyncio
    async def test_service_initialization_with_db_manager(self):
        """Test service initialization with database manager."""
        with patch('components.mcp.integration_servers.core.DatabaseManager') as mock_db_manager:
            mock_db_manager.return_value = MagicMock()
            
            service = IntegrationServersService(mock_db_manager.return_value)
            
            assert service.db_manager is not None
            assert service.integration_data_access is not None
            assert service.analytics_data_access is not None
    
    @pytest.mark.asyncio
    async def test_service_initialization_without_db_manager(self):
        """Test service initialization without database manager."""
        service = IntegrationServersService()
        
        assert service.db_manager is None
        assert service.integration_data_access is None
        assert service.analytics_data_access is None
    
    @pytest.mark.asyncio
    async def test_close_service(self, service):
        """Test service cleanup."""
        with patch.object(service.db_manager, 'close') as mock_close:
            await service.close()
            
            if service.db_manager:
                mock_close.assert_called_once()
