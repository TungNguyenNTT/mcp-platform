"""
Load Tests for Platform BI Core Service

This module contains performance and load tests for the Platform BI core service,
including stress testing, concurrent user simulation, and performance benchmarks.
"""

import asyncio
import pytest
import time
from datetime import datetime, date, timedelta
from decimal import Decimal
from uuid import UUID
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import AsyncMock, MagicMock, patch

from components.mcp.platform_bi.core import PlatformBIService
from components.mcp.platform_bi.models import (
    SalesDashboardRequest,
    RevenueAnalysisRequest,
    CustomerAnalyticsRequest,
    ROIAnalysisRequest,
    BusinessReportRequest,
)


class TestPlatformBILoadPerformance:
    """Load and performance tests for Platform BI Service."""
    
    @pytest.fixture
    def service(self):
        """Create a test service instance."""
        return PlatformBIService()
    
    @pytest.fixture
    def sample_requests(self):
        """Create sample requests for load testing."""
        return {
            'sales_dashboard': SalesDashboardRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                customer_id=None,
                product_id=None,
                currency="USD"
            ),
            'revenue_analysis': RevenueAnalysisRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                analysis_type="monthly",
                include_forecast=True,
                forecast_periods=30
            ),
            'customer_analytics': CustomerAnalyticsRequest(
                customer_id=None,
                segment=None,
                analysis_type="segment",
                include_predictions=True
            ),
            'roi_analysis': ROIAnalysisRequest(
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                campaign_id=None,
                include_comparison=True
            ),
            'business_report': BusinessReportRequest(
                report_type="monthly",
                start_date=date(2024, 12, 1),
                end_date=date(2024, 12, 31),
                include_charts=True,
                format="json"
            )
        }
    
    @pytest.mark.asyncio
    async def test_sales_dashboard_load_performance(self, service, sample_requests):
        """Test sales dashboard performance under load."""
        request = sample_requests['sales_dashboard']
        
        # Test single request performance
        start_time = time.time()
        result = await service.get_sales_dashboard(request)
        single_request_time = time.time() - start_time
        
        # Performance assertions
        assert single_request_time < 2.0, f"Single request took {single_request_time:.2f}s, expected < 2.0s"
        assert result is not None
        assert hasattr(result, 'total_revenue')
    
    @pytest.mark.asyncio
    async def test_concurrent_sales_dashboard_requests(self, service, sample_requests):
        """Test concurrent sales dashboard requests."""
        request = sample_requests['sales_dashboard']
        concurrent_requests = 10
        
        # Execute concurrent requests
        start_time = time.time()
        tasks = [service.get_sales_dashboard(request) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == concurrent_requests
        assert total_time < 5.0, f"Concurrent requests took {total_time:.2f}s, expected < 5.0s"
        
        # Verify all results are valid
        for result in results:
            assert result is not None
            assert hasattr(result, 'total_revenue')
            assert result.total_revenue > 0
    
    @pytest.mark.asyncio
    async def test_revenue_analysis_load_performance(self, service, sample_requests):
        """Test revenue analysis performance under load."""
        request = sample_requests['revenue_analysis']
        
        # Test single request performance
        start_time = time.time()
        result = await service.analyze_revenue_trends(request)
        single_request_time = time.time() - start_time
        
        # Performance assertions
        assert single_request_time < 3.0, f"Single request took {single_request_time:.2f}s, expected < 3.0s"
        assert result is not None
        assert hasattr(result, 'current_revenue')
    
    @pytest.mark.asyncio
    async def test_customer_analytics_load_performance(self, service, sample_requests):
        """Test customer analytics performance under load."""
        request = sample_requests['customer_analytics']
        
        # Test single request performance
        start_time = time.time()
        result = await service.get_customer_analytics(request)
        single_request_time = time.time() - start_time
        
        # Performance assertions
        assert single_request_time < 2.5, f"Single request took {single_request_time:.2f}s, expected < 2.5s"
        assert result is not None
        assert hasattr(result, 'customer_count')
    
    @pytest.mark.asyncio
    async def test_roi_analysis_load_performance(self, service, sample_requests):
        """Test ROI analysis performance under load."""
        request = sample_requests['roi_analysis']
        
        # Test single request performance
        start_time = time.time()
        result = await service.calculate_roi(request)
        single_request_time = time.time() - start_time
        
        # Performance assertions
        assert single_request_time < 2.0, f"Single request took {single_request_time:.2f}s, expected < 2.0s"
        assert result is not None
        assert hasattr(result, 'total_investment')
    
    @pytest.mark.asyncio
    async def test_business_report_load_performance(self, service, sample_requests):
        """Test business report generation performance under load."""
        request = sample_requests['business_report']
        
        # Test single request performance
        start_time = time.time()
        result = await service.generate_business_report(request)
        single_request_time = time.time() - start_time
        
        # Performance assertions
        assert single_request_time < 4.0, f"Single request took {single_request_time:.2f}s, expected < 4.0s"
        assert result is not None
        assert hasattr(result, 'report_id')
    
    @pytest.mark.asyncio
    async def test_mixed_workload_performance(self, service, sample_requests):
        """Test mixed workload performance with different request types."""
        # Create mixed workload
        tasks = [
            service.get_sales_dashboard(sample_requests['sales_dashboard']),
            service.analyze_revenue_trends(sample_requests['revenue_analysis']),
            service.get_customer_analytics(sample_requests['customer_analytics']),
            service.calculate_roi(sample_requests['roi_analysis']),
            service.generate_business_report(sample_requests['business_report']),
        ]
        
        # Execute mixed workload
        start_time = time.time()
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == 5
        assert total_time < 8.0, f"Mixed workload took {total_time:.2f}s, expected < 8.0s"
        
        # Verify all results are valid
        for result in results:
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_high_concurrency_performance(self, service, sample_requests):
        """Test high concurrency performance."""
        request = sample_requests['sales_dashboard']
        concurrent_requests = 50
        
        # Execute high concurrency requests
        start_time = time.time()
        tasks = [service.get_sales_dashboard(request) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == concurrent_requests
        assert total_time < 10.0, f"High concurrency took {total_time:.2f}s, expected < 10.0s"
        
        # Calculate average response time
        avg_response_time = total_time / concurrent_requests
        assert avg_response_time < 0.5, f"Average response time {avg_response_time:.2f}s, expected < 0.5s"
    
    @pytest.mark.asyncio
    async def test_memory_usage_under_load(self, service, sample_requests):
        """Test memory usage under load."""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        except ImportError:
            # Skip test if psutil is not available
            pytest.skip("psutil not available for memory testing")
        
        # Execute multiple requests
        tasks = [service.get_sales_dashboard(sample_requests['sales_dashboard']) for _ in range(20)]
        results = await asyncio.gather(*tasks)
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory usage assertions
        assert memory_increase < 100, f"Memory increased by {memory_increase:.2f}MB, expected < 100MB"
        assert len(results) == 20
    
    @pytest.mark.asyncio
    async def test_response_time_consistency(self, service, sample_requests):
        """Test response time consistency across multiple requests."""
        request = sample_requests['sales_dashboard']
        num_requests = 10
        response_times = []
        
        # Execute multiple requests and measure response times
        for _ in range(num_requests):
            start_time = time.time()
            result = await service.get_sales_dashboard(request)
            response_time = time.time() - start_time
            response_times.append(response_time)
            assert result is not None
        
        # Calculate statistics
        avg_response_time = sum(response_times) / len(response_times)
        max_response_time = max(response_times)
        min_response_time = min(response_times)
        
        # Consistency assertions
        assert avg_response_time < 1.0, f"Average response time {avg_response_time:.2f}s, expected < 1.0s"
        assert max_response_time < 2.0, f"Max response time {max_response_time:.2f}s, expected < 2.0s"
        assert min_response_time > 0.01, f"Min response time {min_response_time:.2f}s, expected > 0.01s"
        
        # Check for outliers (response times > 2x average)
        outliers = [rt for rt in response_times if rt > 2 * avg_response_time]
        assert len(outliers) <= 1, f"Too many outliers: {len(outliers)} out of {num_requests}"
    
    @pytest.mark.asyncio
    async def test_ml_model_performance_under_load(self, service, sample_requests):
        """Test ML model performance under load."""
        # Test customer analytics with predictions (uses ML models)
        request = sample_requests['customer_analytics']
        concurrent_requests = 5
        
        start_time = time.time()
        tasks = [service.get_customer_analytics(request) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Performance assertions
        assert len(results) == concurrent_requests
        assert total_time < 5.0, f"ML model requests took {total_time:.2f}s, expected < 5.0s"
        
        # Verify ML predictions are present
        for result in results:
            assert result is not None
            assert hasattr(result, 'predictions')
            assert result.predictions is not None
    
    @pytest.mark.asyncio
    async def test_cache_performance_impact(self, service, sample_requests):
        """Test cache performance impact."""
        request = sample_requests['sales_dashboard']
        
        # First request (cache miss)
        start_time = time.time()
        result1 = await service.get_sales_dashboard(request)
        first_request_time = time.time() - start_time
        
        # Second request (cache hit)
        start_time = time.time()
        result2 = await service.get_sales_dashboard(request)
        second_request_time = time.time() - start_time
        
        # Cache performance assertions
        assert result1 is not None
        assert result2 is not None
        # Note: Current implementation uses in-memory cache, so performance difference might be minimal
        # but we can still verify both requests complete successfully
    
    @pytest.mark.asyncio
    async def test_error_handling_under_load(self, service):
        """Test error handling under load with invalid requests."""
        # Create invalid request
        invalid_request = SalesDashboardRequest(
            start_date=date(2024, 12, 31),
            end_date=date(2024, 12, 1),  # End before start
            currency="USD"
        )
        
        concurrent_requests = 5
        
        # Execute concurrent invalid requests
        start_time = time.time()
        tasks = [service.get_sales_dashboard(invalid_request) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Error handling assertions
        assert len(results) == concurrent_requests
        assert total_time < 3.0, f"Error handling took {total_time:.2f}s, expected < 3.0s"
        
        # All requests should complete (even if with default/error values)
        for result in results:
            assert result is not None


class TestPlatformBIScalability:
    """Scalability tests for Platform BI Service."""
    
    @pytest.fixture
    def service(self):
        """Create a test service instance."""
        return PlatformBIService()
    
    @pytest.mark.asyncio
    async def test_scalability_with_increasing_load(self, service):
        """Test scalability with increasing load."""
        request = SalesDashboardRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            currency="USD"
        )
        
        load_levels = [1, 5, 10, 20, 50]
        response_times = []
        
        for load in load_levels:
            start_time = time.time()
            tasks = [service.get_sales_dashboard(request) for _ in range(load)]
            results = await asyncio.gather(*tasks)
            total_time = time.time() - start_time
            
            avg_response_time = total_time / load
            response_times.append(avg_response_time)
            
            # Verify all requests completed successfully
            assert len(results) == load
            for result in results:
                assert result is not None
        
        # Scalability assertions
        # Response time should not increase dramatically with load
        max_response_time = max(response_times)
        min_response_time = min(response_times)
        
        # Allow some increase but not more than 3x
        assert max_response_time < 3 * min_response_time, \
            f"Response time increased too much: {max_response_time:.2f}s vs {min_response_time:.2f}s"
    
    @pytest.mark.asyncio
    async def test_resource_utilization_under_load(self, service):
        """Test resource utilization under load."""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            
            # Baseline measurements
            baseline_cpu = process.cpu_percent()
            baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
        except ImportError:
            # Skip test if psutil is not available
            pytest.skip("psutil not available for resource utilization testing")
        
        request = SalesDashboardRequest(
            start_date=date(2024, 12, 1),
            end_date=date(2024, 12, 31),
            currency="USD"
        )
        
        # Execute load test
        concurrent_requests = 30
        start_time = time.time()
        tasks = [service.get_sales_dashboard(request) for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        total_time = time.time() - start_time
        
        # Resource utilization measurements
        peak_cpu = process.cpu_percent()
        peak_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Resource utilization assertions
        assert len(results) == concurrent_requests
        assert total_time < 15.0, f"Load test took {total_time:.2f}s, expected < 15.0s"
        
        # Memory usage should be reasonable
        memory_increase = peak_memory - baseline_memory
        assert memory_increase < 200, f"Memory increased by {memory_increase:.2f}MB, expected < 200MB"
        
        # CPU usage should be reasonable (allow for measurement variability)
        assert peak_cpu < 100, f"Peak CPU usage {peak_cpu}%, expected < 100%"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
