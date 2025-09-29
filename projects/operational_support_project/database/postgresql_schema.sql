-- Operational Support Database Schema (PostgreSQL)
-- Provides ACID-compliant storage for operational data

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Inventory table
CREATE TABLE inventory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id VARCHAR(255) NOT NULL,
    supplier_id UUID REFERENCES suppliers(id),
    quantity_available INTEGER NOT NULL DEFAULT 0,
    quantity_reserved INTEGER NOT NULL DEFAULT 0,
    reorder_point INTEGER NOT NULL DEFAULT 0,
    reorder_quantity INTEGER NOT NULL DEFAULT 0,
    unit_cost DECIMAL(10,2),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB,
    CONSTRAINT positive_quantity CHECK (quantity_available >= 0),
    CONSTRAINT positive_reserved CHECK (quantity_reserved >= 0),
    CONSTRAINT positive_reorder_point CHECK (reorder_point >= 0),
    CONSTRAINT positive_reorder_quantity CHECK (reorder_quantity >= 0)
);

-- Suppliers table
CREATE TABLE suppliers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    address JSONB,
    performance_rating DECIMAL(3,2),
    lead_time_days INTEGER,
    minimum_order_quantity INTEGER,
    payment_terms VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    supplier_data JSONB,
    CONSTRAINT valid_rating CHECK (performance_rating >= 0 AND performance_rating <= 5),
    CONSTRAINT positive_lead_time CHECK (lead_time_days >= 0),
    CONSTRAINT positive_min_order CHECK (minimum_order_quantity >= 0)
);

-- Orders table
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_number VARCHAR(100) UNIQUE NOT NULL,
    customer_id UUID,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    total_amount DECIMAL(10,2) NOT NULL,
    shipping_address JSONB,
    billing_address JSONB,
    order_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    fulfillment_date TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    order_data JSONB,
    CONSTRAINT positive_amount CHECK (total_amount >= 0),
    CONSTRAINT valid_status CHECK (status IN ('pending', 'processing', 'shipped', 'delivered', 'cancelled', 'returned'))
);

-- Order items table
CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    product_id VARCHAR(255) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT positive_quantity CHECK (quantity > 0),
    CONSTRAINT positive_unit_price CHECK (unit_price >= 0),
    CONSTRAINT positive_total_price CHECK (total_price >= 0)
);

-- Quality control table
CREATE TABLE quality_control (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id VARCHAR(255) NOT NULL,
    batch_number VARCHAR(100),
    inspection_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    inspector_id UUID,
    quality_score DECIMAL(3,2),
    defects_found INTEGER DEFAULT 0,
    inspection_notes TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    inspection_data JSONB,
    CONSTRAINT valid_quality_score CHECK (quality_score >= 0 AND quality_score <= 5),
    CONSTRAINT positive_defects CHECK (defects_found >= 0),
    CONSTRAINT valid_inspection_status CHECK (status IN ('pending', 'passed', 'failed', 'requires_review'))
);

-- Logistics routes table
CREATE TABLE logistics_routes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    route_name VARCHAR(255) NOT NULL,
    origin_country VARCHAR(100) NOT NULL,
    destination_country VARCHAR(100) NOT NULL,
    shipping_method VARCHAR(100) NOT NULL,
    estimated_days INTEGER NOT NULL,
    cost_per_kg DECIMAL(10,2) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    route_data JSONB,
    CONSTRAINT positive_estimated_days CHECK (estimated_days > 0),
    CONSTRAINT positive_cost CHECK (cost_per_kg >= 0)
);

-- Warehouse locations table
CREATE TABLE warehouse_locations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    country VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    address JSONB,
    capacity_cubic_meters DECIMAL(10,2),
    current_utilization DECIMAL(5,2) DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    warehouse_data JSONB,
    CONSTRAINT positive_capacity CHECK (capacity_cubic_meters >= 0),
    CONSTRAINT valid_utilization CHECK (current_utilization >= 0 AND current_utilization <= 100)
);

-- Create indexes for performance
CREATE INDEX idx_inventory_product_id ON inventory(product_id);
CREATE INDEX idx_inventory_supplier_id ON inventory(supplier_id);
CREATE INDEX idx_inventory_quantity_available ON inventory(quantity_available);
CREATE INDEX idx_inventory_reorder_point ON inventory(reorder_point);
CREATE INDEX idx_inventory_last_updated ON inventory(last_updated);

CREATE INDEX idx_suppliers_name ON suppliers(name);
CREATE INDEX idx_suppliers_performance_rating ON suppliers(performance_rating);
CREATE INDEX idx_suppliers_lead_time_days ON suppliers(lead_time_days);

CREATE INDEX idx_orders_order_number ON orders(order_number);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_order_date ON orders(order_date);
CREATE INDEX idx_orders_fulfillment_date ON orders(fulfillment_date);

CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);

CREATE INDEX idx_quality_control_product_id ON quality_control(product_id);
CREATE INDEX idx_quality_control_inspection_date ON quality_control(inspection_date);
CREATE INDEX idx_quality_control_status ON quality_control(status);

CREATE INDEX idx_logistics_routes_origin_destination ON logistics_routes(origin_country, destination_country);
CREATE INDEX idx_logistics_routes_shipping_method ON logistics_routes(shipping_method);
CREATE INDEX idx_logistics_routes_is_active ON logistics_routes(is_active);

CREATE INDEX idx_warehouse_locations_country ON warehouse_locations(country);
CREATE INDEX idx_warehouse_locations_is_active ON warehouse_locations(is_active);

-- Create composite indexes for common queries
CREATE INDEX idx_inventory_supplier_quantity ON inventory(supplier_id, quantity_available);
CREATE INDEX idx_orders_status_date ON orders(status, order_date);
CREATE INDEX idx_quality_control_product_status ON quality_control(product_id, status);
