-- ClickHouse Schema for Workflow Orchestration Analytics
-- This schema supports high-performance analytics for workflow orchestration

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS analytics;

-- Use the analytics database
USE analytics;

-- Workflow execution analytics table
CREATE TABLE IF NOT EXISTS workflow_execution_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    workflow_name String,
    workflow_type String,
    execution_id String,
    execution_status String,
    execution_duration_seconds UInt32,
    steps_completed UInt32,
    total_steps UInt32,
    success_rate Float32,
    error_count UInt32,
    warning_count UInt32,
    resource_usage_cpu Float32,
    resource_usage_memory Float32,
    resource_usage_disk Float32,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id, execution_id)
SETTINGS index_granularity = 8192;

-- Workflow dependency analytics table
CREATE TABLE IF NOT EXISTS workflow_dependency_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    dependency_workflow_id String,
    dependency_type String,
    dependency_status String,
    dependency_duration_seconds UInt32,
    dependency_retry_count UInt32,
    dependency_success_rate Float32,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id, dependency_workflow_id)
SETTINGS index_granularity = 8192;

-- Workflow schedule analytics table
CREATE TABLE IF NOT EXISTS workflow_schedule_analytics (
    event_date Date,
    event_time DateTime,
    schedule_id String,
    workflow_name String,
    schedule_cron String,
    execution_count UInt32,
    success_count UInt32,
    failure_count UInt32,
    average_duration_seconds Float32,
    min_duration_seconds UInt32,
    max_duration_seconds UInt32,
    schedule_drift_seconds Int32,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, schedule_id)
SETTINGS index_granularity = 8192;

-- Workflow performance analytics table
CREATE TABLE IF NOT EXISTS workflow_performance_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    workflow_name String,
    workflow_type String,
    performance_metric String,
    metric_value Float32,
    metric_unit String,
    threshold_value Float32,
    is_above_threshold UInt8,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id, performance_metric)
SETTINGS index_granularity = 8192;

-- Workflow error analytics table
CREATE TABLE IF NOT EXISTS workflow_error_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    execution_id String,
    error_type String,
    error_code String,
    error_message String,
    error_stack_trace String,
    error_severity String,
    retry_count UInt32,
    resolution_time_seconds UInt32,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id, error_type)
SETTINGS index_granularity = 8192;

-- Workflow resource usage analytics table
CREATE TABLE IF NOT EXISTS workflow_resource_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    execution_id String,
    resource_type String,
    resource_name String,
    usage_value Float32,
    usage_unit String,
    capacity_value Float32,
    utilization_percent Float32,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id, resource_type)
SETTINGS index_granularity = 8192;

-- Workflow notification analytics table
CREATE TABLE IF NOT EXISTS workflow_notification_analytics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    execution_id String,
    notification_type String,
    notification_status String,
    delivery_time_seconds UInt32,
    retry_count UInt32,
    recipient_count UInt32,
    country String DEFAULT 'unknown',
    region String DEFAULT 'unknown',
    environment String DEFAULT 'production'
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id, notification_type)
SETTINGS index_granularity = 8192;

-- Create materialized views for common analytics queries

-- Daily workflow execution summary
CREATE MATERIALIZED VIEW IF NOT EXISTS daily_workflow_execution_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, workflow_id, workflow_type)
AS SELECT
    event_date,
    workflow_id,
    workflow_name,
    workflow_type,
    count() as total_executions,
    sumIf(execution_duration_seconds, execution_status = 'completed') as total_duration_seconds,
    avgIf(execution_duration_seconds, execution_status = 'completed') as avg_duration_seconds,
    sumIf(1, execution_status = 'completed') as successful_executions,
    sumIf(1, execution_status = 'failed') as failed_executions,
    sumIf(1, execution_status = 'running') as running_executions,
    sum(error_count) as total_errors,
    sum(warning_count) as total_warnings,
    avg(success_rate) as avg_success_rate
FROM workflow_execution_analytics
GROUP BY event_date, workflow_id, workflow_name, workflow_type;

-- Hourly workflow performance metrics
CREATE MATERIALIZED VIEW IF NOT EXISTS hourly_workflow_performance
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, toHour(event_time), workflow_id)
AS SELECT
    event_date,
    toHour(event_time) as hour,
    workflow_id,
    workflow_name,
    workflow_type,
    count() as execution_count,
    avg(execution_duration_seconds) as avg_duration_seconds,
    max(execution_duration_seconds) as max_duration_seconds,
    min(execution_duration_seconds) as min_duration_seconds,
    sumIf(1, execution_status = 'completed') as successful_executions,
    sumIf(1, execution_status = 'failed') as failed_executions,
    avg(success_rate) as avg_success_rate,
    sum(error_count) as total_errors
FROM workflow_execution_analytics
GROUP BY event_date, hour, workflow_id, workflow_name, workflow_type;

-- Workflow dependency performance summary
CREATE MATERIALIZED VIEW IF NOT EXISTS workflow_dependency_performance
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, workflow_id, dependency_type)
AS SELECT
    event_date,
    workflow_id,
    dependency_type,
    count() as dependency_executions,
    avg(dependency_duration_seconds) as avg_dependency_duration,
    max(dependency_duration_seconds) as max_dependency_duration,
    sumIf(1, dependency_status = 'completed') as successful_dependencies,
    sumIf(1, dependency_status = 'failed') as failed_dependencies,
    avg(dependency_success_rate) as avg_dependency_success_rate,
    sum(dependency_retry_count) as total_retries
FROM workflow_dependency_analytics
GROUP BY event_date, workflow_id, dependency_type;

-- Workflow error summary
CREATE MATERIALIZED VIEW IF NOT EXISTS workflow_error_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, workflow_id, error_type)
AS SELECT
    event_date,
    workflow_id,
    error_type,
    error_code,
    count() as error_count,
    uniq(execution_id) as affected_executions,
    avg(resolution_time_seconds) as avg_resolution_time,
    max(resolution_time_seconds) as max_resolution_time,
    sum(retry_count) as total_retries
FROM workflow_error_analytics
GROUP BY event_date, workflow_id, error_type, error_code;

-- Resource utilization summary
CREATE MATERIALIZED VIEW IF NOT EXISTS resource_utilization_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, resource_type, workflow_id)
AS SELECT
    event_date,
    resource_type,
    workflow_id,
    count() as usage_measurements,
    avg(usage_value) as avg_usage,
    max(usage_value) as max_usage,
    min(usage_value) as min_usage,
    avg(utilization_percent) as avg_utilization,
    max(utilization_percent) as max_utilization
FROM workflow_resource_analytics
GROUP BY event_date, resource_type, workflow_id;

-- Create functions for common analytics queries

-- Get workflow performance over time
CREATE OR REPLACE FUNCTION get_workflow_performance_trend(
    workflow_id_param String,
    days_back UInt32 DEFAULT 30
)
RETURNS TABLE(
    event_date Date,
    total_executions UInt32,
    successful_executions UInt32,
    failed_executions UInt32,
    avg_duration_seconds Float32,
    success_rate Float32
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        event_date,
        total_executions,
        successful_executions,
        failed_executions,
        avg_duration_seconds,
        CASE 
            WHEN total_executions > 0 THEN (successful_executions::Float32 / total_executions::Float32) * 100
            ELSE 0
        END as success_rate
    FROM daily_workflow_execution_summary
    WHERE workflow_id = workflow_id_param
    AND event_date >= today() - days_back
    ORDER BY event_date;
END;
$$ LANGUAGE plpgsql;

-- Get top performing workflows
CREATE OR REPLACE FUNCTION get_top_performing_workflows(
    days_back UInt32 DEFAULT 7,
    limit_count UInt32 DEFAULT 10
)
RETURNS TABLE(
    workflow_id String,
    workflow_name String,
    workflow_type String,
    total_executions UInt32,
    success_rate Float32,
    avg_duration_seconds Float32
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        workflow_id,
        workflow_name,
        workflow_type,
        sum(total_executions) as total_executions,
        avg(avg_success_rate) as success_rate,
        avg(avg_duration_seconds) as avg_duration_seconds
    FROM daily_workflow_execution_summary
    WHERE event_date >= today() - days_back
    GROUP BY workflow_id, workflow_name, workflow_type
    ORDER BY success_rate DESC, total_executions DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;

-- Get workflow error patterns
CREATE OR REPLACE FUNCTION get_workflow_error_patterns(
    days_back UInt32 DEFAULT 7,
    limit_count UInt32 DEFAULT 20
)
RETURNS TABLE(
    workflow_id String,
    error_type String,
    error_code String,
    error_count UInt32,
    affected_executions UInt32,
    avg_resolution_time Float32
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        workflow_id,
        error_type,
        error_code,
        sum(error_count) as error_count,
        sum(affected_executions) as affected_executions,
        avg(avg_resolution_time) as avg_resolution_time
    FROM workflow_error_summary
    WHERE event_date >= today() - days_back
    GROUP BY workflow_id, error_type, error_code
    ORDER BY error_count DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;
