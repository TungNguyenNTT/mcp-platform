"""
Test Customer Intelligence Service
Comprehensive tests for the Customer Intelligence service components.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from decimal import Decimal

from components.mcp.customer_intelligence.core import CustomerIntelligenceService
from components.mcp.customer_intelligence.models import (
    CustomerProfile,
    SentimentAnalysis,
    CustomerSegment,
    BehaviorPrediction,
    SupportTicket
)


@pytest.fixture
def mock_db_manager():
    """Mock database manager."""
    return MagicMock()


@pytest.fixture
def mock_cache_manager():
    """Mock cache manager."""
    return MagicMock()


@pytest.fixture
def customer_intelligence_service(mock_db_manager, mock_cache_manager):
    """Customer Intelligence Service instance."""
    return CustomerIntelligenceService(
        db_manager=mock_db_manager,
        cache_manager=mock_cache_manager
    )


@pytest.fixture
def sample_customer_id():
    """Sample customer ID for testing."""
    return str(uuid4())


class TestCustomerIntelligenceService:
    """Test Customer Intelligence Service functionality."""
    
    def test_service_initialization(self, customer_intelligence_service):
        """Test service initialization."""
        assert customer_intelligence_service.db_manager is not None
        assert customer_intelligence_service.cache_manager is not None
        assert customer_intelligence_service.profiling_service is not None
        assert customer_intelligence_service.sentiment_service is not None
        assert customer_intelligence_service.behavior_service is not None
        assert customer_intelligence_service.support_service is not None
        assert customer_intelligence_service.monitoring_service is not None
        assert customer_intelligence_service.resilience_manager is not None
        assert customer_intelligence_service.error_handler is not None
    
    @pytest.mark.asyncio
    async def test_get_customer_360_view(self, customer_intelligence_service, sample_customer_id):
        """Test get customer 360 view."""
        with patch.object(customer_intelligence_service, '_get_customer_basic_info') as mock_basic, \
             patch.object(customer_intelligence_service.profiling_service, 'get_customer_profile') as mock_profile, \
             patch.object(customer_intelligence_service.profiling_service, 'get_customer_segments') as mock_segments, \
             patch.object(customer_intelligence_service.behavior_service, 'get_customer_behavior_patterns') as mock_patterns, \
             patch.object(customer_intelligence_service.sentiment_service, 'get_customer_sentiment') as mock_sentiment, \
             patch.object(customer_intelligence_service.support_service, 'get_customer_support_history') as mock_support, \
             patch.object(customer_intelligence_service, '_get_customer_purchase_history') as mock_purchase, \
             patch.object(customer_intelligence_service, '_get_customer_preferences') as mock_preferences, \
             patch.object(customer_intelligence_service.behavior_service, 'get_customer_predictions') as mock_predictions:
            
            # Setup mocks
            mock_basic.return_value = {"id": sample_customer_id, "email": "test@example.com"}
            mock_profile.return_value = CustomerProfile(
                customer_id=uuid4(),
                persona_type="value_seeker",
                behavior_score=Decimal("0.75")
            )
            mock_segments.return_value = ["high_value"]
            mock_patterns.return_value = []
            mock_sentiment.return_value = SentimentAnalysis(
                customer_id=uuid4(),
                sentiment_score=Decimal("0.75"),
                sentiment_label="positive",
                confidence_score=Decimal("0.85"),
                source="test"
            )
            mock_support.return_value = []
            mock_purchase.return_value = []
            mock_preferences.return_value = {}
            mock_predictions.return_value = {}
            
            # Test the method
            result = await customer_intelligence_service.get_customer_360_view(sample_customer_id)
            
            # Assertions
            assert result["customer_id"] == sample_customer_id
            assert "profile" in result
            assert "segments" in result
            assert "behavior_patterns" in result
            assert "sentiment_analysis" in result
            assert "support_history" in result
            assert "purchase_history" in result
            assert "preferences" in result
            assert "predictions" in result
    
    @pytest.mark.asyncio
    async def test_analyze_customer_sentiment(self, customer_intelligence_service, sample_customer_id):
        """Test analyze customer sentiment."""
        with patch.object(customer_intelligence_service.sentiment_service, 'analyze_customer_sentiment') as mock_analyze:
            mock_analyze.return_value = SentimentAnalysis(
                customer_id=uuid4(),
                sentiment_score=Decimal("0.8"),
                sentiment_label="positive",
                confidence_score=Decimal("0.9"),
                source="test"
            )
            
            result = await customer_intelligence_service.analyze_customer_sentiment(
                customer_id=sample_customer_id,
                time_period="30d"
            )
            
            assert "sentiment_analysis" in result
            assert "recommendations" in result
            assert result["sentiment_analysis"]["sentiment_label"] == "positive"
    
    @pytest.mark.asyncio
    async def test_segment_customers(self, customer_intelligence_service):
        """Test segment customers."""
        with patch.object(customer_intelligence_service.profiling_service, 'segment_customers') as mock_segment:
            mock_segment.return_value = {
                "segments": [
                    CustomerSegment(
                        segment_name="high_value",
                        description="High value customers",
                        customer_count=100,
                        criteria={"lifetime_value": {"min": 1000}}
                    )
                ]
            }
            
            result = await customer_intelligence_service.segment_customers(
                criteria={"lifetime_value": {"min": 1000}}
            )
            
            assert "segments" in result
            assert len(result["segments"]) == 1
            assert result["segments"][0].segment_name == "high_value"
    
    @pytest.mark.asyncio
    async def test_predict_customer_behavior(self, customer_intelligence_service, sample_customer_id):
        """Test predict customer behavior."""
        with patch.object(customer_intelligence_service.behavior_service, 'predict_behavior') as mock_predict:
            mock_predict.return_value = [
                BehaviorPrediction(
                    customer_id=uuid4(),
                    prediction_type="next_purchase",
                    prediction_value=Decimal("0.75"),
                    confidence_score=Decimal("0.8"),
                    prediction_horizon=30,
                    model_version="v1.0.0"
                )
            ]
            
            result = await customer_intelligence_service.predict_customer_behavior(
                customer_id=sample_customer_id,
                prediction_types=["next_purchase"]
            )
            
            assert "predictions" in result
            assert "recommendations" in result
            assert len(result["predictions"]) == 1
            assert result["predictions"][0]["prediction_type"] == "next_purchase"
    
    @pytest.mark.asyncio
    async def test_generate_support_tickets(self, customer_intelligence_service, sample_customer_id):
        """Test generate support tickets."""
        with patch.object(customer_intelligence_service.support_service, 'generate_ticket') as mock_generate:
            mock_generate.return_value = SupportTicket(
                ticket_number="TKT-123",
                customer_id=uuid4(),
                subject="Test issue",
                description="Test issue",
                priority="medium",
                tags=["billing"]
            )
            
            result = await customer_intelligence_service.generate_support_tickets(
                customer_id=sample_customer_id,
                issue_description="Test issue"
            )
            
            assert "ticket" in result
            assert "recommendations" in result
            assert result["ticket"]["ticket_number"] == "TKT-123"
    
    @pytest.mark.asyncio
    async def test_query_customer_data(self, customer_intelligence_service):
        """Test query customer data."""
        with patch.object(customer_intelligence_service.db_manager, 'execute_query', new_callable=AsyncMock) as mock_query:
            mock_query.return_value = {
                "data": [{"id": "123", "email": "test@example.com"}],
                "row_count": 1,
                "execution_time": 0.05
            }
            
            result = await customer_intelligence_service.query_customer_data(
                query="SELECT * FROM customers LIMIT 1",
                limit=100
            )
            
            assert "data" in result
            assert "row_count" in result
            assert "execution_time" in result
            assert result["row_count"] == 1
    
    @pytest.mark.asyncio
    async def test_update_customer_profile(self, customer_intelligence_service, sample_customer_id):
        """Test update customer profile."""
        with patch.object(customer_intelligence_service.db_manager, 'execute_query') as mock_query:
            mock_query.return_value = {"updated": True}
            
            result = await customer_intelligence_service.update_customer_profile(
                customer_id=sample_customer_id,
                updates={"persona_type": "loyal_customer"}
            )
            
            assert "success" in result
            assert result["success"] is True
    
    @pytest.mark.asyncio
    async def test_sync_customer_feedback(self, customer_intelligence_service):
        """Test sync customer feedback."""
        result = await customer_intelligence_service.sync_customer_feedback(
            source="external_api",
            target="database"
        )
        
        assert "synced_count" in result
        assert result["synced_count"] == 148  # Mock data returns 148
    
    def test_resilience_components_initialized(self, customer_intelligence_service):
        """Test that resilience components are properly initialized."""
        assert customer_intelligence_service.resilience_manager is not None
        assert customer_intelligence_service.error_handler is not None
        assert customer_intelligence_service.monitoring_service is not None
    
    @pytest.mark.asyncio
    async def test_error_handling(self, customer_intelligence_service, sample_customer_id):
        """Test error handling in service methods."""
        with patch.object(customer_intelligence_service, '_get_customer_basic_info') as mock_basic:
            mock_basic.side_effect = Exception("Database connection failed")
            
            with pytest.raises(Exception):
                await customer_intelligence_service.get_customer_360_view(sample_customer_id)
    
    @pytest.mark.asyncio
    async def test_monitoring_integration(self, customer_intelligence_service, sample_customer_id):
        """Test monitoring integration."""
        with patch.object(customer_intelligence_service.monitoring_service, 'record_metric') as mock_record:
            with patch.object(customer_intelligence_service, '_get_customer_basic_info') as mock_basic:
                mock_basic.return_value = {"id": sample_customer_id, "email": "test@example.com"}
                
                # This should trigger monitoring
                await customer_intelligence_service.get_customer_360_view(sample_customer_id)
                
                # Verify monitoring was called
                assert mock_record.called