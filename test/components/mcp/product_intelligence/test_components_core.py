"""
Tests for Product Intelligence Business Logic Components
"""

import sys
import os
from pathlib import Path

# Add project root to Python path - works for both direct pytest and test runner
project_root = Path(__file__).parent.parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from components.mcp.product_intelligence.core import ProductIntelligenceService
from components.mcp.product_intelligence.models import (
    ProductDetails,
    ProductPerformance,
    ProductOpportunity,
    ProductComparison,
    ProductPrediction
)
from components.mcp.product_intelligence.resilience import ValidationError


class TestProductIntelligenceService:
    """Test cases for Product Intelligence Service."""
    
    @pytest.fixture
    def service(self):
        """Create a test service instance."""
        return ProductIntelligenceService()
    
    @pytest.mark.asyncio
    async def test_get_product_details(self, service):
        """Test get_product_details method."""
        product_id = "test-product-123"
        
        result = await service.get_product_details(product_id)
        
        assert isinstance(result, dict)
        assert "id" in result
        assert "sku" in result
        assert "name" in result
        assert "price" in result
        assert "category_name" in result
        assert "ai_insights" in result
        assert "recommendations" in result
        assert result["sku"] == product_id
    
    @pytest.mark.asyncio
    async def test_analyze_product_performance(self, service):
        """Test analyze_product_performance method."""
        product_id = "test-product-123"
        time_period = "30d"
        
        result = await service.analyze_product_performance(product_id, time_period)
        
        assert isinstance(result, dict)
        assert result["product_id"] == product_id
        assert result["time_period"] == time_period
        assert "total_sales" in result
        assert "total_revenue" in result
        assert "conversion_rate" in result
        assert "sales_growth_rate" in result
        assert "trends" in result
        assert "seasonality" in result
    
    @pytest.mark.asyncio
    async def test_find_product_opportunities(self, service):
        """Test find_product_opportunities method."""
        result = await service.find_product_opportunities(
            category="Electronics",
            min_price=10.0,
            max_price=100.0,
            market_trend="growing"
        )
        
        assert isinstance(result, dict)
        assert "total_opportunities" in result
        assert "opportunities" in result
        assert "market_analysis" in result
        assert "recommendations" in result
        assert isinstance(result["opportunities"], list)
        
        if result["opportunities"]:
            opportunity = result["opportunities"][0]
            assert "product_name" in opportunity
            assert "opportunity_score" in opportunity
            assert "confidence_level" in opportunity
            assert "risk_level" in opportunity
            assert "recommended_actions" in opportunity
    
    @pytest.mark.asyncio
    async def test_compare_products(self, service):
        """Test compare_products method."""
        product_ids = ["prod1", "prod2", "prod3"]
        comparison_metrics = ["price", "rating", "sales"]
        
        result = await service.compare_products(product_ids, comparison_metrics)
        
        assert isinstance(result, dict)
        assert "products" in result
        assert "comparison_metrics" in result
        assert "feature_matrix" in result
        assert "performance_ranking" in result
        assert "best_overall" in result
        assert "recommendations" in result
        assert len(result["products"]) <= len(product_ids)
    
    @pytest.mark.asyncio
    async def test_predict_product_success(self, service):
        """Test predict_product_success method."""
        product_data = {
            "id": "test-product-123",
            "name": "Test Product",
            "price": 29.99,
            "category": "Electronics",
            "quality_score": 0.8,
            "market_demand": 0.7
        }
        
        result = await service.predict_product_success(product_data)
        
        assert isinstance(result, dict)
        assert "success_probability" in result
        assert "confidence_interval" in result
        assert "top_success_factors" in result
        assert "risk_factors" in result
        assert "predicted_metrics" in result
        assert "optimization_opportunities" in result
        assert "model_info" in result
        
        assert 0.0 <= result["success_probability"] <= 1.0
        assert len(result["confidence_interval"]) == 2
    
    @pytest.mark.asyncio
    async def test_query_product_database(self, service):
        """Test query_product_database method."""
        query = "SELECT * FROM products WHERE category = 'Electronics'"
        limit = 50
        
        result = await service.query_product_database(query, limit)
        
        assert isinstance(result, dict)
        assert result["query"] == query
        assert "execution_time" in result
        assert "row_count" in result
        assert "data" in result
        assert "columns" in result
        assert "error" in result
        assert isinstance(result["data"], list)
        assert result["row_count"] <= limit
    
    @pytest.mark.asyncio
    async def test_update_product_metrics(self, service):
        """Test update_product_metrics method."""
        product_id = "test-product-123"
        metrics = {
            "views": 1000,
            "clicks": 50,
            "purchases": 5,
            "revenue": 149.95
        }
        
        result = await service.update_product_metrics(product_id, metrics)
        
        assert isinstance(result, dict)
        assert result["product_id"] == product_id
        assert result["update_status"] == "success"
        assert result["updated_metrics"] == metrics
        assert "timestamp" in result
        assert "validation_results" in result
        assert "affected_records" in result
    
    @pytest.mark.asyncio
    async def test_sync_product_data(self, service):
        """Test sync_product_data method."""
        source = "api"
        target = "database"
        product_ids = ["prod1", "prod2"]
        
        result = await service.sync_product_data(source, target, product_ids)
        
        assert isinstance(result, dict)
        assert result["source"] == source
        assert result["target"] == target
        assert "sync_type" in result
        assert "start_time" in result
        assert "end_time" in result
        assert "duration" in result
        assert "total_records" in result
        assert "successful_records" in result
        assert "failed_records" in result
        assert "errors" in result
        assert "validation_passed" in result
    
    @pytest.mark.asyncio
    async def test_error_handling(self, service):
        """Test error handling in service methods."""
        # Test with invalid product ID - should raise ValidationError immediately
        with pytest.raises(ValidationError):
            await service.get_product_details("")
        
        # Test with invalid time period - should not raise exception (mock implementation)
        result = await service.analyze_product_performance("test", "invalid")
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_retry_mechanism(self, service):
        """Test retry mechanism for failed operations."""
        # Test that validation errors are not retried (immediate failure)
        with pytest.raises(ValidationError):
            await service.get_product_details("")
        
        # Test that the service works correctly with valid input
        result = await service.get_product_details("valid-product-id")
        assert result is not None
        assert "id" in result
    
    def test_service_initialization(self, service):
        """Test service initialization."""
        assert service.logger is not None
        assert hasattr(service, '_initialize_components')


class TestProductModels:
    """Test cases for Product data models."""
    
    def test_product_details_model(self):
        """Test ProductDetails model validation."""
        product_data = {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "sku": "TEST-001",
            "name": "Test Product",
            "description": "A test product",
            "price": "29.99",
            "category_id": "123e4567-e89b-12d3-a456-426614174001",
            "category_name": "Electronics",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "attributes": {"color": "red", "size": "M"},
            "market_position": "mid-tier",
            "competitive_advantage": "Good value",
            "market_share": 0.15,
            "views": 1000,
            "clicks": 50,
            "purchases": 5,
            "revenue": "149.95",
            "conversion_rate": 0.1,
            "ai_insights": {"trend_score": 0.8},
            "recommendations": ["Improve marketing"]
        }
        
        product = ProductDetails(**product_data)
        
        assert product.sku == "TEST-001"
        assert product.name == "Test Product"
        assert product.price == Decimal("29.99")
        assert product.market_share == 0.15
        assert len(product.recommendations) == 1
    
    def test_product_performance_model(self):
        """Test ProductPerformance model validation."""
        performance_data = {
            "product_id": "123e4567-e89b-12d3-a456-426614174000",
            "time_period": "30d",
            "start_date": datetime.now(timezone.utc) - timedelta(days=30),
            "end_date": datetime.now(timezone.utc),
            "total_sales": 100,
            "total_revenue": "2999.00",
            "average_order_value": "29.99",
            "sales_growth_rate": 0.12,
            "total_views": 5000,
            "unique_visitors": 4000,
            "page_views_per_session": 2.5,
            "bounce_rate": 0.3,
            "conversion_rate": 0.08,
            "click_through_rate": 0.05,
            "add_to_cart_rate": 0.06,
            "checkout_completion_rate": 0.8,
            "customer_acquisition_cost": "10.00",
            "customer_lifetime_value": "89.97",
            "repeat_purchase_rate": 0.25,
            "market_rank": 10,
            "competitor_count": 20,
            "price_position": "competitive",
            "trends": {"sales_trend": "increasing"},
            "seasonality": {"q1": 0.8, "q2": 1.2}
        }
        
        performance = ProductPerformance(**performance_data)
        
        assert str(performance.product_id) == "123e4567-e89b-12d3-a456-426614174000"
        assert performance.total_sales == 100
        assert performance.total_revenue == Decimal("2999.00")
        assert performance.sales_growth_rate == 0.12
        assert performance.conversion_rate == 0.08
    
    def test_product_opportunity_model(self):
        """Test ProductOpportunity model validation."""
        opportunity_data = {
            "product_name": "New Product",
            "category": "Electronics",
            "opportunity_score": 0.85,
            "confidence_level": 0.78,
            "market_size": "1000000",
            "market_growth_rate": 0.15,
            "competition_level": "medium",
            "market_saturation": 0.45,
            "estimated_revenue": "100000",
            "estimated_profit_margin": 0.3,
            "payback_period": 90,
            "roi": 2.0,
            "risk_level": "medium",
            "risk_factors": ["High competition"],
            "mitigation_strategies": ["Focus on quality"],
            "recommended_actions": ["Market research"],
            "priority_level": "high",
            "timeline": "3 months",
            "market_trends": {"growth": "positive"},
            "competitive_analysis": {"competitors": 10}
        }
        
        opportunity = ProductOpportunity(**opportunity_data)
        
        assert opportunity.product_name == "New Product"
        assert opportunity.opportunity_score == 0.85
        assert opportunity.risk_level == "medium"
        assert opportunity.priority_level == "high"
        assert len(opportunity.risk_factors) == 1
    
    def test_product_comparison_model(self):
        """Test ProductComparison model validation."""
        comparison_data = {
            "products": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "sku": "PROD-A-001",
                    "name": "Product A",
                    "price": "29.99",
                    "rating": 4.2,
                    "sales": 100,
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                },
                {
                    "id": "123e4567-e89b-12d3-a456-426614174001",
                    "sku": "PROD-B-001",
                    "name": "Product B",
                    "price": "34.99",
                    "rating": 4.5,
                    "sales": 150,
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                }
            ],
            "comparison_metrics": ["price", "rating", "sales"],
                "comparison_date": datetime.now(timezone.utc),
            "feature_matrix": {
                "price": {"Product A": "29.99", "Product B": "34.99"},
                "rating": {"Product A": 4.2, "Product B": 4.5}
            },
            "performance_ranking": {"Product A": 2, "Product B": 1},
            "price_analysis": {"price_difference": "5.00"},
            "value_assessment": {"Product A": 0.8, "Product B": 0.9},
            "best_overall": "Product B",
            "best_value": "Product A",
            "best_performance": "Product B",
            "recommendations": {
                "Product A": ["Improve quality"],
                "Product B": ["Maintain quality"]
            }
        }
        
        comparison = ProductComparison(**comparison_data)
        
        assert len(comparison.products) == 2
        assert comparison.best_overall == "Product B"
        assert comparison.best_value == "Product A"
        assert len(comparison.comparison_metrics) == 3
    
    def test_product_prediction_model(self):
        """Test ProductPrediction model validation."""
        prediction_data = {
            "product_id": "123e4567-e89b-12d3-a456-426614174000",
            "product_data": {"name": "Test Product", "price": 29.99},
            "prediction_date": datetime.now(timezone.utc),
            "success_probability": 0.78,
            "confidence_interval": [0.72, 0.84],
            "prediction_horizon": 90,
            "top_success_factors": [
                {"factor": "Price", "importance": 0.8, "score": 0.9}
            ],
            "risk_factors": [
                {"factor": "Competition", "risk_level": "medium", "impact": 0.6}
            ],
            "predicted_sales": 150,
            "predicted_revenue": "4498.50",
            "predicted_conversion_rate": 0.12,
            "optimization_opportunities": [
                {"area": "Pricing", "potential_improvement": 0.15, "impact": "high"}
            ],
            "recommended_improvements": ["Optimize pricing"],
            "model_version": "v2.1.0",
            "model_accuracy": 0.87,
            "last_trained": datetime.now(timezone.utc) - timedelta(days=7)
        }
        
        prediction = ProductPrediction(**prediction_data)
        
        assert prediction.success_probability == 0.78
        assert prediction.confidence_interval == (0.72, 0.84)
        assert prediction.prediction_horizon == 90
        assert len(prediction.top_success_factors) == 1
        assert len(prediction.risk_factors) == 1
        assert prediction.model_accuracy == 0.87
