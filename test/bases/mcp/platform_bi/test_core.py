"""
Tests for Platform BI MCP Server

This module contains comprehensive tests for the Platform BI MCP server,
including unit tests for all MCP tools and business logic.
"""

import asyncio
import pytest
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal
from uuid import UUID
from unittest.mock import AsyncMock, MagicMock, patch

from bases.mcp.platform_bi.core import PlatformBIMCPServer, create_platform_bi_server
from components.mcp.platform_bi.models import SalesDashboardResponse
from components.mcp.platform_bi.models import (
    SalesDashboardRequest,
    RevenueAnalysisRequest,
    CustomerAnalyticsRequest,
    ROIAnalysisRequest,
    BusinessReportRequest,
)


class TestPlatformBIMCPServer:
    """Test cases for Platform BI MCP Server."""
    
    @pytest.fixture
    def server(self):
        """Create a test server instance."""
        return create_platform_bi_server()
    
    @pytest.fixture
    def mock_service(self):
        """Create a mock service."""
        service = AsyncMock()
        service.get_sales_dashboard = AsyncMock()
        service.analyze_revenue_trends = AsyncMock()
        service.get_customer_analytics = AsyncMock()
        service.calculate_roi = AsyncMock()
        service.generate_business_report = AsyncMock()
        return service
    
    @pytest.mark.asyncio
    async def test_get_sales_dashboard_success(self, server):
        """Test successful sales dashboard retrieval."""
        # Mock the service response
        from components.mcp.platform_bi.models import SalesDashboardResponse
        mock_response = SalesDashboardResponse(
            total_revenue=Decimal("50000.00"),
            total_transactions=150,
            average_transaction_value=Decimal("333.33"),
            unique_customers=75,
            unique_products=25,
            revenue_trend=[
                {"date": "2024-12-01", "revenue": 1000.0},
                {"date": "2024-12-02", "revenue": 1200.0}
            ],
            top_products=[
                {"product_id": "product_1", "revenue": 5000.0, "quantity": 10}
            ],
            customer_segments=[
                {"segment": "high_value", "count": 20},
                {"segment": "medium_value", "count": 30}
            ]
        )
        
        with patch.object(server.service, 'get_sales_dashboard', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("get_sales_dashboard")
            if tool_func:
                tool_func = tool_func.fn
            result = await tool_func(
                start_date="2024-12-01",
                end_date="2024-12-31",
                customer_id=None,
                product_id=None,
                currency="USD"
            )
            
            assert result["total_revenue"] == 50000.00
            assert result["total_transactions"] == 150
            assert len(result["revenue_trend"]) == 2
            assert len(result["top_products"]) == 1
            assert len(result["customer_segments"]) == 2
    
    @pytest.mark.asyncio
    async def test_get_sales_dashboard_with_filters(self, server):
        """Test sales dashboard with customer and product filters."""
        mock_response = SalesDashboardResponse(
            total_revenue=Decimal("10000.00"),
            total_transactions=25,
            average_transaction_value=Decimal("400.00"),
            unique_customers=1,
            unique_products=1,
            revenue_trend=[],
            top_products=[],
            customer_segments=[]
        )
        
        with patch.object(server.service, 'get_sales_dashboard', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("get_sales_dashboard")
            if tool_func:
                tool_func = tool_func.fn
            result = await tool_func(
                start_date="2024-12-01",
                end_date="2024-12-31",
                customer_id="12345678-1234-5678-9012-123456789012",
                product_id="87654321-4321-8765-2109-876543210987",
                currency="USD"
            )
            
            assert result["total_revenue"] == 10000.00
            assert result["unique_customers"] == 1
            assert result["unique_products"] == 1
    
    @pytest.mark.asyncio
    async def test_analyze_revenue_trends_success(self, server):
        """Test successful revenue trends analysis."""
        from components.mcp.platform_bi.models import RevenueAnalysisResponse
        mock_response = RevenueAnalysisResponse(
            current_revenue=Decimal("50000.00"),
            previous_period_revenue=Decimal("45000.00"),
            growth_rate=Decimal("11.11"),
            trend_direction="up",
            forecast_data=[
                {"date": "2024-12-20", "revenue": 55000.0},
                {"date": "2024-12-21", "revenue": 56000.0}
            ],
            key_insights=[
                "Strong revenue growth detected",
                "Revenue exceeded expectations"
            ],
            recommendations=[
                "Continue current growth strategies",
                "Consider expanding to new markets"
            ]
        )
        
        with patch.object(server.service, 'analyze_revenue_trends', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("analyze_revenue_trends")
            if tool_func:
                tool_func = tool_func.fn
            result = await tool_func(
                start_date="2024-12-01",
                end_date="2024-12-31",
                analysis_type="monthly",
                include_forecast=True,
                forecast_periods=30
            )
            
            assert float(result["current_revenue"]) == 50000.00
            assert float(result["growth_rate"]) == 11.11
            assert result["trend_direction"] == "up"
            assert len(result["forecast_data"]) == 2
            assert len(result["key_insights"]) == 2
            assert len(result["recommendations"]) == 2
    
    @pytest.mark.asyncio
    async def test_get_customer_analytics_success(self, server):
        """Test successful customer analytics retrieval."""
        from components.mcp.platform_bi.models import CustomerAnalyticsResponse
        mock_response = CustomerAnalyticsResponse(
            customer_count=100,
            total_lifetime_value=Decimal("500000.00"),
            average_lifetime_value=Decimal("5000.00"),
            churn_rate=Decimal("0.15"),
            retention_rate=Decimal("0.85"),
            segment_breakdown=[
                {"segment": "high_value", "count": 20, "total_value": 200000.0, "average_value": 10000.0},
                {"segment": "medium_value", "count": 50, "total_value": 250000.0, "average_value": 5000.0}
            ],
            predictions={
                "churn_probabilities": [0.1, 0.2, 0.3],
                "high_risk_customers": [1, 2],
                "recommended_actions": ["Retention campaign", "Special offers"]
            },
            insights=[
                "Good customer retention",
                "Strong high-value customer base"
            ]
        )
        
        with patch.object(server.service, 'get_customer_analytics', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("get_customer_analytics")
            if tool_func:
                tool_func = tool_func.fn
            result = await tool_func(
                customer_id=None,
                segment=None,
                analysis_type="segment",
                include_predictions=True
            )
            
            assert result["customer_count"] == 100
            assert result["total_lifetime_value"] == 500000.00
            assert float(result["churn_rate"]) == 0.15
            assert len(result["segment_breakdown"]) == 2
            assert "predictions" in result
            assert len(result["insights"]) == 2
    
    @pytest.mark.asyncio
    async def test_calculate_roi_success(self, server):
        """Test successful ROI calculation."""
        from components.mcp.platform_bi.models import ROIAnalysisResponse
        mock_response = ROIAnalysisResponse(
            total_investment=Decimal("10000.00"),
            total_return=Decimal("15000.00"),
            roi_percentage=Decimal("50.00"),
            payback_period=8,
            campaign_performance=[
                {"campaign": "Email Marketing", "roi": 150.0},
                {"campaign": "Social Media", "roi": 120.0}
            ],
            comparison_data={
                "average_historical_roi": 135.0,
                "best_performance": 200.0,
                "trend": "improving"
            },
            recommendations=[
                "Good ROI - maintain current investment level",
                "Consider increasing investment"
            ]
        )
        
        with patch.object(server.service, 'calculate_roi', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("calculate_roi")
            if tool_func:
                tool_func = tool_func.fn
            result = await tool_func(
                start_date="2024-12-01",
                end_date="2024-12-31",
                campaign_id="12345678-1234-5678-9012-123456789012",
                include_comparison=True
            )
            
            assert result["total_investment"] == 10000.00
            assert result["total_return"] == 15000.00
            assert result["roi_percentage"] == 50.00
            assert result["payback_period"] == 8
            assert len(result["campaign_performance"]) == 2
            assert "comparison_data" in result
            assert len(result["recommendations"]) == 2
    
    @pytest.mark.asyncio
    async def test_generate_business_report_success(self, server):
        """Test successful business report generation."""
        from components.mcp.platform_bi.models import BusinessReportResponse
        mock_response = BusinessReportResponse(
            report_id=UUID("12345678-1234-5678-9012-123456789012"),
            report_name="Monthly Report - 2024-12-01 to 2024-12-31",
            report_url=None,
            generated_at=datetime.now(timezone.utc),
            status="completed",
            summary={
                "executive_summary": "Business performance report for 2024-12-01 to 2024-12-31",
                "key_metrics": {
                    "total_revenue": 50000,
                    "total_customers": 1000,
                    "growth_rate": 15.5
                },
                "recommendations": [
                    "Continue current growth strategies",
                    "Focus on high-value customer segments"
                ]
            },
            charts=[
                {
                    "type": "line",
                    "title": "Revenue Trend",
                    "data": [1000, 1200, 1500, 1800, 2000],
                    "x_axis": "Month",
                    "y_axis": "Revenue ($)"
                }
            ]
        )
        
        with patch.object(server.service, 'generate_business_report', return_value=mock_response):
            tools = await server.mcp.get_tools()
            tool_func = tools.get("generate_business_report")
            if tool_func:
                tool_func = tool_func.fn
            result = await tool_func(
                report_type="monthly",
                start_date="2024-12-01",
                end_date="2024-12-31",
                include_charts=True,
                format="json"
            )
            
            assert "report_id" in result
            assert result["status"] == "completed"
            assert "summary" in result
            assert len(result["charts"]) == 1
    
    @pytest.mark.asyncio
    async def test_query_sales_data_success(self, server):
        """Test successful sales data query execution."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("query_sales_data")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func(
            query="SELECT * FROM sales_transactions LIMIT 10",
            limit=10
        )
        
        assert "query" in result
        assert "results" in result
        assert "row_count" in result
        assert "execution_time_ms" in result
        assert "timestamp" in result
        assert len(result["results"]) == 3  # Mock returns 3 rows
    
    @pytest.mark.asyncio
    async def test_update_analytics_metrics_success(self, server):
        """Test successful analytics metrics update."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("update_analytics_metrics")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func(
            metric_name="revenue_growth_rate",
            metric_value=15.5,
            category="business",
            timestamp="2024-12-19T10:30:00Z"
        )
        
        assert result["metric_name"] == "revenue_growth_rate"
        assert result["metric_value"] == 15.5
        assert result["category"] == "business"
        assert result["status"] == "updated"
    
    @pytest.mark.asyncio
    async def test_sync_business_data_success(self, server):
        """Test successful business data synchronization."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("sync_business_data")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func(
            data_source="postgresql",
            sync_type="incremental",
            force_refresh=False
        )
        
        assert result["data_source"] == "postgresql"
        assert result["sync_type"] == "incremental"
        assert result["status"] == "completed"
        assert "records_processed" in result
        assert "duration_seconds" in result
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, server):
        """Test successful metrics summary retrieval."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_metrics_summary")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func()
        
        assert "system_metrics" in result
        assert "business_metrics" in result
        assert "performance_metrics" in result
        assert "timestamp" in result
        
        # Check system metrics
        assert "cpu_usage_percent" in result["system_metrics"]
        assert "memory_usage_percent" in result["system_metrics"]
        
        # Check business metrics
        assert "total_revenue" in result["business_metrics"]
        assert "active_customers" in result["business_metrics"]
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations_success(self, server):
        """Test successful performance recommendations retrieval."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_performance_recommendations")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func()
        
        assert "recommendations" in result
        assert "analysis_timestamp" in result
        assert "next_review_date" in result
        
        recommendations = result["recommendations"]
        assert len(recommendations) == 3  # Mock returns 3 recommendations
        
        # Check recommendation structure
        for rec in recommendations:
            assert "category" in rec
            assert "priority" in rec
            assert "title" in rec
            assert "description" in rec
            assert "expected_impact" in rec
            assert "effort" in rec
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, server):
        """Test successful health status retrieval."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_health_status")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func()
        
        assert "overall_status" in result
        assert "status_code" in result
        assert "timestamp" in result
        assert "components" in result
        assert "dependencies" in result
        assert "recent_issues" in result
        assert "uptime_seconds" in result
        
        # Check components
        components = result["components"]
        assert "database" in components
        assert "cache" in components
        assert "ml_models" in components
    
    @pytest.mark.asyncio
    async def test_get_alerts_success(self, server):
        """Test successful alerts retrieval."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_alerts")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func()
        
        assert "active_alerts" in result
        assert "recent_alerts" in result
        assert "alert_configuration" in result
        assert "last_check" in result
        
        # Check alert configuration
        config = result["alert_configuration"]
        assert "cpu_threshold" in config
        assert "memory_threshold" in config
        assert "response_time_threshold" in config
        assert "error_rate_threshold" in config
    
    @pytest.mark.asyncio
    async def test_get_system_status_success(self, server):
        """Test successful system status retrieval."""
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_system_status")
        if tool_func:
            tool_func = tool_func.fn
        result = await tool_func()
        
        assert "system_overview" in result
        assert "components" in result
        assert "performance" in result
        assert "configuration" in result
        assert "timestamp" in result
        
        # Check system overview
        overview = result["system_overview"]
        assert "name" in overview
        assert "version" in overview
        assert "uptime_seconds" in overview
        assert "status" in overview
    
    @pytest.mark.asyncio
    async def test_error_handling(self, server):
        """Test error handling in MCP tools."""
        # Test with invalid date format
        with pytest.raises(Exception):
            await server.mcp.tools["get_sales_dashboard"](
                start_date="invalid-date",
                end_date="2024-12-31"
            )
    
    @pytest.mark.asyncio
    async def test_server_initialization(self):
        """Test server initialization."""
        server = create_platform_bi_server()
        
        assert server.name == "Platform BI MCP Server"
        assert hasattr(server, 'mcp')
        assert hasattr(server, 'service')
        tools = await server.mcp.get_tools()
        assert len(tools) == 13  # 8 business + 5 technical tools
    
    @pytest.mark.asyncio
    async def test_server_health_checks(self, server):
        """Test server health check methods."""
        # Test is_ready
        is_ready = await server.is_ready()
        assert isinstance(is_ready, bool)
        
        # Test get_metrics
        metrics = await server.get_metrics()
        assert isinstance(metrics, dict)
        assert "mcp_requests_total" in metrics
    
    def test_http_app_creation(self, server):
        """Test HTTP app creation."""
        app = server.http_app()
        assert app is not None
        assert hasattr(app, 'routes')


class TestPlatformBIServiceIntegration:
    """Integration tests for Platform BI service."""
    
    @pytest.fixture
    def server(self):
        """Create a test server instance."""
        return create_platform_bi_server()
    
    @pytest.mark.asyncio
    async def test_end_to_end_sales_workflow(self, server):
        """Test end-to-end sales workflow."""
        # 1. Get sales dashboard
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_sales_dashboard")
        if tool_func:
            tool_func = tool_func.fn
        dashboard = await tool_func(
            start_date="2024-12-01",
            end_date="2024-12-31",
            customer_id=None,
            product_id=None,
            currency="USD"
        )
        assert "total_revenue" in dashboard
        
        # 2. Analyze revenue trends
        tools = await server.mcp.get_tools()
        tool_func = tools.get("analyze_revenue_trends")
        if tool_func:
            tool_func = tool_func.fn
        trends = await tool_func(
            start_date="2024-12-01",
            end_date="2024-12-31",
            analysis_type="monthly",
            include_forecast=False,
            forecast_periods=30
        )
        assert "growth_rate" in trends
        
        # 3. Generate business report
        tools = await server.mcp.get_tools()
        tool_func = tools.get("generate_business_report")
        if tool_func:
            tool_func = tool_func.fn
        report = await tool_func(
            report_type="monthly",
            start_date="2024-12-01",
            end_date="2024-12-31",
            include_charts=True,
            format="json"
        )
        assert "report_id" in report
    
    @pytest.mark.asyncio
    async def test_end_to_end_customer_workflow(self, server):
        """Test end-to-end customer workflow."""
        # 1. Get customer analytics
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_customer_analytics")
        if tool_func:
            tool_func = tool_func.fn
        analytics = await tool_func(
            customer_id=None,
            segment=None,
            analysis_type="segment",
            include_predictions=True
        )
        assert "customer_count" in analytics
        
        # 2. Calculate ROI
        tools = await server.mcp.get_tools()
        tool_func = tools.get("calculate_roi")
        if tool_func:
            tool_func = tool_func.fn
        roi = await tool_func(
            start_date="2024-12-01",
            end_date="2024-12-31",
            campaign_id=None,
            include_comparison=False
        )
        assert "roi_percentage" in roi
    
    @pytest.mark.asyncio
    async def test_monitoring_workflow(self, server):
        """Test monitoring workflow."""
        # 1. Get metrics summary
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_metrics_summary")
        if tool_func:
            tool_func = tool_func.fn
        metrics = await tool_func()
        assert "system_metrics" in metrics
        
        # 2. Get performance recommendations
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_performance_recommendations")
        if tool_func:
            tool_func = tool_func.fn
        recommendations = await tool_func()
        assert "recommendations" in recommendations
        
        # 3. Get health status
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_health_status")
        if tool_func:
            tool_func = tool_func.fn
        health = await tool_func()
        assert "overall_status" in health
        
        # 4. Get alerts
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_alerts")
        if tool_func:
            tool_func = tool_func.fn
        alerts = await tool_func()
        assert "active_alerts" in alerts
        
        # 5. Get system status
        tools = await server.mcp.get_tools()
        tool_func = tools.get("get_system_status")
        if tool_func:
            tool_func = tool_func.fn
        status = await tool_func()
        assert "system_overview" in status


if __name__ == "__main__":
    pytest.main([__file__])
