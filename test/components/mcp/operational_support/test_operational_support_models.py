"""
Tests for Operational Support Models
"""

import pytest
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from pydantic import ValidationError

from components.mcp.operational_support.models import (
    InventoryStatus,
    InventoryAlert,
    LogisticsOptimization,
    SupplierPerformance,
    OrderFulfillment,
    QualityControl,
    InventoryUpdate,
    SupplierUpdate,
    OrderUpdate,
    QualityUpdate,
    InventoryStatusResponse,
    LogisticsOptimizationResponse,
    SupplierPerformanceResponse,
    OrderFulfillmentResponse,
    QualityControlResponse,
)


class TestInventoryStatus:
    """Test cases for InventoryStatus model."""
    
    def test_valid_inventory_status(self):
        """Test creating a valid inventory status."""
        inventory = InventoryStatus(
            product_id="PROD_001",
            quantity_available=100,
            quantity_reserved=10,
            reorder_point=20,
            reorder_quantity=50,
            unit_cost=Decimal("25.99")
        )
        
        assert inventory.product_id == "PROD_001"
        assert inventory.quantity_available == 100
        assert inventory.quantity_reserved == 10
        assert inventory.reorder_point == 20
        assert inventory.reorder_quantity == 50
        assert inventory.unit_cost == Decimal("25.99")
        assert inventory.total_quantity == 110
        assert inventory.needs_reorder == False
    
    def test_low_stock_scenario(self):
        """Test low stock scenario."""
        inventory = InventoryStatus(
            product_id="PROD_002",
            quantity_available=15,
            quantity_reserved=5,
            reorder_point=20,
            reorder_quantity=50,
            unit_cost=Decimal("15.50")
        )
        
        assert inventory.needs_reorder == True
        assert inventory.total_quantity == 20
    
    def test_out_of_stock_scenario(self):
        """Test out of stock scenario."""
        inventory = InventoryStatus(
            product_id="PROD_003",
            quantity_available=0,
            quantity_reserved=0,
            reorder_point=10,
            reorder_quantity=30,
            unit_cost=Decimal("12.99")
        )
        
        assert inventory.needs_reorder == True
        assert inventory.total_quantity == 0
    
    def test_negative_quantity_validation(self):
        """Test validation of negative quantities."""
        with pytest.raises(ValidationError):
            InventoryStatus(
                product_id="PROD_004",
                quantity_available=-10,  # Should fail
                quantity_reserved=5,
                reorder_point=20,
                reorder_quantity=50
            )
    
    def test_negative_reorder_point_validation(self):
        """Test validation of negative reorder point."""
        with pytest.raises(ValidationError):
            InventoryStatus(
                product_id="PROD_005",
                quantity_available=100,
                quantity_reserved=10,
                reorder_point=-5,  # Should fail
                reorder_quantity=50
            )


class TestInventoryAlert:
    """Test cases for InventoryAlert model."""
    
    def test_valid_alert(self):
        """Test creating a valid inventory alert."""
        alert = InventoryAlert(
            product_id="PROD_001",
            alert_type="low_stock",
            severity="high",
            message="Low stock alert for PROD_001",
            current_value=5,
            threshold_value=20
        )
        
        assert alert.product_id == "PROD_001"
        assert alert.alert_type == "low_stock"
        assert alert.severity == "high"
        assert alert.message == "Low stock alert for PROD_001"
        assert alert.current_value == 5
        assert alert.threshold_value == 20
        assert alert.is_resolved == False
        assert alert.resolved_at is None
    
    def test_invalid_severity(self):
        """Test validation of invalid severity."""
        with pytest.raises(ValidationError):
            InventoryAlert(
                product_id="PROD_001",
                alert_type="low_stock",
                severity="invalid",  # Should fail
                message="Test alert",
                current_value=5,
                threshold_value=20
            )
    
    def test_resolved_alert(self):
        """Test creating a resolved alert."""
        resolved_at = datetime.now(timezone.utc)
        alert = InventoryAlert(
            product_id="PROD_002",
            alert_type="out_of_stock",
            severity="critical",
            message="Out of stock alert",
            current_value=0,
            threshold_value=10,
            is_resolved=True,
            resolved_at=resolved_at
        )
        
        assert alert.is_resolved == True
        assert alert.resolved_at == resolved_at


class TestLogisticsOptimization:
    """Test cases for LogisticsOptimization model."""
    
    def test_valid_optimization(self):
        """Test creating a valid logistics optimization."""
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
        assert optimization.estimated_days == 3
        assert optimization.cost_per_kg == Decimal("5.50")
        assert optimization.total_cost == Decimal("27.50")
        assert optimization.confidence_score == 0.95
    
    def test_invalid_estimated_days(self):
        """Test validation of invalid estimated days."""
        with pytest.raises(ValidationError):
            LogisticsOptimization(
                origin_country="US",
                destination_country="CA",
                shipping_method="air",
                estimated_days=0,  # Should fail
                cost_per_kg=Decimal("5.50"),
                total_cost=Decimal("27.50"),
                confidence_score=0.95
            )
    
    def test_invalid_confidence_score(self):
        """Test validation of invalid confidence score."""
        with pytest.raises(ValidationError):
            LogisticsOptimization(
                origin_country="US",
                destination_country="CA",
                shipping_method="air",
                estimated_days=3,
                cost_per_kg=Decimal("5.50"),
                total_cost=Decimal("27.50"),
                confidence_score=1.5  # Should fail
            )


class TestSupplierPerformance:
    """Test cases for SupplierPerformance model."""
    
    def test_valid_supplier_performance(self):
        """Test creating a valid supplier performance."""
        supplier = SupplierPerformance(
            supplier_id=uuid4(),
            supplier_name="Test Supplier",
            performance_rating=Decimal("4.5"),
            orders_fulfilled=100,
            on_time_delivery_rate=0.95,
            quality_score=4.2,
            average_lead_time=5.5,
            cost_efficiency=0.85,
            defect_rate=0.02,
            response_time_hours=2.5,
            total_value=Decimal("50000.00"),
            country="US"
        )
        
        assert supplier.supplier_name == "Test Supplier"
        assert supplier.performance_rating == Decimal("4.5")
        assert supplier.orders_fulfilled == 100
        assert supplier.on_time_delivery_rate == 0.95
        assert supplier.quality_score == 4.2
        assert supplier.country == "US"
    
    def test_invalid_performance_rating(self):
        """Test validation of invalid performance rating."""
        with pytest.raises(ValidationError):
            SupplierPerformance(
                supplier_id=uuid4(),
                supplier_name="Test Supplier",
                performance_rating=Decimal("6.0"),  # Should fail
                orders_fulfilled=100,
                on_time_delivery_rate=0.95,
                quality_score=4.2,
                average_lead_time=5.5,
                cost_efficiency=0.85,
                defect_rate=0.02,
                response_time_hours=2.5,
                total_value=Decimal("50000.00"),
                country="US"
            )
    
    def test_invalid_delivery_rate(self):
        """Test validation of invalid delivery rate."""
        with pytest.raises(ValidationError):
            SupplierPerformance(
                supplier_id=uuid4(),
                supplier_name="Test Supplier",
                performance_rating=Decimal("4.5"),
                orders_fulfilled=100,
                on_time_delivery_rate=1.5,  # Should fail
                quality_score=4.2,
                average_lead_time=5.5,
                cost_efficiency=0.85,
                defect_rate=0.02,
                response_time_hours=2.5,
                total_value=Decimal("50000.00"),
                country="US"
            )


class TestOrderFulfillment:
    """Test cases for OrderFulfillment model."""
    
    def test_valid_order_fulfillment(self):
        """Test creating a valid order fulfillment."""
        order = OrderFulfillment(
            order_id=uuid4(),
            order_number="ORD-001",
            customer_id=uuid4(),
            status="processing",
            total_amount=Decimal("99.99"),
            fulfillment_time_hours=2.5,
            shipping_method="standard",
            delivery_time_days=5,
            customer_satisfaction=4.5
        )
        
        assert order.order_number == "ORD-001"
        assert order.status == "processing"
        assert order.total_amount == Decimal("99.99")
        assert order.fulfillment_time_hours == 2.5
        assert order.shipping_method == "standard"
        assert order.delivery_time_days == 5
        assert order.customer_satisfaction == 4.5
    
    def test_invalid_status(self):
        """Test validation of invalid status."""
        with pytest.raises(ValidationError):
            OrderFulfillment(
                order_id=uuid4(),
                order_number="ORD-001",
                status="invalid_status",  # Should fail
                total_amount=Decimal("99.99")
            )
    
    def test_invalid_amount(self):
        """Test validation of invalid amount."""
        with pytest.raises(ValidationError):
            OrderFulfillment(
                order_id=uuid4(),
                order_number="ORD-001",
                status="processing",
                total_amount=Decimal("-99.99")  # Should fail
            )


class TestQualityControl:
    """Test cases for QualityControl model."""
    
    def test_valid_quality_control(self):
        """Test creating a valid quality control inspection."""
        inspection = QualityControl(
            product_id="PROD_001",
            batch_number="BATCH_001",
            quality_score=Decimal("4.5"),
            defects_found=2,
            inspection_notes="Minor cosmetic issues",
            status="passed",
            inspection_duration_minutes=15.5,
            inspection_type="standard"
        )
        
        assert inspection.product_id == "PROD_001"
        assert inspection.batch_number == "BATCH_001"
        assert inspection.quality_score == Decimal("4.5")
        assert inspection.defects_found == 2
        assert inspection.status == "passed"
        assert inspection.inspection_duration_minutes == 15.5
        assert inspection.inspection_type == "standard"
    
    def test_invalid_quality_score(self):
        """Test validation of invalid quality score."""
        with pytest.raises(ValidationError):
            QualityControl(
                product_id="PROD_001",
                quality_score=Decimal("6.0"),  # Should fail
                defects_found=0,
                status="passed"
            )
    
    def test_invalid_status(self):
        """Test validation of invalid status."""
        with pytest.raises(ValidationError):
            QualityControl(
                product_id="PROD_001",
                quality_score=Decimal("4.5"),
                defects_found=0,
                status="invalid_status"  # Should fail
            )


class TestUpdateModels:
    """Test cases for update models."""
    
    def test_inventory_update(self):
        """Test creating a valid inventory update."""
        update = InventoryUpdate(
            product_id="PROD_001",
            quantity_change=-10,
            reason="order_fulfillment",
            reference_id="ORD-123"
        )
        
        assert update.product_id == "PROD_001"
        assert update.quantity_change == -10
        assert update.reason == "order_fulfillment"
        assert update.reference_id == "ORD-123"
    
    def test_supplier_update(self):
        """Test creating a valid supplier update."""
        update = SupplierUpdate(
            supplier_id=uuid4(),
            performance_rating=Decimal("4.8"),
            lead_time_days=3,
            minimum_order_quantity=50
        )
        
        assert update.performance_rating == Decimal("4.8")
        assert update.lead_time_days == 3
        assert update.minimum_order_quantity == 50
    
    def test_order_update(self):
        """Test creating a valid order update."""
        update = OrderUpdate(
            order_id=uuid4(),
            status="shipped",
            fulfillment_time_hours=1.5,
            shipping_method="express"
        )
        
        assert update.status == "shipped"
        assert update.fulfillment_time_hours == 1.5
        assert update.shipping_method == "express"
    
    def test_quality_update(self):
        """Test creating a valid quality update."""
        update = QualityUpdate(
            inspection_id=uuid4(),
            quality_score=Decimal("4.2"),
            defects_found=1,
            status="passed"
        )
        
        assert update.quality_score == Decimal("4.2")
        assert update.defects_found == 1
        assert update.status == "passed"


class TestResponseModels:
    """Test cases for response models."""
    
    def test_inventory_status_response(self):
        """Test creating a valid inventory status response."""
        inventory_items = [
            InventoryStatus(
                product_id="PROD_001",
                quantity_available=100,
                quantity_reserved=10,
                reorder_point=20,
                reorder_quantity=50
            )
        ]
        
        alerts = [
            InventoryAlert(
                product_id="PROD_002",
                alert_type="low_stock",
                severity="medium",
                message="Low stock alert",
                current_value=15,
                threshold_value=20
            )
        ]
        
        response = InventoryStatusResponse(
            inventory_items=inventory_items,
            total_items=1,
            low_stock_items=0,
            out_of_stock_items=0,
            total_value=Decimal("1000.00"),
            alerts=alerts
        )
        
        assert response.total_items == 1
        assert response.low_stock_items == 0
        assert response.out_of_stock_items == 0
        assert response.total_value == Decimal("1000.00")
        assert len(response.alerts) == 1
    
    def test_logistics_optimization_response(self):
        """Test creating a valid logistics optimization response."""
        optimizations = [
            LogisticsOptimization(
                origin_country="US",
                destination_country="CA",
                shipping_method="air",
                estimated_days=3,
                cost_per_kg=Decimal("5.50"),
                total_cost=Decimal("27.50"),
                confidence_score=0.95
            )
        ]
        
        response = LogisticsOptimizationResponse(
            optimizations=optimizations,
            total_optimizations=1,
            potential_savings=Decimal("10.00"),
            average_improvement=15.5
        )
        
        assert response.total_optimizations == 1
        assert response.potential_savings == Decimal("10.00")
        assert response.average_improvement == 15.5
    
    def test_supplier_performance_response(self):
        """Test creating a valid supplier performance response."""
        suppliers = [
            SupplierPerformance(
                supplier_id=uuid4(),
                supplier_name="Test Supplier",
                performance_rating=Decimal("4.5"),
                orders_fulfilled=100,
                on_time_delivery_rate=0.95,
                quality_score=4.2,
                average_lead_time=5.5,
                cost_efficiency=0.85,
                defect_rate=0.02,
                response_time_hours=2.5,
                total_value=Decimal("50000.00"),
                country="US"
            )
        ]
        
        response = SupplierPerformanceResponse(
            suppliers=suppliers,
            total_suppliers=1,
            average_performance=4.5,
            top_performers=[suppliers[0].supplier_id],
            underperformers=[]
        )
        
        assert response.total_suppliers == 1
        assert response.average_performance == 4.5
        assert len(response.top_performers) == 1
        assert len(response.underperformers) == 0
    
    def test_order_fulfillment_response(self):
        """Test creating a valid order fulfillment response."""
        orders = [
            OrderFulfillment(
                order_id=uuid4(),
                order_number="ORD-001",
                status="delivered",
                total_amount=Decimal("99.99"),
                fulfillment_time_hours=2.5,
                delivery_time_days=5,
                customer_satisfaction=4.5
            )
        ]
        
        response = OrderFulfillmentResponse(
            orders=orders,
            total_orders=1,
            pending_orders=0,
            completed_orders=1,
            average_fulfillment_time=2.5,
            on_time_delivery_rate=1.0
        )
        
        assert response.total_orders == 1
        assert response.pending_orders == 0
        assert response.completed_orders == 1
        assert response.average_fulfillment_time == 2.5
        assert response.on_time_delivery_rate == 1.0
    
    def test_quality_control_response(self):
        """Test creating a valid quality control response."""
        inspections = [
            QualityControl(
                product_id="PROD_001",
                quality_score=Decimal("4.5"),
                defects_found=0,
                status="passed"
            )
        ]
        
        response = QualityControlResponse(
            inspections=inspections,
            total_inspections=1,
            passed_inspections=1,
            failed_inspections=0,
            average_quality_score=4.5,
            defect_rate=0.0
        )
        
        assert response.total_inspections == 1
        assert response.passed_inspections == 1
        assert response.failed_inspections == 0
        assert response.average_quality_score == 4.5
        assert response.defect_rate == 0.0


class TestModelSerialization:
    """Test cases for model serialization."""
    
    def test_inventory_status_serialization(self):
        """Test serialization of inventory status."""
        inventory = InventoryStatus(
            product_id="PROD_001",
            quantity_available=100,
            quantity_reserved=10,
            reorder_point=20,
            reorder_quantity=50,
            unit_cost=Decimal("25.99")
        )
        
        data = inventory.model_dump()
        assert isinstance(data, dict)
        assert data["product_id"] == "PROD_001"
        assert data["quantity_available"] == 100
        assert data["unit_cost"] == 25.99
    
    def test_logistics_optimization_serialization(self):
        """Test serialization of logistics optimization."""
        optimization = LogisticsOptimization(
            origin_country="US",
            destination_country="CA",
            shipping_method="air",
            estimated_days=3,
            cost_per_kg=Decimal("5.50"),
            total_cost=Decimal("27.50"),
            confidence_score=0.95
        )
        
        data = optimization.model_dump()
        assert isinstance(data, dict)
        assert data["origin_country"] == "US"
        assert data["shipping_method"] == "air"
        assert data["confidence_score"] == 0.95
    
    def test_response_model_serialization(self):
        """Test serialization of response models."""
        inventory_items = [
            InventoryStatus(
                product_id="PROD_001",
                quantity_available=100,
                quantity_reserved=10,
                reorder_point=20,
                reorder_quantity=50
            )
        ]
        
        response = InventoryStatusResponse(
            inventory_items=inventory_items,
            total_items=1,
            low_stock_items=0,
            out_of_stock_items=0,
            total_value=Decimal("1000.00"),
            alerts=[]
        )
        
        data = response.model_dump()
        assert isinstance(data, dict)
        assert data["total_items"] == 1
        assert data["total_value"] == 1000.0
        assert len(data["inventory_items"]) == 1
