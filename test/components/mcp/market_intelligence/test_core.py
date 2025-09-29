"""
Tests for Market Intelligence Core Service
"""

import pytest
import asyncio
from datetime import datetime, date
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch

from components.mcp.market_intelligence.core import MarketIntelligenceService
from components.mcp.market_intelligence.models import (
    TrendAnalysisRequest, CompetitorTrackingRequest, NicheIdentificationRequest,
    MarketSizingRequest, SentimentAnalysisRequest, MarketTrend, Competitor, MarketNiche
)


@pytest.fixture
def mock_db_manager():
    """Mock database manager."""
    return Mock()


@pytest.fixture
def mock_cache_manager():
    """Mock cache manager."""
    return Mock()


@pytest.fixture
def mock_monitoring_service():
    """Mock monitoring service."""
    return Mock()


@pytest.fixture
def service(mock_db_manager, mock_cache_manager, mock_monitoring_service):
    """Create Market Intelligence Service instance."""
    return MarketIntelligenceService(
        db_manager=mock_db_manager,
        cache_manager=mock_cache_manager,
        monitoring_service=mock_monitoring_service
    )


class TestMarketIntelligenceService:
    """Test cases for Market Intelligence Service."""
    
    def test_service_initialization(self, service):
        """Test service initialization."""
        assert service.db_manager is not None
        assert service.cache_manager is not None
        assert service.monitoring_service is not None
        assert service.trend_service is not None
        assert service.competitor_service is not None
        assert service.niche_service is not None
        assert service.sizing_service is not None
        assert service.sentiment_service is not None
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_success(self, service):
        """Test successful market trend analysis."""
        request = TrendAnalysisRequest(
            category="technology",
            time_period="30d",
            include_forecast=False,
            confidence_threshold=0.7
        )
        
        mock_response = Mock()
        mock_response.trends = []
        mock_response.summary = {"total_trends": 0}
        mock_response.confidence_scores = {}
        
        with patch.object(service.trend_service, 'analyze_trends', return_value=mock_response):
            result = await service.analyze_market_trends(request)
            
            assert result == mock_response
            service.trend_service.analyze_trends.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_caching(self, service):
        """Test market trend analysis caching."""
        request = TrendAnalysisRequest(
            category="technology",
            time_period="30d"
        )
        
        mock_response = Mock()
        mock_response.trends = []
        mock_response.summary = {"total_trends": 0}
        mock_response.confidence_scores = {}
        
        with patch.object(service.trend_service, 'analyze_trends', return_value=mock_response):
            # First call
            result1 = await service.analyze_market_trends(request)
            
            # Second call should use cache
            result2 = await service.analyze_market_trends(request)
            
            # Service should only be called once due to caching
            service.trend_service.analyze_trends.assert_called_once()
            assert result1 == result2
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_error(self, service):
        """Test market trend analysis error handling."""
        request = TrendAnalysisRequest(category="technology")
        
        with patch.object(service.trend_service, 'analyze_trends', side_effect=Exception("Database error")):
            with pytest.raises(Exception):
                await service.analyze_market_trends(request)
    
    @pytest.mark.asyncio
    async def test_track_competitors_success(self, service):
        """Test successful competitor tracking."""
        request = CompetitorTrackingRequest(
            industry="technology",
            time_period="7d",
            tracking_metrics=["price", "market_share"]
        )
        
        mock_response = Mock()
        mock_response.competitors = []
        mock_response.tracking_data = {}
        mock_response.alerts = []
        mock_response.performance_metrics = {}
        
        with patch.object(service.competitor_service, 'track_competitors', return_value=mock_response):
            result = await service.track_competitors(request)
            
            assert result == mock_response
            service.competitor_service.track_competitors.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_identify_market_niches_success(self, service):
        """Test successful niche identification."""
        request = NicheIdentificationRequest(
            category="technology",
            opportunity_score_threshold=0.6
        )
        
        mock_response = Mock()
        mock_response.niches = []
        mock_response.opportunity_analysis = {}
        mock_response.market_gaps = []
        mock_response.recommendations = []
        
        with patch.object(service.niche_service, 'identify_niches', return_value=mock_response):
            result = await service.identify_market_niches(request)
            
            assert result == mock_response
            service.niche_service.identify_niches.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_assess_market_potential_success(self, service):
        """Test successful market potential assessment."""
        request = MarketSizingRequest(
            category="technology",
            geographic_scope="global",
            time_horizon="1y"
        )
        
        mock_response = Mock()
        mock_response.market_size = Decimal("1000000000")
        mock_response.market_growth_rate = Decimal("8.5")
        mock_response.market_segments = {}
        mock_response.forecast = {}
        mock_response.key_drivers = []
        
        with patch.object(service.sizing_service, 'size_market', return_value=mock_response):
            result = await service.assess_market_potential(request)
            
            assert result == mock_response
            service.sizing_service.size_market.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_analyze_market_sentiment_success(self, service):
        """Test successful sentiment analysis."""
        request = SentimentAnalysisRequest(
            category="technology",
            time_period="7d",
            data_sources=["social_media", "news"]
        )
        
        mock_response = Mock()
        mock_response.sentiment_data = []
        mock_response.overall_sentiment = {}
        mock_response.trend_analysis = {}
        mock_response.key_insights = []
        mock_response.data_sources = {}
        
        with patch.object(service.sentiment_service, 'analyze_sentiment', return_value=mock_response):
            result = await service.analyze_market_sentiment(request)
            
            assert result == mock_response
            service.sentiment_service.analyze_sentiment.assert_called_once_with(request)
    
    @pytest.mark.asyncio
    async def test_create_market_trend_success(self, service):
        """Test successful market trend creation."""
        trend = MarketTrend(
            trend_name="AI Integration",
            category="technology",
            trend_type="growing",
            confidence_score=Decimal("0.85"),
            start_date=date.today()
        )
        
        mock_response = Mock()
        
        with patch.object(service.trend_data_access, 'create_trend', return_value=mock_response):
            result = await service.create_market_trend(trend)
            
            assert result == mock_response
            service.trend_data_access.create_trend.assert_called_once_with(trend)
    
    @pytest.mark.asyncio
    async def test_create_competitor_success(self, service):
        """Test successful competitor creation."""
        competitor = Competitor(
            name="Competitor A",
            domain="competitor-a.com",
            industry="technology",
            market_share=Decimal("15.5")
        )
        
        mock_response = Mock()
        
        with patch.object(service.competitor_data_access, 'create_competitor', return_value=mock_response):
            result = await service.create_competitor(competitor)
            
            assert result == mock_response
            service.competitor_data_access.create_competitor.assert_called_once_with(competitor)
    
    @pytest.mark.asyncio
    async def test_create_market_niche_success(self, service):
        """Test successful market niche creation."""
        niche = MarketNiche(
            niche_name="Eco-Friendly Tech",
            category="technology",
            market_size=Decimal("50000000"),
            growth_rate=Decimal("12.5"),
            opportunity_score=Decimal("0.85")
        )
        
        mock_response = Mock()
        
        with patch.object(service.niche_data_access, 'create_niche', return_value=mock_response):
            result = await service.create_market_niche(niche)
            
            assert result == mock_response
            service.niche_data_access.create_niche.assert_called_once_with(niche)
    
    @pytest.mark.asyncio
    async def test_query_market_data_success(self, service):
        """Test successful market data query."""
        query = "SELECT * FROM trends"
        limit = 100
        
        mock_response = {
            "query": query,
            "results": [{"trend_name": "AI", "confidence": 0.85}],
            "row_count": 1,
            "execution_time_ms": 45
        }
        
        result = await service.query_market_data(query, limit)
        
        assert result["query"] == query
        assert "results" in result
        assert "row_count" in result
    
    @pytest.mark.asyncio
    async def test_update_competitor_data_success(self, service):
        """Test successful competitor data update."""
        competitor_id = "comp-1"
        data = {"market_share": 15.5, "price": 99.99}
        
        result = await service.update_competitor_data(competitor_id, data)
        
        assert result["competitor_id"] == competitor_id
        assert result["updated_fields"] == list(data.keys())
        assert result["status"] == "updated"
    
    @pytest.mark.asyncio
    async def test_process_trend_data_success(self, service):
        """Test successful trend data processing."""
        data = [{"trend_name": "AI", "confidence": 0.85}]
        
        result = await service.process_trend_data(data)
        
        assert result["processed_records"] == len(data)
        assert result["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, service):
        """Test successful health status retrieval."""
        result = await service.get_health_status()
        
        assert result["service"] == "market_intelligence"
        assert result["status"] == "healthy"
        assert "components" in result
        assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, service):
        """Test successful metrics summary retrieval."""
        mock_metrics = {
            "system_metrics": {"cpu_usage": 45.2},
            "business_metrics": {"trends_analyzed": 100}
        }
        
        with patch.object(service.monitoring_service, 'get_metrics_summary', return_value=mock_metrics):
            result = await service.get_metrics_summary(60)
            
            assert result == mock_metrics
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_no_monitoring(self, service):
        """Test metrics summary when monitoring service is not available."""
        service.monitoring_service = None
        
        result = await service.get_metrics_summary(60)
        
        assert result == {"error": "Monitoring service not available"}
    
    def test_cache_management(self, service):
        """Test cache management methods."""
        # Add some mock cache entries
        service.cache["trend_analysis_tech_30d"] = {"trends": []}
        service.cache["competitor_tracking_tech_7d"] = {"competitors": []}
        service.cache["niche_identification_tech_0.6"] = {"niches": []}
        
        # Test clearing specific cache types
        service._clear_trend_cache()
        assert "trend_analysis_tech_30d" not in service.cache
        assert "competitor_tracking_tech_7d" in service.cache  # Should still be there
        
        service._clear_competitor_cache()
        assert "competitor_tracking_tech_7d" not in service.cache
        assert "niche_identification_tech_0.6" in service.cache  # Should still be there
        
        service._clear_niche_cache()
        assert "niche_identification_tech_0.6" not in service.cache
        
        # Test clearing all cache
        service.cache["test_entry"] = {"data": "test"}
        service.clear_all_cache()
        assert len(service.cache) == 0


class TestMarketIntelligenceServiceErrorHandling:
    """Test error handling in Market Intelligence Service."""
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_retry(self, service):
        """Test retry mechanism for market trend analysis."""
        request = TrendAnalysisRequest(category="technology")
        
        # First two calls fail, third succeeds
        with patch.object(service.trend_service, 'analyze_trends', side_effect=[Exception("Error 1"), Exception("Error 2"), Mock()]) as mock_method:
            with pytest.raises(Exception):
                await service.analyze_market_trends(request)
            
            # Should have been called 3 times due to retry
            assert mock_method.call_count == 3
    
    @pytest.mark.asyncio
    async def test_create_market_trend_no_database(self, service):
        """Test creating market trend when database is not initialized."""
        service.trend_data_access = None
        
        from datetime import date
        trend = MarketTrend(
            trend_name="AI Integration",
            category="technology",
            trend_type="growing",
            start_date=date.today()
        )
        
        with pytest.raises(Exception, match="Database not initialized"):
            await service.create_market_trend(trend)
    
    @pytest.mark.asyncio
    async def test_create_competitor_no_database(self, service):
        """Test creating competitor when database is not initialized."""
        service.competitor_data_access = None
        
        competitor = Competitor(name="Competitor A", industry="technology")
        
        with pytest.raises(Exception, match="Database not initialized"):
            await service.create_competitor(competitor)
    
    @pytest.mark.asyncio
    async def test_create_market_niche_no_database(self, service):
        """Test creating market niche when database is not initialized."""
        service.niche_data_access = None
        
        niche = MarketNiche(niche_name="Eco Tech", category="technology")
        
        with pytest.raises(Exception, match="Database not initialized"):
            await service.create_market_niche(niche)
