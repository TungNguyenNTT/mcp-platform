-- Advanced Business Tools ClickHouse Schema
-- ClickHouse schema for analytical queries and advanced analytics

-- Cross-domain analytics events table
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
    session_id String,
    request_id String,
    response_time_ms UInt32,
    error_count UInt32,
    success_count UInt32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, insight_id)
SETTINGS index_granularity = 8192;

-- Predictive analytics results table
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
    model_accuracy Float32,
    feature_count UInt32,
    training_samples UInt64,
    country String,
    region String,
    user_id String,
    prediction_timestamp DateTime,
    model_version String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, model_id)
SETTINGS index_granularity = 8192;

-- Business process automation metrics table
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
    efficiency_gain Float32,
    country String,
    region String,
    user_id String,
    step_count UInt32,
    parallel_executions UInt32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, workflow_id)
SETTINGS index_granularity = 8192;

-- Advanced reports metrics table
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
    country String,
    data_source_count UInt32,
    visualization_count UInt32,
    ai_insights_count UInt32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, report_id)
SETTINGS index_granularity = 8192;

-- Data integration metrics table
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
    region String,
    source_system_count UInt32,
    target_system_count UInt32,
    data_quality_score Float32
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, job_id)
SETTINGS index_granularity = 8192;

-- Cross-domain correlation analysis table
CREATE TABLE cross_domain_correlations (
    analysis_date Date,
    analysis_time DateTime,
    domain_1 String,
    domain_2 String,
    correlation_coefficient Float32,
    correlation_strength String,
    p_value Float32,
    sample_size UInt64,
    confidence_level Float32,
    analysis_type String,
    country String,
    region String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(analysis_date)
ORDER BY (analysis_date, analysis_time, domain_1, domain_2)
SETTINGS index_granularity = 8192;

-- ML model performance tracking table
CREATE TABLE ml_model_performance (
    date Date,
    model_id String,
    model_name String,
    model_type String,
    target_variable String,
    accuracy_score Float32,
    precision_score Float32,
    recall_score Float32,
    f1_score Float32,
    auc_score Float32,
    training_time_seconds UInt32,
    prediction_time_ms UInt32,
    feature_importance_count UInt32,
    model_version String,
    country String,
    region String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, model_id)
SETTINGS index_granularity = 8192;

-- Business process efficiency metrics table
CREATE TABLE business_process_efficiency (
    event_date Date,
    event_time DateTime,
    process_type String,
    process_id String,
    automation_level String,
    manual_steps UInt32,
    automated_steps UInt32,
    total_steps UInt32,
    automation_percentage Float32,
    time_saved_seconds UInt32,
    cost_saved Decimal(15,2),
    error_reduction_percentage Float32,
    country String,
    region String,
    user_id String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, process_type, process_id)
SETTINGS index_granularity = 8192;

-- Data quality metrics table
CREATE TABLE data_quality_metrics (
    event_date Date,
    event_time DateTime,
    data_source String,
    quality_check_type String,
    quality_score Float32,
    completeness_score Float32,
    accuracy_score Float32,
    consistency_score Float32,
    timeliness_score Float32,
    records_checked UInt64,
    records_passed UInt64,
    records_failed UInt64,
    country String,
    region String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, data_source, quality_check_type)
SETTINGS index_granularity = 8192;

-- System performance metrics table
CREATE TABLE system_performance_metrics (
    event_date Date,
    event_time DateTime,
    service_name String,
    operation_type String,
    response_time_ms UInt32,
    cpu_usage_percent Float32,
    memory_usage_percent Float32,
    disk_usage_percent Float32,
    network_io_bytes UInt64,
    error_count UInt32,
    success_count UInt32,
    throughput_ops_per_second Float32,
    country String,
    region String
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_time, service_name, operation_type)
SETTINGS index_granularity = 8192;

-- Create materialized views for common aggregations
CREATE MATERIALIZED VIEW cross_domain_analytics_daily_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, insight_type, domain_combination)
AS SELECT
    event_date,
    insight_type,
    domain_combination,
    count() as total_events,
    sum(data_volume) as total_data_volume,
    avg(confidence_score) as avg_confidence_score,
    avg(impact_score) as avg_impact_score,
    avg(processing_time_ms) as avg_processing_time_ms,
    sum(error_count) as total_errors,
    sum(success_count) as total_successes
FROM cross_domain_analytics_events
GROUP BY event_date, insight_type, domain_combination;

CREATE MATERIALIZED VIEW predictive_analytics_daily_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (date, model_name, prediction_type)
AS SELECT
    date,
    model_name,
    prediction_type,
    count() as total_predictions,
    avg(prediction_accuracy) as avg_prediction_accuracy,
    avg(model_accuracy) as avg_model_accuracy,
    avg(feature_count) as avg_feature_count,
    sum(training_samples) as total_training_samples
FROM predictive_analytics_results
GROUP BY date, model_name, prediction_type;

CREATE MATERIALIZED VIEW business_process_automation_daily_summary
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, workflow_name, automation_level)
AS SELECT
    event_date,
    workflow_name,
    automation_level,
    count() as total_executions,
    avg(execution_time_ms) as avg_execution_time_ms,
    avg(success_rate) as avg_success_rate,
    sum(error_count) as total_errors,
    sum(cost_savings) as total_cost_savings,
    avg(efficiency_gain) as avg_efficiency_gain
FROM business_process_automation_metrics
GROUP BY event_date, workflow_name, automation_level;

-- Create views for real-time analytics
CREATE VIEW real_time_cross_domain_insights AS
SELECT
    insight_type,
    domain_combination,
    count() as insight_count,
    avg(confidence_score) as avg_confidence,
    avg(impact_score) as avg_impact,
    max(event_time) as last_updated
FROM cross_domain_analytics_events
WHERE event_date >= today() - 7
GROUP BY insight_type, domain_combination
ORDER BY avg_confidence DESC;

CREATE VIEW real_time_model_performance AS
SELECT
    model_name,
    model_type,
    count() as prediction_count,
    avg(prediction_accuracy) as avg_accuracy,
    avg(model_accuracy) as avg_model_accuracy,
    max(prediction_timestamp) as last_prediction
FROM predictive_analytics_results
WHERE date >= today() - 7
GROUP BY model_name, model_type
ORDER BY avg_accuracy DESC;

CREATE VIEW real_time_workflow_efficiency AS
SELECT
    workflow_name,
    automation_level,
    count() as execution_count,
    avg(execution_time_ms) as avg_execution_time,
    avg(success_rate) as avg_success_rate,
    sum(cost_savings) as total_savings,
    max(event_time) as last_execution
FROM business_process_automation_metrics
WHERE event_date >= today() - 7
GROUP BY workflow_name, automation_level
ORDER BY avg_success_rate DESC;
