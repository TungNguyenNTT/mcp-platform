-- Advanced Business Tools Database Schema
-- PostgreSQL schema for cross-domain analytics, predictive models, and business process automation

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Cross-domain insights table
CREATE TABLE cross_domain_insights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    insight_type VARCHAR(100) NOT NULL,
    domain_combination VARCHAR(255) NOT NULL,
    insight_title VARCHAR(500) NOT NULL,
    insight_description TEXT,
    confidence_score DECIMAL(3,2) CHECK (confidence_score >= 0 AND confidence_score <= 1),
    impact_score DECIMAL(3,2) CHECK (impact_score >= 0 AND impact_score <= 1),
    data_sources JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    insight_data JSONB,
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'archived', 'deprecated')),
    created_by VARCHAR(255),
    tags TEXT[]
);

-- Predictive models table
CREATE TABLE predictive_models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_name VARCHAR(255) NOT NULL,
    model_type VARCHAR(100) NOT NULL,
    target_variable VARCHAR(255) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    accuracy_score DECIMAL(5,4) CHECK (accuracy_score >= 0 AND accuracy_score <= 1),
    model_parameters JSONB,
    training_data_range JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    model_data JSONB,
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'training', 'deprecated', 'failed')),
    last_trained_at TIMESTAMP WITH TIME ZONE,
    training_duration_seconds INTEGER,
    feature_importance JSONB,
    performance_metrics JSONB
);

-- Business process workflows table
CREATE TABLE business_process_workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_name VARCHAR(255) NOT NULL,
    workflow_type VARCHAR(100) NOT NULL,
    trigger_conditions JSONB,
    workflow_steps JSONB,
    automation_level VARCHAR(50) CHECK (automation_level IN ('manual', 'semi_automated', 'fully_automated')),
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'paused', 'archived', 'failed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    workflow_data JSONB,
    execution_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failure_count INTEGER DEFAULT 0,
    last_executed_at TIMESTAMP WITH TIME ZONE,
    average_execution_time_ms INTEGER,
    created_by VARCHAR(255),
    tags TEXT[]
);

-- Advanced reports table
CREATE TABLE advanced_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_name VARCHAR(255) NOT NULL,
    report_type VARCHAR(100) NOT NULL,
    report_category VARCHAR(100),
    data_sources JSONB,
    report_configuration JSONB,
    generated_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    report_data JSONB,
    status VARCHAR(50) DEFAULT 'draft' CHECK (status IN ('draft', 'generating', 'completed', 'failed')),
    file_path VARCHAR(500),
    file_size_bytes BIGINT,
    download_count INTEGER DEFAULT 0,
    created_by VARCHAR(255),
    tags TEXT[]
);

-- Data integration jobs table
CREATE TABLE data_integration_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_name VARCHAR(255) NOT NULL,
    source_systems JSONB NOT NULL,
    target_systems JSONB NOT NULL,
    integration_type VARCHAR(50) CHECK (integration_type IN ('real_time', 'batch', 'hybrid')),
    data_transformation JSONB,
    quality_checks JSONB,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_seconds INTEGER,
    records_processed INTEGER DEFAULT 0,
    records_successful INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,
    error_details JSONB,
    created_by VARCHAR(255)
);

-- Cross-domain analytics events table (for ClickHouse)
CREATE TABLE cross_domain_analytics_events (
    event_date Date,
    event_time DateTime,
    insight_id String,
    domain_combination String,
    insight_type String,
    confidence_score Float32,
    impact_score Float32,
    data_volume UInt64,
    processing_time_ms UInt32,
    country String,
    region String,
    user_id String,
    session_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, insight_id);

-- Predictive analytics results table (for ClickHouse)
CREATE TABLE predictive_analytics_results (
    date Date,
    model_id String,
    model_name String,
    prediction_type String,
    predicted_value Float32,
    confidence_interval_lower Float32,
    confidence_interval_upper Float32,
    actual_value Float32,
    prediction_accuracy Float32,
    country String,
    region String,
    user_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, model_id);

-- Business process automation metrics table (for ClickHouse)
CREATE TABLE business_process_automation_metrics (
    event_date Date,
    event_time DateTime,
    workflow_id String,
    workflow_name String,
    automation_level String,
    execution_time_ms UInt32,
    success_rate Float32,
    error_count UInt32,
    cost_savings Decimal(15,2),
    country String,
    region String,
    user_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id);

-- Advanced reports metrics table (for ClickHouse)
CREATE TABLE advanced_reports_metrics (
    event_date Date,
    event_time DateTime,
    report_id String,
    report_type String,
    report_category String,
    generation_time_ms UInt32,
    file_size_bytes UInt64,
    download_count UInt32,
    user_id String,
    country String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, report_id);

-- Data integration metrics table (for ClickHouse)
CREATE TABLE data_integration_metrics (
    event_date Date,
    event_time DateTime,
    job_id String,
    job_name String,
    integration_type String,
    duration_seconds UInt32,
    records_processed UInt64,
    records_successful UInt64,
    records_failed UInt64,
    throughput_records_per_second Float32,
    country String,
    region String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, job_id);

-- Create indexes for better performance
CREATE INDEX idx_cross_domain_insights_type ON cross_domain_insights(insight_type);
CREATE INDEX idx_cross_domain_insights_domains ON cross_domain_insights USING GIN((domain_combination::text[]));
CREATE INDEX idx_cross_domain_insights_confidence ON cross_domain_insights(confidence_score);
CREATE INDEX idx_cross_domain_insights_created_at ON cross_domain_insights(created_at);
CREATE INDEX idx_cross_domain_insights_status ON cross_domain_insights(status);

CREATE INDEX idx_predictive_models_name ON predictive_models(model_name);
CREATE INDEX idx_predictive_models_type ON predictive_models(model_type);
CREATE INDEX idx_predictive_models_target ON predictive_models(target_variable);
CREATE INDEX idx_predictive_models_status ON predictive_models(status);
CREATE INDEX idx_predictive_models_accuracy ON predictive_models(accuracy_score);

CREATE INDEX idx_workflows_type ON business_process_workflows(workflow_type);
CREATE INDEX idx_workflows_automation_level ON business_process_workflows(automation_level);
CREATE INDEX idx_workflows_status ON business_process_workflows(status);
CREATE INDEX idx_workflows_created_at ON business_process_workflows(created_at);

CREATE INDEX idx_reports_type ON advanced_reports(report_type);
CREATE INDEX idx_reports_category ON advanced_reports(report_category);
CREATE INDEX idx_reports_status ON advanced_reports(status);
CREATE INDEX idx_reports_generated_at ON advanced_reports(generated_at);

CREATE INDEX idx_integration_jobs_type ON data_integration_jobs(integration_type);
CREATE INDEX idx_integration_jobs_status ON data_integration_jobs(status);
CREATE INDEX idx_integration_jobs_created_at ON data_integration_jobs(created_at);

-- Create triggers for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_cross_domain_insights_updated_at 
    BEFORE UPDATE ON cross_domain_insights 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_predictive_models_updated_at 
    BEFORE UPDATE ON predictive_models 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_business_process_workflows_updated_at 
    BEFORE UPDATE ON business_process_workflows 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_advanced_reports_updated_at 
    BEFORE UPDATE ON advanced_reports 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create views for common queries
CREATE VIEW active_cross_domain_insights AS
SELECT 
    id,
    insight_type,
    domain_combination,
    insight_title,
    confidence_score,
    impact_score,
    created_at,
    updated_at
FROM cross_domain_insights
WHERE status = 'active'
ORDER BY confidence_score DESC, impact_score DESC;

CREATE VIEW active_predictive_models AS
SELECT 
    id,
    model_name,
    model_type,
    target_variable,
    model_version,
    accuracy_score,
    status,
    last_trained_at
FROM predictive_models
WHERE status = 'active'
ORDER BY accuracy_score DESC;

CREATE VIEW active_workflows AS
SELECT 
    id,
    workflow_name,
    workflow_type,
    automation_level,
    status,
    execution_count,
    success_count,
    failure_count,
    last_executed_at
FROM business_process_workflows
WHERE status = 'active'
ORDER BY last_executed_at DESC;

CREATE VIEW recent_reports AS
SELECT 
    id,
    report_name,
    report_type,
    report_category,
    status,
    generated_at,
    file_size_bytes,
    download_count
FROM advanced_reports
WHERE generated_at IS NOT NULL
ORDER BY generated_at DESC
LIMIT 100;

-- Create functions for common operations
CREATE OR REPLACE FUNCTION get_insight_statistics()
RETURNS TABLE (
    total_insights BIGINT,
    active_insights BIGINT,
    avg_confidence DECIMAL,
    avg_impact DECIMAL,
    top_insight_type VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*) as total_insights,
        COUNT(*) FILTER (WHERE status = 'active') as active_insights,
        AVG(confidence_score) as avg_confidence,
        AVG(impact_score) as avg_impact,
        (SELECT insight_type 
         FROM cross_domain_insights 
         WHERE status = 'active'
         GROUP BY insight_type 
         ORDER BY COUNT(*) DESC 
         LIMIT 1) as top_insight_type
    FROM cross_domain_insights;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_model_performance_summary()
RETURNS TABLE (
    total_models BIGINT,
    active_models BIGINT,
    avg_accuracy DECIMAL,
    best_model_name VARCHAR,
    best_accuracy DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*) as total_models,
        COUNT(*) FILTER (WHERE status = 'active') as active_models,
        AVG(accuracy_score) as avg_accuracy,
        (SELECT model_name 
         FROM predictive_models 
         WHERE status = 'active'
         ORDER BY accuracy_score DESC 
         LIMIT 1) as best_model_name,
        (SELECT accuracy_score 
         FROM predictive_models 
         WHERE status = 'active'
         ORDER BY accuracy_score DESC 
         LIMIT 1) as best_accuracy
    FROM predictive_models;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_workflow_performance_summary()
RETURNS TABLE (
    total_workflows BIGINT,
    active_workflows BIGINT,
    total_executions BIGINT,
    success_rate DECIMAL,
    avg_execution_time DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*) as total_workflows,
        COUNT(*) FILTER (WHERE status = 'active') as active_workflows,
        SUM(execution_count) as total_executions,
        CASE 
            WHEN SUM(execution_count) > 0 
            THEN (SUM(success_count)::DECIMAL / SUM(execution_count)::DECIMAL) * 100
            ELSE 0 
        END as success_rate,
        AVG(average_execution_time_ms) as avg_execution_time
    FROM business_process_workflows;
END;
$$ LANGUAGE plpgsql;
