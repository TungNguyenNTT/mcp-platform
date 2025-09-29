-- Shopify MCP Server Analytics Schema
-- ClickHouse schema for Shopify analytics data

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS shopify_analytics;

USE shopify_analytics;

-- Shopify store performance analytics table
CREATE TABLE IF NOT EXISTS shopify_store_analytics (
    event_date Date,
    event_time DateTime,
    store_id String,
    store_name String,
    metric_type String,
    metric_value Float32,
    revenue Decimal(10,2),
    orders_count UInt32,
    products_count UInt32,
    customers_count UInt32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, store_id);

-- Shopify product performance analytics table
CREATE TABLE IF NOT EXISTS shopify_product_analytics (
    event_date Date,
    event_time DateTime,
    product_id String,
    store_id String,
    product_title String,
    views UInt32,
    orders UInt32,
    revenue Decimal(10,2),
    conversion_rate Float32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, product_id);

-- Shopify order analytics table
CREATE TABLE IF NOT EXISTS shopify_order_analytics (
    event_date Date,
    event_time DateTime,
    order_id String,
    store_id String,
    order_number String,
    customer_id String,
    total_price Decimal(10,2),
    currency String,
    status String,
    fulfillment_status String,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, order_id);

-- Shopify customer analytics table
CREATE TABLE IF NOT EXISTS shopify_customer_analytics (
    event_date Date,
    event_time DateTime,
    customer_id String,
    store_id String,
    email String,
    total_spent Decimal(10,2),
    orders_count UInt32,
    avg_order_value Decimal(10,2),
    last_order_date DateTime,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, customer_id);

-- Shopify webhook analytics table
CREATE TABLE IF NOT EXISTS shopify_webhook_analytics (
    event_date Date,
    event_time DateTime,
    webhook_id String,
    store_id String,
    webhook_topic String,
    response_time_ms UInt32,
    response_status UInt16,
    retry_count UInt8,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, webhook_id);

-- Shopify inventory analytics table
CREATE TABLE IF NOT EXISTS shopify_inventory_analytics (
    event_date Date,
    event_time DateTime,
    product_id String,
    store_id String,
    variant_id String,
    sku String,
    quantity UInt32,
    available_quantity UInt32,
    reserved_quantity UInt32,
    cost_price Decimal(10,2),
    price Decimal(10,2),
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, product_id);

-- Shopify sync job analytics table
CREATE TABLE IF NOT EXISTS shopify_sync_analytics (
    event_date Date,
    event_time DateTime,
    sync_job_id String,
    store_id String,
    job_name String,
    job_type String,
    sync_duration_seconds UInt32,
    records_synced UInt32,
    sync_success_rate Float32,
    data_volume_bytes UInt64,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, sync_job_id);

-- Shopify API performance analytics table
CREATE TABLE IF NOT EXISTS shopify_api_analytics (
    event_date Date,
    event_time DateTime,
    store_id String,
    api_endpoint String,
    response_time_ms UInt32,
    response_status UInt16,
    request_size_bytes UInt32,
    response_size_bytes UInt32,
    rate_limit_remaining UInt32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, store_id);
