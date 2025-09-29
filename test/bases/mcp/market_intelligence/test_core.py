"""
Tests for Market Intelligence MCP Server Core
"""

import pytest
import asyncio
from datetime import datetime, date
from decimal import Decimal
from unittest.mock import Mock, AsyncMock, patch

from bases.mcp.market_intelligence.core import MarketIntelligenceMCPServer
from components.mcp.market_intelligence.models import (
    TrendAnalysisRequest, CompetitorTrackingRequest, NicheIdentificationRequest,
    MarketSizingRequest, SentimentAnalysisRequest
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
def server(mock_db_manager, mock_cache_manager):
    """Create Market Intelligence MCP Server instance."""
    return MarketIntelligenceMCPServer(
        db_manager=mock_db_manager,
        cache_manager=mock_cache_manager
    )


class TestMarketIntelligenceMCPServer:
    """Test cases for Market Intelligence MCP Server."""
    
    def test_server_initialization(self, server):
        """Test server initialization."""
        assert server.name == "Market Intelligence MCP Server"
        assert server.mcp is not None
        assert server.service is not None
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_success(self, server):
        """Test successful market trend analysis."""
        # Mock the service method
        mock_response = {
            "trends": [
                {
                    "id": "trend-1",
                    "trend_name": "AI Integration",
                    "category": "technology",
                    "confidence_score": 0.85
                }
            ],
            "summary": {"total_trends": 1},
            "confidence_scores": {"trend-1": 0.85}
        }
        
        mock_result = Mock()
        mock_result.trends = mock_response["trends"]
        mock_result.model_dump = lambda: mock_response
        
        with patch.object(server.service, 'analyze_market_trends', return_value=mock_result):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("analyze_market_trends")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                category="technology",
                time_period="30d",
                include_forecast=False,
                forecast_periods=30,
                confidence_threshold=0.7
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_analyze_market_trends_error(self, server):
        """Test market trend analysis error handling."""
        with patch.object(server.service, 'analyze_market_trends', side_effect=Exception("Database error")):
            with pytest.raises(Exception):
                await server.mcp.tools["analyze_market_trends"](
                    category="technology",
                    time_period="30d"
                )
    
    @pytest.mark.asyncio
    async def test_track_competitors_success(self, server):
        """Test successful competitor tracking."""
        mock_response = {
            "competitors": [
                {
                    "id": "comp-1",
                    "name": "Competitor A",
                    "industry": "technology",
                    "market_share": 15.5
                }
            ],
            "tracking_data": {"competitors": {}},
            "alerts": [],
            "performance_metrics": {}
        }
        
        mock_result = Mock()
        mock_result.competitors = mock_response["competitors"]
        mock_result.model_dump = lambda: mock_response
        
        with patch.object(server.service, 'track_competitors', return_value=mock_result):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("track_competitors")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                industry="technology",
                time_period="7d",
                tracking_metrics=["price", "market_share"],
                include_alerts=True
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_identify_market_niches_success(self, server):
        """Test successful niche identification."""
        mock_response = {
            "niches": [
                {
                    "id": "niche-1",
                    "niche_name": "Eco-Friendly Tech",
                    "category": "technology",
                    "opportunity_score": 0.85
                }
            ],
            "opportunity_analysis": {"total_niches": 1},
            "market_gaps": [],
            "recommendations": []
        }
        
        mock_result = Mock()
        mock_result.niches = mock_response["niches"]
        mock_result.model_dump = lambda: mock_response
        
        with patch.object(server.service, 'identify_market_niches', return_value=mock_result):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("identify_market_niches")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                category="technology",
                opportunity_score_threshold=0.6
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_assess_market_potential_success(self, server):
        """Test successful market potential assessment."""
        mock_response = {
            "market_size": 1000000000,
            "market_growth_rate": 8.5,
            "market_segments": {"premium": {"size": 200000000}},
            "forecast": {"forecasted_size": 1200000000},
            "key_drivers": []
        }
        
        mock_result = Mock()
        mock_result.market_size = mock_response["market_size"]
        mock_result.model_dump = lambda: mock_response
        
        with patch.object(server.service, 'assess_market_potential', return_value=mock_result):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("assess_market_potential")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                category="technology",
                geographic_scope="global",
                time_horizon="1y",
                include_forecast=True
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_analyze_market_sentiment_success(self, server):
        """Test successful sentiment analysis."""
        mock_response = {
            "sentiment_data": [
                {
                    "category": "technology",
                    "sentiment_score": 0.2,
                    "sentiment_label": "positive",
                    "mention_count": 1000
                }
            ],
            "overall_sentiment": {"overall_score": 0.2, "overall_label": "positive"},
            "trend_analysis": {"trend_direction": "improving"},
            "key_insights": [],
            "data_sources": {"social_media": 500, "news": 300, "reviews": 200}
        }
        
        mock_result = Mock()
        mock_result.sentiment_data = mock_response["sentiment_data"]
        mock_result.model_dump = lambda: mock_response
        
        with patch.object(server.service, 'analyze_market_sentiment', return_value=mock_result):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("analyze_market_sentiment")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                category="technology",
                time_period="7d",
                data_sources=["social_media", "news", "reviews"]
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_query_market_data_success(self, server):
        """Test successful market data query."""
        mock_response = {
            "query": "SELECT * FROM trends",
            "results": [{"trend_name": "AI", "confidence": 0.85}],
            "row_count": 1,
            "execution_time_ms": 45
        }
        
        with patch.object(server.service, 'query_market_data', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("query_market_data")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                query="SELECT * FROM trends",
                limit=100
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_update_competitor_data_success(self, server):
        """Test successful competitor data update."""
        mock_response = {
            "competitor_id": "comp-1",
            "updated_fields": ["market_share", "price"],
            "status": "updated",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with patch.object(server.service, 'update_competitor_data', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("update_competitor_data")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                competitor_id="comp-1",
                data={"market_share": 15.5, "price": 99.99}
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_process_trend_data_success(self, server):
        """Test successful trend data processing."""
        mock_response = {
            "processed_records": 100,
            "trends_identified": 10,
            "processing_time_ms": 120,
            "status": "completed"
        }
        
        with patch.object(server.service, 'process_trend_data', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("process_trend_data")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(
                data=[{"trend_name": "AI", "confidence": 0.85}]
            )
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, server):
        """Test successful metrics summary retrieval."""
        mock_response = {
            "system_metrics": {"cpu_usage": 45.2},
            "business_metrics": {"trends_analyzed": 100},
            "performance_metrics": {"avg_response_time": 85}
        }
        
        with patch.object(server.service, 'get_metrics_summary', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("get_metrics_summary")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func(duration_minutes=60)
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, server):
        """Test successful health status retrieval."""
        mock_response = {
            "service": "market_intelligence",
            "status": "healthy",
            "components": {"database": "healthy", "cache": "healthy"}
        }
        
        with patch.object(server.service, 'get_health_status', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("get_health_status")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func()
            
            assert result == mock_response
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations_success(self, server):
        """Test successful performance recommendations retrieval."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_performance_recommendations")
        if tool_func:
            tool_func = tool_func.fn
        
        assert tool_func is not None
        
        result = await tool_func()
        
        assert "recommendations" in result
        assert "total_recommendations" in result
        assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_get_system_status_success(self, server):
        """Test successful system status retrieval."""
        mock_health = {
            "status": "healthy",
            "components": {"database": "healthy"}
        }
        mock_metrics = {
            "system_metrics": {"cpu_usage": 45.2}
        }
        
        with patch.object(server.service, 'get_health_status', return_value=mock_health), \
             patch.object(server.service, 'get_metrics_summary', return_value=mock_metrics):
            
            tools = await server.mcp.get_tools()
            tool_func = tools.get("get_system_status")
            if tool_func:
                tool_func = tool_func.fn
            
            assert tool_func is not None
            
            result = await tool_func()
            
            assert "system_overview" in result
            assert "components" in result
            assert "metrics" in result
            assert "cache_info" in result


class TestMarketIntelligenceMCPServerIntegration:
    """Integration tests for Market Intelligence MCP Server."""
    
    @pytest.mark.asyncio
    async def test_full_workflow(self, server):
        """Test complete market intelligence workflow."""
        # Mock all service methods
        with patch.object(server.service, 'analyze_market_trends') as mock_trends, \
             patch.object(server.service, 'track_competitors') as mock_competitors, \
             patch.object(server.service, 'identify_market_niches') as mock_niches, \
             patch.object(server.service, 'assess_market_potential') as mock_sizing, \
             patch.object(server.service, 'analyze_market_sentiment') as mock_sentiment:
            
            # Setup mock responses
            trends_mock = Mock()
            trends_mock.trends = []
            trends_mock.model_dump = lambda: {"trends": [], "summary": {}}
            mock_trends.return_value = trends_mock
            
            competitors_mock = Mock()
            competitors_mock.competitors = []
            competitors_mock.model_dump = lambda: {"competitors": [], "tracking_data": {}}
            mock_competitors.return_value = competitors_mock
            
            niches_mock = Mock()
            niches_mock.niches = []
            niches_mock.model_dump = lambda: {"niches": [], "opportunity_analysis": {}}
            mock_niches.return_value = niches_mock
            
            sizing_mock = Mock()
            sizing_mock.market_size = 1000000
            sizing_mock.model_dump = lambda: {"market_size": 1000000, "market_growth_rate": 5.0}
            mock_sizing.return_value = sizing_mock
            
            sentiment_mock = Mock()
            sentiment_mock.sentiment_data = []
            sentiment_mock.model_dump = lambda: {"sentiment_data": [], "overall_sentiment": {}}
            mock_sentiment.return_value = sentiment_mock
            
            # Execute workflow
            tools = await server.mcp.get_tools()
            
            trends_func = tools.get("analyze_market_trends")
            if trends_func:
                trends_func = trends_func.fn
            trends = await trends_func(category="technology")
            
            competitors_func = tools.get("track_competitors")
            if competitors_func:
                competitors_func = competitors_func.fn
            competitors = await competitors_func(industry="technology")
            
            niches_func = tools.get("identify_market_niches")
            if niches_func:
                niches_func = niches_func.fn
            niches = await niches_func(category="technology")
            
            sizing_func = tools.get("assess_market_potential")
            if sizing_func:
                sizing_func = sizing_func.fn
            sizing = await sizing_func(category="technology")
            
            sentiment_func = tools.get("analyze_market_sentiment")
            if sentiment_func:
                sentiment_func = sentiment_func.fn
            sentiment = await sentiment_func(category="technology")
            
            # Verify all methods were called
            assert mock_trends.called
            assert mock_competitors.called
            assert mock_niches.called
            assert mock_sizing.called
            assert mock_sentiment.called
            
            # Verify responses
            assert trends is not None
            assert competitors is not None
            assert niches is not None
            assert sizing is not None
            assert sentiment is not None
