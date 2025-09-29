"""
Tests for Platform BI Core Service

This module contains comprehensive tests for the Platform BI core service,
including business logic, data processing, and ML model integration.
"""

import asyncio
import pytest
from datetime import datetime, date, timedelta
from decimal import Decimal
from uuid import UUID
from unittest.mock import AsyncMock, MagicMock, patch

from components.mcp.platform_bi.core import PlatformBIService
from components.mcp.platform_bi.models import (
    SalesDashboardRequest,
    RevenueAnalysisRequest,
    CustomerAnalyticsRequest,
    ROIAnalysisRequest,
    BusinessReportRequest,
)
from pydantic import ValidationError


class TestPlatformBIService:
    """Test cases for Platform BI Service."""
    
    @pytest.fixture
    def service(self):
        """Create a test service instance."""
        return PlatformBIService()
    
    @pytest.fixture
    def sample_sales_request(self):
        """Create a sample sales dashboard request."""
        return SalesDashboardRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            customer_id=None,
            product_id=None,
            currency="USD"
        )
    
    @pytest.fixture
    def sample_revenue_request(self):
        """Create a sample revenue analysis request."""
        return RevenueAnalysisRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            analysis_type="monthly",
            include_forecast=True,
            forecast_periods=30
        )
    
    @pytest.fixture
    def sample_customer_request(self):
        """Create a sample customer analytics request."""
        return CustomerAnalyticsRequest(
            customer_id=None,
            segment=None,
            analysis_type="segment",
            include_predictions=True
        )
    
    @pytest.fixture
    def sample_roi_request(self):
        """Create a sample ROI analysis request."""
        return ROIAnalysisRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            campaign_id=None,
            include_comparison=True
        )
    
    @pytest.fixture
    def sample_report_request(self):
        """Create a sample business report request."""
        return BusinessReportRequest(
            report_type="monthly",
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            include_charts=True,
            format="json"
        )
    
    @pytest.mark.asyncio
    async def test_get_sales_dashboard_success(self, service, sample_sales_request):
        """Test successful sales dashboard generation."""
        result = await service.get_sales_dashboard(sample_sales_request)
        
        # Check response structure
        assert hasattr(result, 'total_revenue')
        assert hasattr(result, 'total_transactions')
        assert hasattr(result, 'average_transaction_value')
        assert hasattr(result, 'unique_customers')
        assert hasattr(result, 'unique_products')
        assert hasattr(result, 'revenue_trend')
        assert hasattr(result, 'top_products')
        assert hasattr(result, 'customer_segments')
        
        # Check data types
        assert isinstance(result.total_revenue, Decimal)
        assert isinstance(result.total_transactions, int)
        assert isinstance(result.average_transaction_value, Decimal)
        assert isinstance(result.unique_customers, int)
        assert isinstance(result.unique_products, int)
        assert isinstance(result.revenue_trend, list)
        assert isinstance(result.top_products, list)
        assert isinstance(result.customer_segments, list)
        
        # Check values are reasonable
        assert result.total_revenue > 0
        assert result.total_transactions > 0
        assert result.average_transaction_value > 0
        assert result.unique_customers > 0
        assert result.unique_products > 0
    
    @pytest.mark.asyncio
    async def test_get_sales_dashboard_with_filters(self, service):
        """Test sales dashboard with customer and product filters."""
        request = SalesDashboardRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            customer_id=UUID("12345678-1234-5678-9012-123456789012"),
            product_id=UUID("87654321-4321-8765-2109-876543210987"),
            currency="USD"
        )
        
        result = await service.get_sales_dashboard(request)
        
        # Should still return valid data structure
        assert hasattr(result, 'total_revenue')
        assert hasattr(result, 'total_transactions')
        assert result.total_revenue >= 0
        assert result.total_transactions >= 0
    
    @pytest.mark.asyncio
    async def test_analyze_revenue_trends_success(self, service, sample_revenue_request):
        """Test successful revenue trends analysis."""
        result = await service.analyze_revenue_trends(sample_revenue_request)
        
        # Check response structure
        assert hasattr(result, 'current_revenue')
        assert hasattr(result, 'previous_period_revenue')
        assert hasattr(result, 'growth_rate')
        assert hasattr(result, 'trend_direction')
        assert hasattr(result, 'forecast_data')
        assert hasattr(result, 'key_insights')
        assert hasattr(result, 'recommendations')
        
        # Check data types
        assert isinstance(result.current_revenue, Decimal)
        assert isinstance(result.previous_period_revenue, Decimal)
        assert isinstance(result.growth_rate, Decimal)
        assert isinstance(result.trend_direction, str)
        assert isinstance(result.forecast_data, list)
        assert isinstance(result.key_insights, list)
        assert isinstance(result.recommendations, list)
        
        # Check values are reasonable
        assert result.current_revenue > 0
        assert result.previous_period_revenue > 0
        assert result.trend_direction in ["up", "down", "stable"]
        assert len(result.key_insights) > 0
        assert len(result.recommendations) > 0
    
    @pytest.mark.asyncio
    async def test_analyze_revenue_trends_without_forecast(self, service):
        """Test revenue trends analysis without forecasting."""
        request = RevenueAnalysisRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            analysis_type="monthly",
            include_forecast=False,
            forecast_periods=30
        )
        
        result = await service.analyze_revenue_trends(request)
        
        # Forecast data should be None when not requested
        assert result.forecast_data is None
        assert result.current_revenue > 0
        assert result.previous_period_revenue > 0
    
    @pytest.mark.asyncio
    async def test_get_customer_analytics_success(self, service, sample_customer_request):
        """Test successful customer analytics generation."""
        result = await service.get_customer_analytics(sample_customer_request)
        
        # Check response structure
        assert hasattr(result, 'customer_count')
        assert hasattr(result, 'total_lifetime_value')
        assert hasattr(result, 'average_lifetime_value')
        assert hasattr(result, 'churn_rate')
        assert hasattr(result, 'retention_rate')
        assert hasattr(result, 'segment_breakdown')
        assert hasattr(result, 'predictions')
        assert hasattr(result, 'insights')
        
        # Check data types
        assert isinstance(result.customer_count, int)
        assert isinstance(result.total_lifetime_value, Decimal)
        assert isinstance(result.average_lifetime_value, Decimal)
        assert isinstance(result.churn_rate, (float, Decimal))
        assert isinstance(result.retention_rate, (float, Decimal))
        assert isinstance(result.segment_breakdown, list)
        assert isinstance(result.predictions, dict)
        assert isinstance(result.insights, list)
        
        # Check values are reasonable
        assert result.customer_count > 0
        assert result.total_lifetime_value >= 0
        assert result.average_lifetime_value >= 0
        assert 0 <= result.churn_rate <= 1
        assert 0 <= result.retention_rate <= 1
        assert len(result.insights) > 0
    
    @pytest.mark.asyncio
    async def test_get_customer_analytics_without_predictions(self, service):
        """Test customer analytics without ML predictions."""
        request = CustomerAnalyticsRequest(
            customer_id=None,
            segment=None,
            analysis_type="segment",
            include_predictions=False
        )
        
        result = await service.get_customer_analytics(request)
        
        # Predictions should be None when not requested
        assert result.predictions is None
        assert result.customer_count > 0
        assert result.total_lifetime_value >= 0
    
    @pytest.mark.asyncio
    async def test_calculate_roi_success(self, service, sample_roi_request):
        """Test successful ROI calculation."""
        result = await service.calculate_roi(sample_roi_request)
        
        # Check response structure
        assert hasattr(result, 'total_investment')
        assert hasattr(result, 'total_return')
        assert hasattr(result, 'roi_percentage')
        assert hasattr(result, 'payback_period')
        assert hasattr(result, 'campaign_performance')
        assert hasattr(result, 'comparison_data')
        assert hasattr(result, 'recommendations')
        
        # Check data types
        assert isinstance(result.total_investment, Decimal)
        assert isinstance(result.total_return, Decimal)
        assert isinstance(result.roi_percentage, Decimal)
        assert isinstance(result.payback_period, int) or result.payback_period is None
        assert isinstance(result.campaign_performance, list)
        assert isinstance(result.comparison_data, dict) or result.comparison_data is None
        assert isinstance(result.recommendations, list)
        
        # Check values are reasonable
        assert result.total_investment > 0
        assert result.total_return > 0
        assert result.roi_percentage >= 0
        assert len(result.campaign_performance) > 0
        assert len(result.recommendations) > 0
    
    @pytest.mark.asyncio
    async def test_calculate_roi_without_comparison(self, service):
        """Test ROI calculation without historical comparison."""
        request = ROIAnalysisRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            campaign_id=None,
            include_comparison=False
        )
        
        result = await service.calculate_roi(request)
        
        # Comparison data should be None when not requested
        assert result.comparison_data is None
        assert result.total_investment > 0
        assert result.total_return > 0
    
    @pytest.mark.asyncio
    async def test_generate_business_report_success(self, service, sample_report_request):
        """Test successful business report generation."""
        result = await service.generate_business_report(sample_report_request)
        
        # Check response structure
        assert hasattr(result, 'report_id')
        assert hasattr(result, 'report_name')
        assert hasattr(result, 'report_url')
        assert hasattr(result, 'generated_at')
        assert hasattr(result, 'status')
        assert hasattr(result, 'summary')
        assert hasattr(result, 'charts')
        
        # Check data types
        assert isinstance(result.report_id, (str, UUID))
        assert isinstance(result.report_name, str)
        assert isinstance(result.report_url, str) or result.report_url is None
        assert isinstance(result.generated_at, datetime)
        assert isinstance(result.status, str)
        assert isinstance(result.summary, dict)
        assert isinstance(result.charts, list) or result.charts is None
        
        # Check values are reasonable
        assert result.report_id is not None
        assert len(result.report_name) > 0
        assert result.status in ["completed", "failed", "processing"]
        assert "executive_summary" in result.summary
        assert "key_metrics" in result.summary
    
    @pytest.mark.asyncio
    async def test_generate_business_report_without_charts(self, service):
        """Test business report generation without charts."""
        request = BusinessReportRequest(
            report_type="monthly",
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            include_charts=False,
            format="json"
        )
        
        result = await service.generate_business_report(request)
        
        # Charts should be None when not requested
        assert result.charts is None
        assert result.report_id is not None
        assert result.status == "completed"
    
    def test_ml_models_initialization(self, service):
        """Test ML models are properly initialized."""
        assert hasattr(service, 'ml_models')
        assert 'revenue_forecast' in service.ml_models
        assert 'customer_segmentation' in service.ml_models
        assert 'churn_prediction' in service.ml_models
    
    def test_cache_initialization(self, service):
        """Test cache is properly initialized."""
        assert hasattr(service, 'cache')
        assert isinstance(service.cache, dict)
    
    def test_logger_initialization(self, service):
        """Test logger is properly initialized."""
        assert hasattr(service, 'logger')
        assert service.logger is not None
    
    @pytest.mark.asyncio
    async def test_mock_data_generation(self, service):
        """Test mock data generation methods."""
        # Test sales data generation
        sales_data = service._generate_mock_sales_data(
            SalesDashboardRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31)
            )
        )
        assert 'transactions' in sales_data
        assert 'period' in sales_data
        assert len(sales_data['transactions']) > 0
        
        # Test revenue data generation
        revenue_data = service._generate_mock_revenue_data(
            RevenueAnalysisRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                analysis_type="monthly"
            )
        )
        assert 'current_revenue' in revenue_data
        assert 'previous_revenue' in revenue_data
        assert 'historical_data' in revenue_data
        
        # Test customer data generation
        customer_data = service._generate_mock_customer_data(
            CustomerAnalyticsRequest(analysis_type="segment")
        )
        assert 'customers' in customer_data
        assert len(customer_data['customers']) > 0
        
        # Test ROI data generation
        roi_data = service._generate_mock_roi_data(
            ROIAnalysisRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31)
            )
        )
        assert 'total_investment' in roi_data
        assert 'total_return' in roi_data
        assert 'campaign_performance' in roi_data
    
    def test_revenue_trend_calculation(self, service):
        """Test revenue trend calculation."""
        transactions = [
            {'date': date(2024, 12, 1), 'revenue': Decimal('1000')},
            {'date': date(2024, 12, 2), 'revenue': Decimal('1200')},
            {'date': date(2024, 12, 3), 'revenue': Decimal('1500')}
        ]
        
        trend = service._calculate_revenue_trend(transactions)
        
        assert isinstance(trend, list)
        assert len(trend) == 3
        assert all('date' in item and 'revenue' in item for item in trend)
        assert trend[0]['revenue'] == 1000.0
        assert trend[1]['revenue'] == 1200.0
        assert trend[2]['revenue'] == 1500.0
    
    def test_top_products_calculation(self, service):
        """Test top products calculation."""
        transactions = [
            {'product_id': 'product_1', 'revenue': Decimal('1000'), 'quantity': 5},
            {'product_id': 'product_2', 'revenue': Decimal('2000'), 'quantity': 10},
            {'product_id': 'product_3', 'revenue': Decimal('500'), 'quantity': 2}
        ]
        
        top_products = service._get_top_products(transactions)
        
        assert isinstance(top_products, list)
        assert len(top_products) == 3
        assert top_products[0]['product_id'] == 'product_2'  # Highest revenue
        assert top_products[0]['revenue'] == 2000.0
        assert top_products[0]['quantity'] == 10
    
    def test_customer_segments_calculation(self, service):
        """Test customer segments calculation."""
        transactions = [
            {'customer_id': 'customer_1', 'revenue': Decimal('1000')},
            {'customer_id': 'customer_2', 'revenue': Decimal('500')},
            {'customer_id': 'customer_3', 'revenue': Decimal('2000')},
            {'customer_id': 'customer_4', 'revenue': Decimal('300')}
        ]
        
        segments = service._get_customer_segments(transactions)
        
        assert isinstance(segments, list)
        assert len(segments) == 3  # high_value, medium_value, low_value
        assert all('segment' in item and 'count' in item for item in segments)
        
        # Check segment counts
        segment_counts = {item['segment']: item['count'] for item in segments}
        assert segment_counts['high_value'] == 1  # customer_3
        assert segment_counts['medium_value'] == 1  # customer_1
        assert segment_counts['low_value'] == 2  # customer_2, customer_4
    
    def test_insights_generation(self, service):
        """Test insights generation methods."""
        # Test revenue insights
        insights = service._generate_revenue_insights(
            Decimal('50000'), Decimal('45000'), Decimal('11.11')
        )
        assert isinstance(insights, list)
        assert len(insights) > 0
        assert all(isinstance(insight, str) for insight in insights)
        
        # Test revenue recommendations
        recommendations = service._generate_revenue_recommendations(
            Decimal('11.11'), "up"
        )
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert all(isinstance(rec, str) for rec in recommendations)
        
        # Test customer insights
        customers = [
            {'lifetime_value': Decimal('2000'), 'last_order': date.today() - timedelta(days=10)}
        ]
        customer_insights = service._generate_customer_insights(customers, 0.1, 0.9)
        assert isinstance(customer_insights, list)
        assert len(customer_insights) > 0
    
    def test_churn_rate_calculation(self, service):
        """Test churn rate calculation."""
        customers = [
            {'last_order': date.today() - timedelta(days=10)},   # Active
            {'last_order': date.today() - timedelta(days=40)},   # Churned
            {'last_order': date.today() - timedelta(days=20)},   # Active
            {'last_order': date.today() - timedelta(days=50)},   # Churned
        ]
        
        churn_rate = service._calculate_churn_rate(customers)
        
        assert isinstance(churn_rate, float)
        assert 0 <= churn_rate <= 1
        assert churn_rate == 0.5  # 2 out of 4 customers churned
    
    def test_customer_segment_breakdown(self, service):
        """Test customer segment breakdown calculation."""
        customers = [
            {'customer_id': 'c1', 'lifetime_value': Decimal('3000'), 'segment': 'high_value'},
            {'customer_id': 'c2', 'lifetime_value': Decimal('1000'), 'segment': 'medium_value'},
            {'customer_id': 'c3', 'lifetime_value': Decimal('500'), 'segment': 'low_value'},
            {'customer_id': 'c4', 'lifetime_value': Decimal('2500'), 'segment': 'high_value'},
        ]
        
        breakdown = service._get_customer_segment_breakdown(customers)
        
        assert isinstance(breakdown, list)
        assert len(breakdown) == 3
        
        # Check segment data
        segment_data = {item['segment']: item for item in breakdown}
        assert segment_data['high_value']['count'] == 2
        assert segment_data['high_value']['total_value'] == 5500.0
        assert segment_data['high_value']['average_value'] == 2750.0
        
        assert segment_data['medium_value']['count'] == 1
        assert segment_data['medium_value']['total_value'] == 1000.0
        
        assert segment_data['low_value']['count'] == 1
        assert segment_data['low_value']['total_value'] == 500.0
    
    def test_payback_period_calculation(self, service):
        """Test payback period calculation."""
        monthly_returns = [Decimal('1000'), Decimal('1200'), Decimal('1500'), Decimal('1800')]
        total_investment = Decimal('5000')
        
        payback_period = service._calculate_payback_period(monthly_returns, total_investment)
        
        assert isinstance(payback_period, int)
        assert payback_period == 4  # 1000 + 1200 + 1500 + 1800 = 5500 > 5000
    
    def test_roi_comparison_generation(self, service):
        """Test ROI comparison data generation."""
        historical_roi = [120.0, 135.0, 150.0, 145.0, 160.0]
        
        comparison = service._generate_roi_comparison(historical_roi)
        
        assert isinstance(comparison, dict)
        assert 'average_historical_roi' in comparison
        assert 'best_performance' in comparison
        assert 'worst_performance' in comparison
        assert 'trend' in comparison
        
        assert comparison['average_historical_roi'] == 142.0
        assert comparison['best_performance'] == 160.0
        assert comparison['worst_performance'] == 120.0
        assert comparison['trend'] == 'improving'
    
    def test_roi_recommendations_generation(self, service):
        """Test ROI recommendations generation."""
        recommendations = service._generate_roi_recommendations(Decimal('150.0'), 6)
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        assert all(isinstance(rec, str) for rec in recommendations)
    
    @pytest.mark.asyncio
    async def test_report_data_generation(self, service):
        """Test report data generation."""
        request = BusinessReportRequest(
            report_type="monthly",
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            include_charts=True,
            format="json"
        )
        
        report_data = await service._generate_report_data(request)
        
        assert isinstance(report_data, dict)
        assert 'report_type' in report_data
        assert 'period' in report_data
        assert 'metrics' in report_data
        assert 'charts_data' in report_data
    
    @pytest.mark.asyncio
    async def test_report_charts_generation(self, service):
        """Test report charts generation."""
        report_data = {
            'charts_data': {
                'revenue_trend': [1000, 1200, 1500, 1800, 2000],
                'customer_segments': {'high': 200, 'medium': 500, 'low': 300}
            }
        }
        
        charts = await service._generate_report_charts(report_data)
        
        assert isinstance(charts, list)
        assert len(charts) == 2  # Revenue trend + customer segments
        
        # Check chart structure
        for chart in charts:
            assert 'type' in chart
            assert 'title' in chart
            assert 'data' in chart
            # Different chart types have different axis structures
            if chart['type'] == 'line':
                assert 'x_axis' in chart
                assert 'y_axis' in chart
            elif chart['type'] == 'pie':
                assert 'labels' in chart
    
    def test_report_summary_creation(self, service):
        """Test report summary creation."""
        report_data = {
            'period': '2024-12-01 to 2024-12-31',
            'metrics': {
                'total_revenue': 50000,
                'total_customers': 1000,
                'growth_rate': 15.5
            }
        }
        
        summary = service._create_report_summary(report_data)
        
        assert isinstance(summary, dict)
        assert 'executive_summary' in summary
        assert 'key_metrics' in summary
        assert 'recommendations' in summary
        assert 'next_steps' in summary
        
        assert summary['key_metrics'] == report_data['metrics']
        assert len(summary['recommendations']) > 0
        assert len(summary['next_steps']) > 0


class TestPlatformBIServiceErrorHandling:
    """Test error handling in Platform BI Service."""
    
    @pytest.fixture
    def service(self):
        """Create a test service instance."""
        return PlatformBIService()
    
    @pytest.mark.asyncio
    async def test_sales_dashboard_error_handling(self, service):
        """Test error handling in sales dashboard."""
        # Test with invalid request
        invalid_request = SalesDashboardRequest(
            start_date=date(2024, 12, 31),
            end_date=date(2024, 12, 1),  # End before start
            currency="USD"
        )
        
        # Should not raise exception, but handle gracefully
        result = await service.get_sales_dashboard(invalid_request)
        assert hasattr(result, 'total_revenue')
    
    @pytest.mark.asyncio
    async def test_revenue_analysis_error_handling(self, service):
        """Test error handling in revenue analysis."""
        # Test with invalid analysis type - should raise ValidationError
        with pytest.raises(ValidationError):
            RevenueAnalysisRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                analysis_type="invalid_type",
                include_forecast=False
            )
    
    @pytest.mark.asyncio
    async def test_customer_analytics_error_handling(self, service):
        """Test error handling in customer analytics."""
        # Test with invalid analysis type - should raise ValidationError
        with pytest.raises(ValidationError):
            CustomerAnalyticsRequest(
                analysis_type="invalid_type",
                include_predictions=False
            )
    
    @pytest.mark.asyncio
    async def test_roi_analysis_error_handling(self, service):
        """Test error handling in ROI analysis."""
        # Test with invalid date range
        invalid_request = ROIAnalysisRequest(
            start_date=date(2024, 12, 31),
            end_date=date(2024, 12, 1),  # End before start
            include_comparison=False
        )
        
        # Should not raise exception, but handle gracefully
        result = await service.calculate_roi(invalid_request)
        assert hasattr(result, 'total_investment')
    
    @pytest.mark.asyncio
    async def test_business_report_error_handling(self, service):
        """Test error handling in business report generation."""
        # Test with invalid report type - should raise ValidationError
        with pytest.raises(ValidationError):
            BusinessReportRequest(
                report_type="",
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                include_charts=False,
                format="json"
            )


if __name__ == "__main__":
    pytest.main([__file__])
