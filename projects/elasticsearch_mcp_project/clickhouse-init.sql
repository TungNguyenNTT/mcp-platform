-- ClickHouse initialization script for Elasticsearch analytics
-- This script creates the analytical tables for high-performance analytics

-- Create database
CREATE DATABASE IF NOT EXISTS elasticsearch_analytics;

USE elasticsearch_analytics;

-- Elasticsearch search performance analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_search_analytics (
    event_date Date,
    event_time DateTime,
    index_name String,
    query_type String,
    execution_time_ms UInt32,
    result_count UInt32,
    success_rate Float32,
    error_count UInt32,
    country String,
    user_id String,
    session_id String,
    request_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, index_name, query_type)
SETTINGS index_granularity = 8192;

-- Elasticsearch index performance analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_index_analytics (
    event_date Date,
    event_time DateTime,
    index_name String,
    document_count UInt64,
    index_size_bytes UInt64,
    search_requests UInt32,
    indexing_requests UInt32,
    country String,
    cluster_name String,
    node_name String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, index_name)
SETTINGS index_granularity = 8192;

-- Elasticsearch cluster health analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_cluster_analytics (
    event_date Date,
    event_time DateTime,
    cluster_name String,
    cluster_status String,
    active_shards UInt32,
    relocating_shards UInt32,
    initializing_shards UInt32,
    unassigned_shards UInt32,
    country String,
    total_nodes UInt32,
    data_nodes UInt32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, cluster_name)
SETTINGS index_granularity = 8192;

-- Elasticsearch query performance analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_query_analytics (
    event_date Date,
    event_time DateTime,
    query_id String,
    index_name String,
    query_type String,
    query_complexity String,
    execution_time_ms UInt32,
    result_count UInt32,
    cache_hit Boolean,
    success Boolean,
    error_type String,
    country String,
    user_agent String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, query_id)
SETTINGS index_granularity = 8192;

-- Elasticsearch aggregation analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_aggregation_analytics (
    event_date Date,
    event_time DateTime,
    aggregation_id String,
    index_name String,
    aggregation_type String,
    aggregation_size UInt32,
    execution_time_ms UInt32,
    result_buckets UInt32,
    success Boolean,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, aggregation_id)
SETTINGS index_granularity = 8192;

-- Elasticsearch backup analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_backup_analytics (
    event_date Date,
    event_time DateTime,
    backup_id String,
    backup_name String,
    backup_type String,
    index_count UInt32,
    backup_size_bytes UInt64,
    duration_seconds UInt32,
    success Boolean,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, backup_id)
SETTINGS index_granularity = 8192;

-- Elasticsearch restore analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_restore_analytics (
    event_date Date,
    event_time DateTime,
    restore_id String,
    backup_name String,
    index_count UInt32,
    restore_size_bytes UInt64,
    duration_seconds UInt32,
    success Boolean,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, restore_id)
SETTINGS index_granularity = 8192;

-- Create materialized views for real-time analytics
CREATE MATERIALIZED VIEW IF NOT EXISTS elasticsearch_search_performance_mv
TO elasticsearch_search_performance_summary
AS SELECT
    event_date,
    index_name,
    query_type,
    count() as query_count,
    avg(execution_time_ms) as avg_execution_time_ms,
    max(execution_time_ms) as max_execution_time_ms,
    min(execution_time_ms) as min_execution_time_ms,
    quantile(0.95)(execution_time_ms) as p95_execution_time_ms,
    avg(success_rate) as avg_success_rate,
    sum(error_count) as total_errors
FROM elasticsearch_search_analytics
GROUP BY event_date, index_name, query_type;

-- Create summary table for materialized view
CREATE TABLE IF NOT EXISTS elasticsearch_search_performance_summary (
    event_date Date,
    index_name String,
    query_type String,
    query_count UInt64,
    avg_execution_time_ms Float32,
    max_execution_time_ms UInt32,
    min_execution_time_ms UInt32,
    p95_execution_time_ms Float32,
    avg_success_rate Float32,
    total_errors UInt32
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, index_name, query_type)
SETTINGS index_granularity = 8192;

-- Create materialized view for index performance
CREATE MATERIALIZED VIEW IF NOT EXISTS elasticsearch_index_performance_mv
TO elasticsearch_index_performance_summary
AS SELECT
    event_date,
    index_name,
    count() as measurement_count,
    avg(document_count) as avg_document_count,
    max(document_count) as max_document_count,
    avg(index_size_bytes) as avg_index_size_bytes,
    max(index_size_bytes) as max_index_size_bytes,
    sum(search_requests) as total_search_requests,
    sum(indexing_requests) as total_indexing_requests
FROM elasticsearch_index_analytics
GROUP BY event_date, index_name;

-- Create summary table for index performance
CREATE TABLE IF NOT EXISTS elasticsearch_index_performance_summary (
    event_date Date,
    index_name String,
    measurement_count UInt64,
    avg_document_count Float64,
    max_document_count UInt64,
    avg_index_size_bytes Float64,
    max_index_size_bytes UInt64,
    total_search_requests UInt64,
    total_indexing_requests UInt64
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, index_name)
SETTINGS index_granularity = 8192;

-- Create materialized view for cluster health
CREATE MATERIALIZED VIEW IF NOT EXISTS elasticsearch_cluster_health_mv
TO elasticsearch_cluster_health_summary
AS SELECT
    event_date,
    cluster_name,
    count() as measurement_count,
    avg(active_shards) as avg_active_shards,
    max(active_shards) as max_active_shards,
    avg(relocating_shards) as avg_relocating_shards,
    avg(initializing_shards) as avg_initializing_shards,
    avg(unassigned_shards) as avg_unassigned_shards,
    max(unassigned_shards) as max_unassigned_shards
FROM elasticsearch_cluster_analytics
GROUP BY event_date, cluster_name;

-- Create summary table for cluster health
CREATE TABLE IF NOT EXISTS elasticsearch_cluster_health_summary (
    event_date Date,
    cluster_name String,
    measurement_count UInt64,
    avg_active_shards Float32,
    max_active_shards UInt32,
    avg_relocating_shards Float32,
    avg_initializing_shards Float32,
    avg_unassigned_shards Float32,
    max_unassigned_shards UInt32
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, cluster_name)
SETTINGS index_granularity = 8192;

-- Insert sample data for testing
INSERT INTO elasticsearch_search_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'products', 'search', 45, 150, 0.98, 2, 'US', 'user_1', 'session_1', 'req_1'),
('2024-12-19', '2024-12-19 10:01:00', 'products', 'search', 52, 200, 0.95, 3, 'US', 'user_2', 'session_2', 'req_2'),
('2024-12-19', '2024-12-19 10:02:00', 'customers', 'search', 38, 75, 1.0, 0, 'US', 'user_3', 'session_3', 'req_3'),
('2024-12-19', '2024-12-19 10:03:00', 'orders', 'search', 67, 300, 0.92, 5, 'US', 'user_4', 'session_4', 'req_4');

INSERT INTO elasticsearch_index_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'products', 1000000, 1073741824, 1500, 200, 'US', 'cluster_1', 'node_1'),
('2024-12-19', '2024-12-19 10:00:00', 'customers', 500000, 536870912, 800, 50, 'US', 'cluster_1', 'node_1'),
('2024-12-19', '2024-12-19 10:00:00', 'orders', 2000000, 2147483648, 2000, 300, 'US', 'cluster_1', 'node_1');

INSERT INTO elasticsearch_cluster_analytics VALUES
('2024-12-19', '2024-12-19 10:00:00', 'cluster_1', 'green', 15, 0, 0, 0, 'US', 3, 3),
('2024-12-19', '2024-12-19 10:01:00', 'cluster_1', 'green', 15, 0, 0, 0, 'US', 3, 3),
('2024-12-19', '2024-12-19 10:02:00', 'cluster_1', 'yellow', 15, 1, 0, 0, 'US', 3, 3);
