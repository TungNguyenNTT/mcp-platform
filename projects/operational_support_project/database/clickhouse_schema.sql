-- Operational Support Analytics Schema (ClickHouse)
-- Provides high-performance analytics for operational data

-- Inventory analytics table
CREATE TABLE inventory_analytics (
    event_date Date,
    event_time DateTime,
    product_id String,
    supplier_id String,
    quantity_change Int32,
    unit_cost Decimal(10,2),
    total_value Decimal(15,2),
    reorder_triggered UInt8,
    country String,
    warehouse String,
    event_type String,
    metadata String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, product_id, supplier_id)
SETTINGS index_granularity = 8192;

-- Order fulfillment analytics table
CREATE TABLE order_fulfillment_analytics (
    event_date Date,
    event_time DateTime,
    order_id String,
    order_number String,
    fulfillment_time_hours Float32,
    shipping_method String,
    delivery_time_days Int32,
    customer_satisfaction Float32,
    country String,
    region String,
    order_value Decimal(10,2),
    shipping_cost Decimal(10,2),
    fulfillment_status String,
    metadata String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, order_id)
SETTINGS index_granularity = 8192;

-- Supplier performance analytics table
CREATE TABLE supplier_performance_analytics (
    date Date,
    supplier_id String,
    supplier_name String,
    orders_fulfilled UInt32,
    on_time_delivery_rate Float32,
    quality_score Float32,
    average_lead_time Float32,
    cost_efficiency Float32,
    country String,
    total_value Decimal(15,2),
    defect_rate Float32,
    response_time_hours Float32,
    metadata String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, supplier_id)
SETTINGS index_granularity = 8192;

-- Quality control analytics table
CREATE TABLE quality_control_analytics (
    event_date Date,
    event_time DateTime,
    product_id String,
    batch_number String,
    quality_score Float32,
    defects_found UInt32,
    inspection_duration_minutes Float32,
    inspector_id String,
    inspection_type String,
    country String,
    supplier_id String,
    pass_rate Float32,
    metadata String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, product_id, batch_number)
SETTINGS index_granularity = 8192;

-- Logistics performance analytics table
CREATE TABLE logistics_performance_analytics (
    event_date Date,
    event_time DateTime,
    route_id String,
    origin_country String,
    destination_country String,
    shipping_method String,
    actual_delivery_days Int32,
    estimated_delivery_days Int32,
    cost_per_kg Decimal(10,2),
    total_weight_kg Float32,
    total_cost Decimal(10,2),
    on_time_delivery UInt8,
    damage_rate Float32,
    metadata String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, route_id)
SETTINGS index_granularity = 8192;

-- Warehouse utilization analytics table
CREATE TABLE warehouse_utilization_analytics (
    event_date Date,
    event_time DateTime,
    warehouse_id String,
    warehouse_name String,
    country String,
    city String,
    utilization_percent Float32,
    capacity_cubic_meters Decimal(10,2),
    used_capacity_cubic_meters Decimal(10,2),
    inventory_turnover Float32,
    storage_cost_per_cubic_meter Decimal(10,2),
    metadata String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, warehouse_id)
SETTINGS index_granularity = 8192;

-- Operational KPIs summary table (materialized view)
CREATE TABLE operational_kpis_daily (
    date Date,
    total_inventory_value Decimal(15,2),
    inventory_turnover_rate Float32,
    average_fulfillment_time_hours Float32,
    on_time_delivery_rate Float32,
    supplier_performance_score Float32,
    quality_pass_rate Float32,
    warehouse_utilization_avg Float32,
    total_orders_processed UInt32,
    total_revenue Decimal(15,2),
    cost_efficiency_ratio Float32,
    customer_satisfaction_avg Float32
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY date
SETTINGS index_granularity = 8192;

-- Create materialized view for daily KPIs
CREATE MATERIALIZED VIEW operational_kpis_daily_mv TO operational_kpis_daily AS
SELECT
    toDate(event_date) as date,
    sum(total_value) as total_inventory_value,
    avg(quantity_change) as inventory_turnover_rate,
    0 as average_fulfillment_time_hours,  -- Will be populated from order_fulfillment_analytics
    0 as on_time_delivery_rate,  -- Will be populated from order_fulfillment_analytics
    0 as supplier_performance_score,  -- Will be populated from supplier_performance_analytics
    0 as quality_pass_rate,  -- Will be populated from quality_control_analytics
    0 as warehouse_utilization_avg,  -- Will be populated from warehouse_utilization_analytics
    0 as total_orders_processed,  -- Will be populated from order_fulfillment_analytics
    0 as total_revenue,  -- Will be populated from order_fulfillment_analytics
    0 as cost_efficiency_ratio,  -- Calculated field
    0 as customer_satisfaction_avg  -- Will be populated from order_fulfillment_analytics
FROM inventory_analytics
GROUP BY toDate(event_date);

-- Create indexes for better query performance
CREATE INDEX idx_inventory_analytics_product_supplier ON inventory_analytics(product_id, supplier_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_inventory_analytics_country ON inventory_analytics(country) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_inventory_analytics_event_type ON inventory_analytics(event_type) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX idx_order_fulfillment_analytics_order ON order_fulfillment_analytics(order_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_order_fulfillment_analytics_country ON order_fulfillment_analytics(country) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_order_fulfillment_analytics_status ON order_fulfillment_analytics(fulfillment_status) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX idx_supplier_performance_analytics_supplier ON supplier_performance_analytics(supplier_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_supplier_performance_analytics_country ON supplier_performance_analytics(country) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX idx_quality_control_analytics_product ON quality_control_analytics(product_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_quality_control_analytics_batch ON quality_control_analytics(batch_number) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_quality_control_analytics_inspector ON quality_control_analytics(inspector_id) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX idx_logistics_performance_analytics_route ON logistics_performance_analytics(route_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_logistics_performance_analytics_origin_dest ON logistics_performance_analytics(origin_country, destination_country) TYPE bloom_filter GRANULARITY 1;

CREATE INDEX idx_warehouse_utilization_analytics_warehouse ON warehouse_utilization_analytics(warehouse_id) TYPE bloom_filter GRANULARITY 1;
CREATE INDEX idx_warehouse_utilization_analytics_country ON warehouse_utilization_analytics(country) TYPE bloom_filter GRANULARITY 1;
