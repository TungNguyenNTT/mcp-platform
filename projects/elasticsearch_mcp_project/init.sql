-- Elasticsearch MCP Server Database Schema
-- PostgreSQL initialization script

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS elasticsearch_mcp;

-- Use the database
\c elasticsearch_mcp;

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Elasticsearch indices table
CREATE TABLE IF NOT EXISTS elasticsearch_indices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    index_name VARCHAR(255) NOT NULL UNIQUE,
    index_type VARCHAR(100) NOT NULL,
    mapping_config JSONB,
    settings_config JSONB,
    document_count BIGINT DEFAULT 0,
    index_size_bytes BIGINT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    index_metadata JSONB
);

-- Elasticsearch queries table
CREATE TABLE IF NOT EXISTS elasticsearch_queries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_name VARCHAR(255) NOT NULL,
    index_name VARCHAR(255) NOT NULL,
    query_type VARCHAR(50) NOT NULL, -- search, aggregation, filter
    query_body JSONB NOT NULL,
    execution_time_ms INTEGER,
    result_count INTEGER,
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    query_metadata JSONB
);

-- Elasticsearch aggregations table
CREATE TABLE IF NOT EXISTS elasticsearch_aggregations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    aggregation_name VARCHAR(255) NOT NULL,
    index_name VARCHAR(255) NOT NULL,
    aggregation_type VARCHAR(50) NOT NULL, -- terms, date_histogram, range, etc.
    aggregation_body JSONB NOT NULL,
    result_data JSONB,
    execution_time_ms INTEGER,
    success BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    aggregation_metadata JSONB
);

-- Elasticsearch monitoring table
CREATE TABLE IF NOT EXISTS elasticsearch_monitoring (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cluster_name VARCHAR(255) NOT NULL,
    node_name VARCHAR(255),
    metric_type VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,4),
    metric_unit VARCHAR(50),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    monitoring_data JSONB
);

-- Elasticsearch search analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_search_analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_date DATE NOT NULL,
    event_time TIMESTAMP WITH TIME ZONE NOT NULL,
    index_name VARCHAR(255) NOT NULL,
    query_type VARCHAR(50) NOT NULL,
    execution_time_ms INTEGER,
    result_count INTEGER,
    success_rate DECIMAL(5,2),
    error_count INTEGER DEFAULT 0,
    country VARCHAR(2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Elasticsearch index performance analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_index_analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_date DATE NOT NULL,
    event_time TIMESTAMP WITH TIME ZONE NOT NULL,
    index_name VARCHAR(255) NOT NULL,
    document_count BIGINT,
    index_size_bytes BIGINT,
    search_requests INTEGER,
    indexing_requests INTEGER,
    country VARCHAR(2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Elasticsearch cluster health analytics table
CREATE TABLE IF NOT EXISTS elasticsearch_cluster_analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_date DATE NOT NULL,
    event_time TIMESTAMP WITH TIME ZONE NOT NULL,
    cluster_name VARCHAR(255) NOT NULL,
    cluster_status VARCHAR(20) NOT NULL,
    active_shards INTEGER,
    relocating_shards INTEGER,
    initializing_shards INTEGER,
    unassigned_shards INTEGER,
    country VARCHAR(2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Elasticsearch backup operations table
CREATE TABLE IF NOT EXISTS elasticsearch_backups (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    backup_name VARCHAR(255) NOT NULL UNIQUE,
    backup_type VARCHAR(50) NOT NULL, -- snapshot, export, etc.
    index_names TEXT[] NOT NULL,
    backup_status VARCHAR(20) NOT NULL, -- pending, in_progress, completed, failed
    backup_size_bytes BIGINT,
    backup_location VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    backup_metadata JSONB
);

-- Elasticsearch restore operations table
CREATE TABLE IF NOT EXISTS elasticsearch_restores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    restore_name VARCHAR(255) NOT NULL,
    backup_name VARCHAR(255) NOT NULL,
    index_names TEXT[],
    restore_status VARCHAR(20) NOT NULL, -- pending, in_progress, completed, failed
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    restore_metadata JSONB
);

-- Elasticsearch configuration table
CREATE TABLE IF NOT EXISTS elasticsearch_config (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    config_type VARCHAR(100) NOT NULL,
    config_key VARCHAR(255) NOT NULL,
    config_value JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(config_type, config_key)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_elasticsearch_indices_name ON elasticsearch_indices(index_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_indices_type ON elasticsearch_indices(index_type);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_indices_active ON elasticsearch_indices(is_active);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_queries_index_name ON elasticsearch_queries(index_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_queries_type ON elasticsearch_queries(query_type);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_queries_created_at ON elasticsearch_queries(created_at);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_queries_success ON elasticsearch_queries(success);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_aggregations_index_name ON elasticsearch_aggregations(index_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_aggregations_type ON elasticsearch_aggregations(aggregation_type);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_aggregations_created_at ON elasticsearch_aggregations(created_at);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_monitoring_cluster ON elasticsearch_monitoring(cluster_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_monitoring_metric_type ON elasticsearch_monitoring(metric_type);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_monitoring_timestamp ON elasticsearch_monitoring(timestamp);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_search_analytics_date ON elasticsearch_search_analytics(event_date);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_search_analytics_index ON elasticsearch_search_analytics(index_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_search_analytics_time ON elasticsearch_search_analytics(event_time);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_index_analytics_date ON elasticsearch_index_analytics(event_date);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_index_analytics_index ON elasticsearch_index_analytics(index_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_index_analytics_time ON elasticsearch_index_analytics(event_time);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_cluster_analytics_date ON elasticsearch_cluster_analytics(event_date);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_cluster_analytics_cluster ON elasticsearch_cluster_analytics(cluster_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_cluster_analytics_time ON elasticsearch_cluster_analytics(event_time);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_backups_name ON elasticsearch_backups(backup_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_backups_status ON elasticsearch_backups(backup_status);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_backups_created_at ON elasticsearch_backups(created_at);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_restores_name ON elasticsearch_restores(restore_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_restores_backup_name ON elasticsearch_restores(backup_name);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_restores_status ON elasticsearch_restores(restore_status);

CREATE INDEX IF NOT EXISTS idx_elasticsearch_config_type ON elasticsearch_config(config_type);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_config_key ON elasticsearch_config(config_key);
CREATE INDEX IF NOT EXISTS idx_elasticsearch_config_active ON elasticsearch_config(is_active);

-- Insert default configuration
INSERT INTO elasticsearch_config (config_type, config_key, config_value) VALUES
('cluster', 'default_cluster_name', '"elasticsearch-mcp-cluster"'),
('search', 'default_page_size', '20'),
('search', 'max_page_size', '1000'),
('search', 'default_timeout_ms', '30000'),
('indexing', 'default_refresh_interval', '"1s"'),
('indexing', 'default_number_of_shards', '1'),
('indexing', 'default_number_of_replicas', '1'),
('monitoring', 'health_check_interval_seconds', '30'),
('monitoring', 'metrics_collection_interval_seconds', '60'),
('backup', 'default_backup_repository', '"backup_repo"'),
('backup', 'default_snapshot_interval_hours', '24')
ON CONFLICT (config_type, config_key) DO NOTHING;

-- Create views for common queries
CREATE OR REPLACE VIEW elasticsearch_health_summary AS
SELECT 
    cluster_name,
    COUNT(*) as total_metrics,
    AVG(CASE WHEN metric_type = 'cluster_health' THEN metric_value END) as avg_health_score,
    MAX(timestamp) as last_updated
FROM elasticsearch_monitoring 
WHERE metric_type IN ('cluster_health', 'node_count', 'active_shards')
GROUP BY cluster_name;

CREATE OR REPLACE VIEW elasticsearch_performance_summary AS
SELECT 
    index_name,
    AVG(execution_time_ms) as avg_execution_time_ms,
    COUNT(*) as total_queries,
    SUM(CASE WHEN success THEN 1 ELSE 0 END) as successful_queries,
    ROUND(SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate
FROM elasticsearch_queries 
WHERE created_at >= NOW() - INTERVAL '24 hours'
GROUP BY index_name;

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO elasticsearch_mcp_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO elasticsearch_mcp_user;
