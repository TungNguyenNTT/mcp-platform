-- Accounts Database Initialization
-- This script creates the necessary tables for user accounts and authentication

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS accounts;
USE accounts;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(255) PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role ENUM('admin', 'user', 'analyst', 'viewer') DEFAULT 'user',
    status ENUM('active', 'inactive', 'suspended') DEFAULT 'active',
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_status (status),
    INDEX idx_last_login (last_login)
);

-- User sessions table
CREATE TABLE IF NOT EXISTS user_sessions (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    session_token VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_session_token (session_token),
    INDEX idx_expires_at (expires_at),
    INDEX idx_is_active (is_active)
);

-- API keys table
CREATE TABLE IF NOT EXISTS api_keys (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    key_name VARCHAR(255) NOT NULL,
    api_key VARCHAR(255) NOT NULL UNIQUE,
    permissions JSON,
    rate_limit_per_hour INT DEFAULT 1000,
    is_active BOOLEAN DEFAULT TRUE,
    last_used TIMESTAMP NULL,
    expires_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_api_key (api_key),
    INDEX idx_is_active (is_active),
    INDEX idx_expires_at (expires_at)
);

-- User preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    preferences JSON,
    notification_settings JSON,
    dashboard_settings JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_preferences (user_id)
);

-- User activity log table
CREATE TABLE IF NOT EXISTS user_activity_log (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    activity_type VARCHAR(100) NOT NULL,
    activity_description TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_activity_type (activity_type),
    INDEX idx_created_at (created_at)
);

-- Organizations table
CREATE TABLE IF NOT EXISTS organizations (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    domain VARCHAR(255),
    status ENUM('active', 'inactive', 'suspended') DEFAULT 'active',
    settings JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_domain (domain),
    INDEX idx_status (status)
);

-- User organization memberships table
CREATE TABLE IF NOT EXISTS user_organization_memberships (
    id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    organization_id VARCHAR(255) NOT NULL,
    role ENUM('owner', 'admin', 'member', 'viewer') DEFAULT 'member',
    status ENUM('active', 'inactive', 'pending') DEFAULT 'active',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_organization (user_id, organization_id),
    INDEX idx_user_id (user_id),
    INDEX idx_organization_id (organization_id),
    INDEX idx_role (role),
    INDEX idx_status (status)
);

-- Permissions table
CREATE TABLE IF NOT EXISTS permissions (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    resource_type VARCHAR(100) NOT NULL,
    action VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_resource_type (resource_type),
    INDEX idx_action (action),
    INDEX idx_is_active (is_active)
);

-- Role permissions table
CREATE TABLE IF NOT EXISTS role_permissions (
    id VARCHAR(255) PRIMARY KEY,
    role ENUM('admin', 'user', 'analyst', 'viewer') NOT NULL,
    permission_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE,
    UNIQUE KEY unique_role_permission (role, permission_id),
    INDEX idx_role (role),
    INDEX idx_permission_id (permission_id)
);

-- Insert default permissions
INSERT IGNORE INTO permissions (id, name, description, resource_type, action) VALUES
('perm_001', 'read_products', 'Read product information', 'products', 'read'),
('perm_002', 'write_products', 'Create and update products', 'products', 'write'),
('perm_003', 'delete_products', 'Delete products', 'products', 'delete'),
('perm_004', 'read_markets', 'Read market information', 'markets', 'read'),
('perm_005', 'write_markets', 'Create and update markets', 'markets', 'write'),
('perm_006', 'delete_markets', 'Delete markets', 'markets', 'delete'),
('perm_007', 'read_trends', 'Read trend information', 'trends', 'read'),
('perm_008', 'write_trends', 'Create and update trends', 'trends', 'write'),
('perm_009', 'delete_trends', 'Delete trends', 'trends', 'delete'),
('perm_010', 'read_tracking', 'Read tracking information', 'tracking', 'read'),
('perm_011', 'write_tracking', 'Create and update tracking', 'tracking', 'write'),
('perm_012', 'delete_tracking', 'Delete tracking', 'tracking', 'delete'),
('perm_013', 'read_analytics', 'Read analytics data', 'analytics', 'read'),
('perm_014', 'write_analytics', 'Create and update analytics', 'analytics', 'write'),
('perm_015', 'admin_access', 'Full administrative access', 'system', 'admin');

-- Insert default role permissions
INSERT IGNORE INTO role_permissions (id, role, permission_id) VALUES
-- Admin role - all permissions
('rp_001', 'admin', 'perm_001'), ('rp_002', 'admin', 'perm_002'), ('rp_003', 'admin', 'perm_003'),
('rp_004', 'admin', 'perm_004'), ('rp_005', 'admin', 'perm_005'), ('rp_006', 'admin', 'perm_006'),
('rp_007', 'admin', 'perm_007'), ('rp_008', 'admin', 'perm_008'), ('rp_009', 'admin', 'perm_009'),
('rp_010', 'admin', 'perm_010'), ('rp_011', 'admin', 'perm_011'), ('rp_012', 'admin', 'perm_012'),
('rp_013', 'admin', 'perm_013'), ('rp_014', 'admin', 'perm_014'), ('rp_015', 'admin', 'perm_015'),
-- Analyst role - read/write access to most resources
('rp_016', 'analyst', 'perm_001'), ('rp_017', 'analyst', 'perm_002'), ('rp_018', 'analyst', 'perm_004'),
('rp_019', 'analyst', 'perm_005'), ('rp_020', 'analyst', 'perm_007'), ('rp_021', 'analyst', 'perm_008'),
('rp_022', 'analyst', 'perm_010'), ('rp_023', 'analyst', 'perm_011'), ('rp_024', 'analyst', 'perm_013'),
('rp_025', 'analyst', 'perm_014'),
-- User role - read access to most resources, write access to some
('rp_026', 'user', 'perm_001'), ('rp_027', 'user', 'perm_002'), ('rp_028', 'user', 'perm_004'),
('rp_029', 'user', 'perm_007'), ('rp_030', 'user', 'perm_010'), ('rp_031', 'user', 'perm_011'),
('rp_032', 'user', 'perm_013'),
-- Viewer role - read-only access
('rp_033', 'viewer', 'perm_001'), ('rp_034', 'viewer', 'perm_004'), ('rp_035', 'viewer', 'perm_007'),
('rp_036', 'viewer', 'perm_010'), ('rp_037', 'viewer', 'perm_013');

-- Create views for common queries
CREATE OR REPLACE VIEW user_summary AS
SELECT 
    u.id,
    u.username,
    u.email,
    u.first_name,
    u.last_name,
    u.role,
    u.status,
    u.last_login,
    COUNT(us.id) as active_sessions,
    COUNT(ak.id) as active_api_keys,
    u.created_at,
    u.updated_at
FROM users u
LEFT JOIN user_sessions us ON u.id = us.user_id AND us.is_active = TRUE
LEFT JOIN api_keys ak ON u.id = ak.user_id AND ak.is_active = TRUE
GROUP BY u.id, u.username, u.email, u.first_name, u.last_name, u.role, u.status, u.last_login, u.created_at, u.updated_at;

CREATE OR REPLACE VIEW organization_members AS
SELECT 
    o.id as organization_id,
    o.name as organization_name,
    o.status as organization_status,
    u.id as user_id,
    u.username,
    u.email,
    uom.role as membership_role,
    uom.status as membership_status,
    uom.joined_at
FROM organizations o
JOIN user_organization_memberships uom ON o.id = uom.organization_id
JOIN users u ON uom.user_id = u.id
WHERE o.status = 'active' AND uom.status = 'active';
