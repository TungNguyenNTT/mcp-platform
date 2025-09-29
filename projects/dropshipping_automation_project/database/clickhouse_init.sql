-- Dropshipping Automation Analytics Schema
-- ClickHouse initialization script

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS dropshipping_automation_analytics;

USE dropshipping_automation_analytics;

-- Workflow execution analytics table
CREATE TABLE workflow_execution_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    workflow_name String,
    workflow_type String,
    execution_status String,
    execution_duration_seconds UInt32,
    steps_completed UInt32,
    total_steps UInt32,
    success_rate Float32,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id);

-- Platform integration analytics table
CREATE TABLE platform_integration_analytics (
    event_date Date,
    event_time DateTime,
    platform_name String,
    platform_type String,
    integration_status String,
    sync_duration_seconds UInt32,
    records_synced UInt32,
    sync_success_rate Float32,
    error_count UInt32,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, platform_name);

-- Process optimization analytics table
CREATE TABLE process_optimization_analytics (
    event_date Date,
    event_time DateTime,
    rule_name String,
    rule_type String,
    optimization_applied String,
    performance_improvement Float32,
    cost_savings Float32,
    time_savings_seconds UInt32,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, rule_name);

-- Exception handling analytics table
CREATE TABLE exception_handling_analytics (
    event_date Date,
    event_time DateTime,
    exception_type String,
    exception_severity String,
    handling_action String,
    resolution_time_seconds UInt32,
    escalation_level UInt8,
    auto_resolved Boolean,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, exception_type);

-- Automation performance metrics table
CREATE TABLE automation_performance_metrics (
    event_date Date,
    event_time DateTime,
    metric_name String,
    metric_value Float64,
    metric_unit String,
    component String,
    operation String,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, metric_name);

-- Business process analytics table
CREATE TABLE business_process_analytics (
    event_date Date,
    event_time DateTime,
    process_name String,
    process_type String,
    process_status String,
    process_duration_seconds UInt32,
    steps_completed UInt32,
    total_steps UInt32,
    efficiency_score Float32,
    cost_impact Float64,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, process_name);

-- Platform data sync analytics table
CREATE TABLE platform_sync_analytics (
    event_date Date,
    event_time DateTime,
    platform_name String,
    sync_type String,
    sync_status String,
    sync_duration_seconds UInt32,
    records_processed UInt32,
    records_successful UInt32,
    records_failed UInt32,
    data_volume_bytes UInt64,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, platform_name);

-- Automation task analytics table
CREATE TABLE automation_task_analytics (
    event_date Date,
    event_time DateTime,
    task_name String,
    task_type String,
    task_status String,
    task_duration_seconds UInt32,
    retry_count UInt8,
    success_rate Float32,
    error_type String,
    country String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, task_name);

-- Create materialized views for common aggregations

-- Daily workflow execution summary
CREATE MATERIALIZED VIEW daily_workflow_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, workflow_type, execution_status)
AS SELECT
    event_date,
    workflow_type,
    execution_status,
    count() as execution_count,
    avg(execution_duration_seconds) as avg_duration_seconds,
    avg(success_rate) as avg_success_rate,
    sum(steps_completed) as total_steps_completed
FROM workflow_execution_analytics
GROUP BY event_date, workflow_type, execution_status;

-- Daily platform integration summary
CREATE MATERIALIZED VIEW daily_platform_integration_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, platform_name, integration_status)
AS SELECT
    event_date,
    platform_name,
    integration_status,
    count() as integration_count,
    avg(sync_duration_seconds) as avg_sync_duration_seconds,
    avg(sync_success_rate) as avg_sync_success_rate,
    sum(records_synced) as total_records_synced
FROM platform_integration_analytics
GROUP BY event_date, platform_name, integration_status;

-- Daily process optimization summary
CREATE MATERIALIZED VIEW daily_process_optimization_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, rule_type)
AS SELECT
    event_date,
    rule_type,
    count() as optimization_count,
    avg(performance_improvement) as avg_performance_improvement,
    sum(cost_savings) as total_cost_savings,
    sum(time_savings_seconds) as total_time_savings_seconds
FROM process_optimization_analytics
GROUP BY event_date, rule_type;

-- Daily exception handling summary
CREATE MATERIALIZED VIEW daily_exception_handling_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, exception_type, exception_severity)
AS SELECT
    event_date,
    exception_type,
    exception_severity,
    count() as exception_count,
    avg(resolution_time_seconds) as avg_resolution_time_seconds,
    sumIf(1, auto_resolved) as auto_resolved_count,
    sumIf(1, not auto_resolved) as manual_resolution_count
FROM exception_handling_analytics
GROUP BY event_date, exception_type, exception_severity;

-- Insert sample analytics data
INSERT INTO workflow_execution_analytics VALUES
(today(), now(), 'workflow_001', 'Product Listing Automation', 'product_management', 'completed', 45, 5, 5, 1.0, 'US', 'user_001', 'session_001'),
(today(), now(), 'workflow_002', 'Order Processing Workflow', 'order_management', 'completed', 120, 4, 4, 1.0, 'US', 'user_001', 'session_002'),
(today(), now(), 'workflow_003', 'Inventory Sync Workflow', 'inventory_management', 'failed', 30, 2, 3, 0.67, 'US', 'user_002', 'session_003');

INSERT INTO platform_integration_analytics VALUES
(today(), now(), 'Shopify', 'ecommerce', 'completed', 15, 150, 1.0, 0, 'US', 'user_001', 'session_001'),
(today(), now(), 'WooCommerce', 'ecommerce', 'completed', 25, 200, 0.95, 10, 'US', 'user_001', 'session_002'),
(today(), now(), 'Amazon Seller Central', 'marketplace', 'failed', 60, 0, 0.0, 5, 'US', 'user_002', 'session_003');

INSERT INTO process_optimization_analytics VALUES
(today(), now(), 'Price Optimization Rule', 'pricing', 'price_adjusted', 0.15, 250.50, 300, 'US', 'user_001', 'session_001'),
(today(), now(), 'Inventory Reorder Rule', 'inventory', 'purchase_order_created', 0.25, 500.00, 600, 'US', 'user_001', 'session_002'),
(today(), now(), 'Performance Monitoring Rule', 'monitoring', 'alert_sent', 0.10, 100.00, 120, 'US', 'user_002', 'session_003');

INSERT INTO exception_handling_analytics VALUES
(today(), now(), 'API Rate Limit Exception', 'warning', 'exponential_backoff', 30, 1, true, 'US', 'user_001', 'session_001'),
(today(), now(), 'Inventory Mismatch Exception', 'error', 'reconcile_data', 120, 2, false, 'US', 'user_002', 'session_002'),
(today(), now(), 'Payment Processing Exception', 'critical', 'retry_payment', 300, 3, false, 'US', 'user_003', 'session_003');
