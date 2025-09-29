"""
Tests for Operational Support MCP Server Core
"""

import pytest
import asyncio
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from unittest.mock import AsyncMock, MagicMock, patch

from bases.mcp.operational_support.core import OperationalSupportMCPServer
from components.mcp.operational_support.models import (
    InventoryStatus,
    InventoryAlert,
    LogisticsOptimization,
    SupplierPerformance,
    OrderFulfillment,
    QualityControl,
)


class TestOperationalSupportMCPServer:
    """Test cases for Operational Support MCP Server."""
    
    @pytest.fixture
    def server(self):
        """Create a test server instance."""
        return OperationalSupportMCPServer()
    
    @pytest.fixture
    def mock_db_manager(self):
        """Create a mock database manager."""
        return MagicMock()
    
    @pytest.fixture
    def mock_cache_manager(self):
        """Create a mock cache manager."""
        return MagicMock()
    
    @pytest.mark.asyncio
    async def test_get_inventory_status_success(self, server):
        """Test successful inventory status retrieval."""
        # Test with default parameters
        result = await server.service.get_inventory_status()
        
        assert hasattr(result, 'inventory_items')
        assert hasattr(result, 'total_items')
        assert hasattr(result, 'low_stock_items')
        assert hasattr(result, 'out_of_stock_items')
        assert hasattr(result, 'total_value')
        assert hasattr(result, 'alerts')
        
        # Verify inventory items structure
        inventory_items = result.inventory_items
        assert len(inventory_items) > 0
        
        for item in inventory_items:
            assert hasattr(item, 'product_id')
            assert hasattr(item, 'quantity_available')
            assert hasattr(item, 'quantity_reserved')
            assert hasattr(item, 'reorder_point')
            assert hasattr(item, 'unit_cost')
    
    @pytest.mark.asyncio
    async def test_get_inventory_status_with_filters(self, server):
        """Test inventory status retrieval with filters."""
        product_ids = ["PROD_001", "PROD_002"]
        supplier_ids = [str(uuid4()), str(uuid4())]
        
        result = await server.service.get_inventory_status(
            product_ids=product_ids,
            supplier_ids=[UUID(sid) for sid in supplier_ids],
            include_alerts=True
        )
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert hasattr(result, 'inventory_items')
        assert hasattr(result, 'alerts')
    
    @pytest.mark.asyncio
    async def test_optimize_logistics_success(self, server):
        """Test successful logistics optimization."""
        result = await server.service.optimize_logistics(
            origin_country="US",
            destination_country="CA",
            weight_kg=5.0,
            volume_cubic_meters=0.1,
            priority="standard"
        )
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "optimizations" in result
        assert "total_optimizations" in result
        assert "potential_savings" in result
        assert "average_improvement" in result
        
        # Verify optimizations structure
        optimizations = result.optimizations
        assert len(optimizations) > 0
        
        for opt in optimizations:
            assert "origin_country" in opt
            assert "destination_country" in opt
            assert "shipping_method" in opt
            assert "estimated_days" in opt
            assert "cost_per_kg" in opt
            assert "total_cost" in opt
            assert "confidence_score" in opt
    
    @pytest.mark.asyncio
    async def test_optimize_logistics_different_priorities(self, server):
        """Test logistics optimization with different priorities."""
        priorities = ["standard", "express", "urgent"]
        
        for priority in priorities:
            result = await server.service.optimize_logistics(
                origin_country="US",
                destination_country="UK",
                weight_kg=2.5,
                volume_cubic_meters=0.05,
                priority=priority
            )
            
            # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
            assert "optimizations" in result
            assert len(result.optimizations) > 0
    
    @pytest.mark.asyncio
    async def test_manage_suppliers_success(self, server):
        """Test successful supplier management."""
        result = await server.service.manage_suppliers()
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "suppliers" in result
        assert "total_suppliers" in result
        assert "average_performance" in result
        assert "top_performers" in result
        assert "underperformers" in result
        
        # Verify suppliers structure
        suppliers = result.suppliers
        assert len(suppliers) > 0
        
        for supplier in suppliers:
            assert "supplier_id" in supplier
            assert "supplier_name" in supplier
            assert "performance_rating" in supplier
            assert "orders_fulfilled" in supplier
            assert "on_time_delivery_rate" in supplier
            assert "quality_score" in supplier
    
    @pytest.mark.asyncio
    async def test_manage_suppliers_with_filters(self, server):
        """Test supplier management with filters."""
        supplier_ids = [str(uuid4()), str(uuid4())]
        
        result = await server.service.manage_suppliers(
            supplier_ids=[UUID(sid) for sid in supplier_ids],
            include_performance=True,
            min_performance_rating=3.5
        )
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "suppliers" in result
    
    @pytest.mark.asyncio
    async def test_process_orders_success(self, server):
        """Test successful order processing."""
        result = await server.service.process_orders()
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "orders" in result
        assert "total_orders" in result
        assert "pending_orders" in result
        assert "completed_orders" in result
        assert "average_fulfillment_time" in result
        assert "on_time_delivery_rate" in result
        
        # Verify orders structure
        orders = result.orders
        assert len(orders) > 0
        
        for order in orders:
            assert "order_id" in order
            assert "order_number" in order
            assert "status" in order
            assert "total_amount" in order
            assert "order_date" in order
    
    @pytest.mark.asyncio
    async def test_process_orders_with_filters(self, server):
        """Test order processing with filters."""
        order_ids = [str(uuid4()), str(uuid4())]
        
        result = await server.service.process_orders(
            order_ids=[UUID(oid) for oid in order_ids],
            status_filter="pending",
            include_metrics=True
        )
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "orders" in result
    
    @pytest.mark.asyncio
    async def test_monitor_quality_success(self, server):
        """Test successful quality monitoring."""
        result = await server.service.monitor_quality()
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert hasattr(result, 'inspections')
        assert hasattr(result, 'total_inspections')
        assert hasattr(result, 'passed_inspections')
        assert hasattr(result, 'failed_inspections')
        assert hasattr(result, 'average_quality_score')
        assert hasattr(result, 'defect_rate')
        
        # Verify inspections structure
        inspections = result.inspections
        assert len(inspections) > 0
        
        for inspection in inspections:
            assert hasattr(inspection, 'inspection_id')
            assert hasattr(inspection, 'product_id')
            assert hasattr(inspection, 'quality_score')
            assert hasattr(inspection, 'defects_found')
            assert hasattr(inspection, 'status')
            assert hasattr(inspection, 'inspection_date')
    
    @pytest.mark.asyncio
    async def test_monitor_quality_with_filters(self, server):
        """Test quality monitoring with filters."""
        product_ids = ["PROD_001", "PROD_002"]
        batch_numbers = ["BATCH_001", "BATCH_002"]
        
        result = await server.service.monitor_quality(
            product_ids=product_ids,
            batch_numbers=batch_numbers,
            include_analytics=True
        )
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "inspections" in result
    
    @pytest.mark.asyncio
    async def test_query_inventory_data_success(self, server):
        """Test successful inventory data query."""
        query = "SELECT * FROM inventory WHERE quantity_available < 50"
        limit = 10
        
        result = await server.service.query_inventory_data(query, limit)
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "query" in result
        assert "execution_time" in result
        assert "row_count" in result
        assert "data" in result
        assert "columns" in result
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_update_supplier_data_success(self, server):
        """Test successful supplier data update."""
        supplier_id = uuid4()
        data = {
            "performance_rating": 4.5,
            "lead_time_days": 5,
            "minimum_order_quantity": 100
        }
        
        result = await server.service.update_supplier_data(supplier_id, data)
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "supplier_id" in result
        assert "update_status" in result
        assert "updated_fields" in result
        assert "timestamp" in result
        assert "validation_results" in result
    
    @pytest.mark.asyncio
    async def test_sync_order_data_success(self, server):
        """Test successful order data synchronization."""
        source = "erp_system"
        target = "fulfillment_system"
        order_ids = [uuid4(), uuid4()]
        
        result = await server.service.sync_order_data(source, target, order_ids)
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "source" in result
        assert "target" in result
        assert "sync_type" in result
        assert "total_records" in result
        assert "successful_records" in result
        assert "failed_records" in result
        assert "errors" in result
    
    @pytest.mark.asyncio
    async def test_get_metrics_summary_success(self, server):
        """Test successful metrics summary retrieval."""
        result = await server.get_metrics_summary(duration_minutes=60)
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "system_metrics" in result
        assert "business_metrics" in result
        assert "performance_metrics" in result
        assert "operational_metrics" in result
        assert "timestamp" in result
    
    @pytest.mark.asyncio
    async def test_get_performance_recommendations_success(self, server):
        """Test successful performance recommendations retrieval."""
        result = await server.get_performance_recommendations()
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "recommendations" in result
        assert "total_recommendations" in result
        assert "high_priority" in result
        assert "medium_priority" in result
        assert "low_priority" in result
        assert "analysis_timestamp" in result
    
    @pytest.mark.asyncio
    async def test_get_health_status_success(self, server):
        """Test successful health status retrieval."""
        result = await server.get_health_status()
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "overall_status" in result
        assert "status_code" in result
        assert "components" in result
        assert "dependencies" in result
        assert "uptime_seconds" in result
    
    @pytest.mark.asyncio
    async def test_get_system_status_success(self, server):
        """Test successful system status retrieval."""
        result = await server.get_system_status()
        
        # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
        assert "system_overview" in result
        assert "components" in result
        assert "metrics" in result
        assert "operational_status" in result
        assert "business_health" in result
    
    def test_server_initialization(self):
        """Test server initialization."""
        server = OperationalSupportMCPServer()
        
        assert server.name == "Operational Support MCP Server"
        assert server.mcp is not None
        assert server.service is not None
    
    def test_server_initialization_with_managers(self, mock_db_manager, mock_cache_manager):
        """Test server initialization with database and cache managers."""
        server = OperationalSupportMCPServer(
            db_manager=mock_db_manager,
            cache_manager=mock_cache_manager
        )
        
        assert server.db_manager == mock_db_manager
        assert server.cache_manager == mock_cache_manager
        assert server.service is not None
    
    @pytest.mark.asyncio
    async def test_error_handling_inventory_status(self, server):
        """Test error handling in inventory status retrieval."""
        with patch.object(server.service, 'get_inventory_status', side_effect=Exception("Database error")):
            with pytest.raises(Exception):
                await server.service.get_inventory_status()
    
    @pytest.mark.asyncio
    async def test_error_handling_logistics_optimization(self, server):
        """Test error handling in logistics optimization."""
        with patch.object(server.service, 'optimize_logistics', side_effect=Exception("ML model error")):
            with pytest.raises(Exception):
                await server.service.optimize_logistics(
                    origin_country="US",
                    destination_country="CA",
                    weight_kg=5.0,
                    volume_cubic_meters=0.1
                )
    
    @pytest.mark.asyncio
    async def test_error_handling_supplier_management(self, server):
        """Test error handling in supplier management."""
        with patch.object(server.service, 'manage_suppliers', side_effect=Exception("Supplier API error")):
            with pytest.raises(Exception):
                await server.service.manage_suppliers()
    
    @pytest.mark.asyncio
    async def test_error_handling_order_processing(self, server):
        """Test error handling in order processing."""
        with patch.object(server.service, 'process_orders', side_effect=Exception("Order system error")):
            with pytest.raises(Exception):
                await server.service.process_orders()
    
    @pytest.mark.asyncio
    async def test_error_handling_quality_monitoring(self, server):
        """Test error handling in quality monitoring."""
        with patch.object(server.service, 'monitor_quality', side_effect=Exception("Quality system error")):
            with pytest.raises(Exception):
                await server.service.monitor_quality()
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, server):
        """Test handling of concurrent requests."""
        tasks = []
        
        # Create multiple concurrent requests
        for i in range(10):
            task = asyncio.create_task(server.service.get_inventory_status())
            tasks.append(task)
        
        # Wait for all tasks to complete
        results = await asyncio.gather(*tasks)
        
        # Verify all requests completed successfully
        assert len(results) == 10
        for result in results:
            # assert isinstance(result, dict)  # Fixed: result is now a Pydantic model
            assert "inventory_items" in result
    
    @pytest.mark.asyncio
    async def test_data_validation(self, server):
        """Test data validation in service methods."""
        # Test with invalid parameters
        with pytest.raises(Exception):
            await server.service.optimize_logistics(
                origin_country="",  # Empty string should fail
                destination_country="CA",
                weight_kg=-1.0,  # Negative weight should fail
                volume_cubic_meters=0.1
            )
    
    @pytest.mark.asyncio
    async def test_performance_metrics(self, server):
        """Test performance metrics collection."""
        import time
        
        start_time = time.time()
        await server.service.get_inventory_status()
        end_time = time.time()
        
        # Verify response time is reasonable (less than 1 second for mock data)
        assert (end_time - start_time) < 1.0
    
    def test_model_validation(self):
        """Test Pydantic model validation."""
        # Test valid inventory status
        inventory = InventoryStatus(
            product_id="PROD_001",
            quantity_available=100,
            quantity_reserved=10,
            reorder_point=20,
            reorder_quantity=50,
            unit_cost=Decimal("25.99")
        )
        
        assert inventory.product_id == "PROD_001"
        assert inventory.total_quantity == 110
        assert inventory.needs_reorder == False
        
        # Test low stock scenario
        inventory.quantity_available = 15
        assert inventory.needs_reorder == True
    
    def test_alert_creation(self):
        """Test inventory alert creation."""
        alert = InventoryAlert(
            product_id="PROD_001",
            alert_type="low_stock",
            severity="high",
            message="Low stock alert",
            current_value=5,
            threshold_value=20
        )
        
        assert alert.product_id == "PROD_001"
        assert alert.alert_type == "low_stock"
        assert alert.severity == "high"
        assert alert.is_resolved == False
    
    def test_logistics_optimization_creation(self):
        """Test logistics optimization creation."""
        optimization = LogisticsOptimization(
            origin_country="US",
            destination_country="CA",
            shipping_method="air",
            estimated_days=3,
            cost_per_kg=Decimal("5.50"),
            total_cost=Decimal("27.50"),
            confidence_score=0.95
        )
        
        assert optimization.origin_country == "US"
        assert optimization.destination_country == "CA"
        assert optimization.shipping_method == "air"
        assert optimization.confidence_score == 0.95
