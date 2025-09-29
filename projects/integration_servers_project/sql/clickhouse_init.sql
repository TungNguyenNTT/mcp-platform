-- Integration Servers Analytics Schema
-- ClickHouse initialization script

-- Integration performance analytics table
CREATE TABLE integration_performance_analytics (
    event_date Date,
    event_time DateTime,
    platform_id String,
    platform_name String,
    platform_type String,
    operation_type String,
    response_time_ms UInt32,
    success_rate Float32,
    records_processed UInt32,
    error_count UInt32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, platform_id);

-- Data synchronization analytics table
CREATE TABLE data_sync_analytics (
    event_date Date,
    event_time DateTime,
    sync_job_id String,
    platform_name String,
    sync_type String,
    sync_duration_seconds UInt32,
    records_synced UInt32,
    sync_success_rate Float32,
    data_volume_bytes UInt64,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, sync_job_id);

-- Webhook analytics table
CREATE TABLE webhook_analytics (
    event_date Date,
    event_time DateTime,
    webhook_id String,
    platform_name String,
    webhook_event String,
    response_time_ms UInt32,
    response_status UInt16,
    retry_count UInt8,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, webhook_id);

-- Integration error analytics table
CREATE TABLE integration_error_analytics (
    event_date Date,
    event_time DateTime,
    platform_id String,
    platform_name String,
    error_type String,
    error_code String,
    error_message String,
    retry_count UInt8,
    resolution_time_seconds UInt32,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, platform_id);

-- Insert sample analytics data
INSERT INTO integration_performance_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'platform_1', 'Shopify Store', 'ecommerce_platform', 'order_sync', 150, 0.95, 100, 5, 'US'),
('2024-12-19', '2024-12-19 10:05:00', 'platform_2', 'Stripe Payment', 'payment_processor', 'payment_sync', 200, 0.98, 50, 1, 'US'),
('2024-12-19', '2024-12-19 10:10:00', 'platform_3', 'FedEx Shipping', 'shipping_provider', 'tracking_sync', 300, 0.92, 25, 2, 'US');

INSERT INTO data_sync_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'sync_job_1', 'Shopify Store', 'incremental', 30, 100, 0.95, 1024000, 'US'),
('2024-12-19', '2024-12-19 10:05:00', 'sync_job_2', 'Stripe Payment', 'full', 60, 50, 0.98, 512000, 'US'),
('2024-12-19', '2024-12-19 10:10:00', 'sync_job_3', 'FedEx Shipping', 'incremental', 45, 25, 0.92, 256000, 'US');

INSERT INTO webhook_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'webhook_1', 'Shopify Store', 'orders/create', 50, 200, 0, 'US'),
('2024-12-19', '2024-12-19 10:05:00', 'webhook_2', 'Stripe Payment', 'payment_intent.succeeded', 75, 200, 0, 'US'),
('2024-12-19', '2024-12-19 10:10:00', 'webhook_3', 'FedEx Shipping', 'tracking.updated', 100, 200, 0, 'US');

INSERT INTO integration_error_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'platform_1', 'Shopify Store', 'api_error', 'RATE_LIMIT_EXCEEDED', 'API rate limit exceeded', 2, 60, 'US'),
('2024-12-19', '2024-12-19 10:05:00', 'platform_2', 'Stripe Payment', 'validation_error', 'INVALID_REQUEST', 'Invalid payment data', 1, 30, 'US'),
('2024-12-19', '2024-12-19 10:10:00', 'platform_3', 'FedEx Shipping', 'network_error', 'CONNECTION_TIMEOUT', 'Connection timeout', 3, 120, 'US');
