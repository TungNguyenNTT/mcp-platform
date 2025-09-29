-- PostgreSQL Schema for Workflow Orchestration MCP Server
-- This schema supports workflow orchestration, dependency management, and monitoring

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create schema version tracking table
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(50) PRIMARY KEY,
    description TEXT NOT NULL,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    checksum VARCHAR(64)
);

-- Insert this migration record
INSERT INTO schema_migrations (version, description, checksum) 
VALUES ('001_initial_schema', 'Initial database schema creation for Workflow Orchestration MCP Server', 'a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6')
ON CONFLICT (version) DO NOTHING;

-- Workflow definitions table
CREATE TABLE workflow_definitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_name VARCHAR(255) NOT NULL,
    workflow_type VARCHAR(100) NOT NULL,
    workflow_description TEXT,
    workflow_config JSONB NOT NULL,
    temporal_workflow_id VARCHAR(255),
    kestra_flow_id VARCHAR(255),
    workflow_status VARCHAR(20) NOT NULL DEFAULT 'draft',
    is_active BOOLEAN DEFAULT TRUE,
    created_by UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    workflow_data JSONB,
    
    -- Constraints
    CONSTRAINT workflow_status_check CHECK (workflow_status IN ('draft', 'active', 'inactive', 'archived')),
    CONSTRAINT workflow_type_check CHECK (workflow_type IN ('product_management', 'order_processing', 'inventory_management', 'customer_support', 'analytics', 'integration', 'custom'))
);

-- Workflow executions table
CREATE TABLE workflow_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflow_definitions(id) ON DELETE CASCADE,
    execution_id VARCHAR(255) UNIQUE NOT NULL,
    execution_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    execution_started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    execution_completed_at TIMESTAMP WITH TIME ZONE,
    execution_duration_seconds INTEGER,
    execution_results JSONB,
    error_details JSONB,
    created_by UUID NOT NULL,
    execution_data JSONB,
    
    -- Constraints
    CONSTRAINT execution_status_check CHECK (execution_status IN ('pending', 'running', 'completed', 'failed', 'cancelled', 'timeout')),
    CONSTRAINT execution_duration_positive CHECK (execution_duration_seconds IS NULL OR execution_duration_seconds >= 0)
);

-- Workflow dependencies table
CREATE TABLE workflow_dependencies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflow_definitions(id) ON DELETE CASCADE,
    depends_on_workflow_id UUID REFERENCES workflow_definitions(id) ON DELETE CASCADE,
    dependency_type VARCHAR(100) NOT NULL,
    dependency_conditions JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    dependency_data JSONB,
    
    -- Constraints
    CONSTRAINT dependency_type_check CHECK (dependency_type IN ('sequential', 'parallel', 'conditional', 'data_dependency', 'time_dependency')),
    CONSTRAINT no_self_dependency CHECK (workflow_id != depends_on_workflow_id)
);

-- Workflow schedules table
CREATE TABLE workflow_schedules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflow_definitions(id) ON DELETE CASCADE,
    schedule_name VARCHAR(255) NOT NULL,
    schedule_cron VARCHAR(100) NOT NULL,
    schedule_timezone VARCHAR(50) DEFAULT 'UTC',
    schedule_config JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    next_execution TIMESTAMP WITH TIME ZONE,
    last_execution TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    schedule_data JSONB
);

-- Workflow monitoring table
CREATE TABLE workflow_monitoring (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    execution_id UUID REFERENCES workflow_executions(id) ON DELETE CASCADE,
    monitoring_type VARCHAR(100) NOT NULL,
    monitoring_data JSONB NOT NULL,
    monitoring_timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    monitoring_metadata JSONB,
    
    -- Constraints
    CONSTRAINT monitoring_type_check CHECK (monitoring_type IN ('performance', 'error', 'resource', 'dependency', 'schedule', 'custom'))
);

-- Workflow templates table
CREATE TABLE workflow_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_name VARCHAR(255) NOT NULL,
    template_type VARCHAR(100) NOT NULL,
    template_description TEXT,
    template_config JSONB NOT NULL,
    is_public BOOLEAN DEFAULT FALSE,
    created_by UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    template_data JSONB,
    
    -- Constraints
    CONSTRAINT template_type_check CHECK (template_type IN ('product_management', 'order_processing', 'inventory_management', 'customer_support', 'analytics', 'integration', 'custom'))
);

-- Workflow variables table
CREATE TABLE workflow_variables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflow_definitions(id) ON DELETE CASCADE,
    variable_name VARCHAR(255) NOT NULL,
    variable_type VARCHAR(50) NOT NULL,
    variable_value JSONB,
    is_encrypted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT variable_type_check CHECK (variable_type IN ('string', 'number', 'boolean', 'object', 'array', 'secret')),
    CONSTRAINT unique_workflow_variable UNIQUE (workflow_id, variable_name)
);

-- Workflow notifications table
CREATE TABLE workflow_notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflow_definitions(id) ON DELETE CASCADE,
    execution_id UUID REFERENCES workflow_executions(id) ON DELETE CASCADE,
    notification_type VARCHAR(100) NOT NULL,
    notification_config JSONB NOT NULL,
    notification_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    sent_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT notification_type_check CHECK (notification_type IN ('email', 'slack', 'webhook', 'sms', 'push')),
    CONSTRAINT notification_status_check CHECK (notification_status IN ('pending', 'sent', 'failed', 'cancelled'))
);

-- Create indexes for performance
CREATE INDEX idx_workflow_definitions_name ON workflow_definitions(workflow_name);
CREATE INDEX idx_workflow_definitions_type ON workflow_definitions(workflow_type);
CREATE INDEX idx_workflow_definitions_status ON workflow_definitions(workflow_status);
CREATE INDEX idx_workflow_definitions_created_by ON workflow_definitions(created_by);
CREATE INDEX idx_workflow_definitions_created_at ON workflow_definitions(created_at);

CREATE INDEX idx_workflow_executions_workflow_id ON workflow_executions(workflow_id);
CREATE INDEX idx_workflow_executions_execution_id ON workflow_executions(execution_id);
CREATE INDEX idx_workflow_executions_status ON workflow_executions(execution_status);
CREATE INDEX idx_workflow_executions_started_at ON workflow_executions(execution_started_at);
CREATE INDEX idx_workflow_executions_created_by ON workflow_executions(created_by);

CREATE INDEX idx_workflow_dependencies_workflow_id ON workflow_dependencies(workflow_id);
CREATE INDEX idx_workflow_dependencies_depends_on ON workflow_dependencies(depends_on_workflow_id);
CREATE INDEX idx_workflow_dependencies_type ON workflow_dependencies(dependency_type);
CREATE INDEX idx_workflow_dependencies_active ON workflow_dependencies(is_active);

CREATE INDEX idx_workflow_schedules_workflow_id ON workflow_schedules(workflow_id);
CREATE INDEX idx_workflow_schedules_active ON workflow_schedules(is_active);
CREATE INDEX idx_workflow_schedules_next_execution ON workflow_schedules(next_execution);

CREATE INDEX idx_workflow_monitoring_execution_id ON workflow_monitoring(execution_id);
CREATE INDEX idx_workflow_monitoring_type ON workflow_monitoring(monitoring_type);
CREATE INDEX idx_workflow_monitoring_timestamp ON workflow_monitoring(monitoring_timestamp);

CREATE INDEX idx_workflow_templates_type ON workflow_templates(template_type);
CREATE INDEX idx_workflow_templates_public ON workflow_templates(is_public);
CREATE INDEX idx_workflow_templates_created_by ON workflow_templates(created_by);

CREATE INDEX idx_workflow_variables_workflow_id ON workflow_variables(workflow_id);
CREATE INDEX idx_workflow_variables_name ON workflow_variables(variable_name);

CREATE INDEX idx_workflow_notifications_workflow_id ON workflow_notifications(workflow_id);
CREATE INDEX idx_workflow_notifications_execution_id ON workflow_notifications(execution_id);
CREATE INDEX idx_workflow_notifications_status ON workflow_notifications(notification_status);

-- Create triggers for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_workflow_definitions_updated_at BEFORE UPDATE ON workflow_definitions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_workflow_dependencies_updated_at BEFORE UPDATE ON workflow_dependencies FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_workflow_schedules_updated_at BEFORE UPDATE ON workflow_schedules FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_workflow_templates_updated_at BEFORE UPDATE ON workflow_templates FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_workflow_variables_updated_at BEFORE UPDATE ON workflow_variables FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create views for common queries
CREATE VIEW active_workflows AS
SELECT 
    wd.id,
    wd.workflow_name,
    wd.workflow_type,
    wd.workflow_status,
    wd.created_at,
    wd.updated_at,
    COUNT(we.id) as execution_count,
    COUNT(CASE WHEN we.execution_status = 'completed' THEN 1 END) as completed_count,
    COUNT(CASE WHEN we.execution_status = 'failed' THEN 1 END) as failed_count
FROM workflow_definitions wd
LEFT JOIN workflow_executions we ON wd.id = we.workflow_id
WHERE wd.is_active = TRUE
GROUP BY wd.id, wd.workflow_name, wd.workflow_type, wd.workflow_status, wd.created_at, wd.updated_at;

CREATE VIEW workflow_performance AS
SELECT 
    wd.id as workflow_id,
    wd.workflow_name,
    wd.workflow_type,
    COUNT(we.id) as total_executions,
    COUNT(CASE WHEN we.execution_status = 'completed' THEN 1 END) as successful_executions,
    COUNT(CASE WHEN we.execution_status = 'failed' THEN 1 END) as failed_executions,
    AVG(we.execution_duration_seconds) as avg_duration_seconds,
    MIN(we.execution_duration_seconds) as min_duration_seconds,
    MAX(we.execution_duration_seconds) as max_duration_seconds,
    ROUND(
        COUNT(CASE WHEN we.execution_status = 'completed' THEN 1 END)::numeric / 
        NULLIF(COUNT(we.id), 0) * 100, 2
    ) as success_rate_percent
FROM workflow_definitions wd
LEFT JOIN workflow_executions we ON wd.id = we.workflow_id
WHERE wd.is_active = TRUE
GROUP BY wd.id, wd.workflow_name, wd.workflow_type;

-- Create functions for common operations
CREATE OR REPLACE FUNCTION get_workflow_dependencies(workflow_uuid UUID)
RETURNS TABLE(
    dependency_id UUID,
    depends_on_workflow_id UUID,
    depends_on_workflow_name VARCHAR(255),
    dependency_type VARCHAR(100),
    dependency_conditions JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        wd.id as dependency_id,
        wd.depends_on_workflow_id,
        wd2.workflow_name as depends_on_workflow_name,
        wd.dependency_type,
        wd.dependency_conditions
    FROM workflow_dependencies wd
    JOIN workflow_definitions wd2 ON wd.depends_on_workflow_id = wd2.id
    WHERE wd.workflow_id = workflow_uuid
    AND wd.is_active = TRUE;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_workflow_execution_history(workflow_uuid UUID, limit_count INTEGER DEFAULT 10)
RETURNS TABLE(
    execution_id UUID,
    execution_status VARCHAR(20),
    execution_started_at TIMESTAMP WITH TIME ZONE,
    execution_completed_at TIMESTAMP WITH TIME ZONE,
    execution_duration_seconds INTEGER,
    has_error BOOLEAN
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        we.id as execution_id,
        we.execution_status,
        we.execution_started_at,
        we.execution_completed_at,
        we.execution_duration_seconds,
        (we.error_details IS NOT NULL) as has_error
    FROM workflow_executions we
    WHERE we.workflow_id = workflow_uuid
    ORDER BY we.execution_started_at DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;
