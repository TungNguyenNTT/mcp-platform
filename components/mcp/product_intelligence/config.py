"""
Configuration management for Product Intelligence service.

This module provides environment-specific configuration loading,
feature flags, and configuration validation.
"""

import os
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import structlog
from pydantic import BaseModel, Field, validator

logger = structlog.get_logger(__name__)


class Environment(str, Enum):
    """Supported deployment environments."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class LogLevel(str, Enum):
    """Supported log levels."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogFormat(str, Enum):
    """Supported log formats."""
    JSON = "json"
    TEXT = "text"


class ServerConfig(BaseModel):
    """Server configuration settings."""
    host: str = Field("0.0.0.0", description="Server host")
    port: int = Field(8000, description="Server port")
    workers: int = Field(1, description="Number of worker processes")
    reload: bool = Field(False, description="Enable auto-reload")
    log_level: LogLevel = Field(LogLevel.INFO, description="Log level")
    
    @validator('port')
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('Port must be between 1 and 65535')
        return v
    
    @validator('workers')
    def validate_workers(cls, v):
        if v < 1:
            raise ValueError('Workers must be at least 1')
        return v


class DatabaseConfig(BaseModel):
    """Database configuration settings."""
    host: str = Field("localhost", description="Database host")
    port: int = Field(5432, description="Database port")
    db: str = Field("product_intelligence", description="Database name")
    user: str = Field("user", description="Database user")
    password: str = Field("password", description="Database password")
    pool_size: int = Field(5, description="Connection pool size")
    max_overflow: int = Field(10, description="Maximum pool overflow")
    
    @validator('port')
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('Port must be between 1 and 65535')
        return v
    
    @validator('pool_size', 'max_overflow')
    def validate_pool_settings(cls, v):
        if v < 0:
            raise ValueError('Pool settings must be non-negative')
        return v


class ClickHouseConfig(BaseModel):
    """ClickHouse configuration settings."""
    host: str = Field("localhost", description="ClickHouse host")
    port: int = Field(9000, description="ClickHouse port")
    db: str = Field("product_analytics", description="ClickHouse database")
    user: str = Field("user", description="ClickHouse user")
    password: str = Field("password", description="ClickHouse password")
    pool_size: int = Field(5, description="Connection pool size")
    
    @validator('port')
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('Port must be between 1 and 65535')
        return v


class RedisConfig(BaseModel):
    """Redis configuration settings."""
    host: str = Field("localhost", description="Redis host")
    port: int = Field(6379, description="Redis port")
    db: int = Field(0, description="Redis database index")
    password: Optional[str] = Field(None, description="Redis password")
    pool_size: int = Field(10, description="Connection pool size")
    
    @validator('port')
    def validate_port(cls, v):
        if not 1 <= v <= 65535:
            raise ValueError('Port must be between 1 and 65535')
        return v
    
    @validator('db')
    def validate_db(cls, v):
        if not 0 <= v <= 15:
            raise ValueError('Redis database must be between 0 and 15')
        return v


class MonitoringConfig(BaseModel):
    """Monitoring configuration settings."""
    enabled: bool = Field(True, description="Enable monitoring")
    retention_hours: int = Field(24, description="Metrics retention hours")
    alerting_enabled: bool = Field(True, description="Enable alerting")
    health_check_interval: int = Field(60, description="Health check interval in seconds")
    
    @validator('retention_hours')
    def validate_retention_hours(cls, v):
        if v < 1:
            raise ValueError('Retention hours must be at least 1')
        return v
    
    @validator('health_check_interval')
    def validate_health_check_interval(cls, v):
        if v < 5:
            raise ValueError('Health check interval must be at least 5 seconds')
        return v


class FeatureFlags(BaseModel):
    """Feature flags configuration."""
    caching: bool = Field(True, description="Enable caching")
    analytics: bool = Field(True, description="Enable analytics")
    ml_predictions: bool = Field(True, description="Enable ML predictions")
    circuit_breaker: bool = Field(True, description="Enable circuit breaker")
    rate_limiting: bool = Field(True, description="Enable rate limiting")


class LoggingConfig(BaseModel):
    """Logging configuration settings."""
    level: LogLevel = Field(LogLevel.INFO, description="Log level")
    format: LogFormat = Field(LogFormat.JSON, description="Log format")
    correlation_ids: bool = Field(True, description="Enable correlation IDs")


class PerformanceConfig(BaseModel):
    """Performance configuration settings."""
    cache_ttl_seconds: int = Field(300, description="Cache TTL in seconds")
    rate_limit_requests: int = Field(100, description="Rate limit requests per window")
    rate_limit_window: int = Field(60, description="Rate limit window in seconds")
    circuit_breaker_failure_threshold: int = Field(5, description="Circuit breaker failure threshold")
    circuit_breaker_recovery_timeout: int = Field(60, description="Circuit breaker recovery timeout in seconds")
    
    @validator('cache_ttl_seconds', 'rate_limit_window', 'circuit_breaker_recovery_timeout')
    def validate_positive_seconds(cls, v):
        if v <= 0:
            raise ValueError('Time values must be positive')
        return v
    
    @validator('rate_limit_requests', 'circuit_breaker_failure_threshold')
    def validate_positive_count(cls, v):
        if v <= 0:
            raise ValueError('Count values must be positive')
        return v


class AppConfig(BaseModel):
    """Main application configuration."""
    environment: Environment = Field(Environment.DEVELOPMENT, description="Deployment environment")
    debug_mode: bool = Field(False, description="Enable debug mode")
    mock_database: bool = Field(False, description="Use mock database")
    enable_profiling: bool = Field(False, description="Enable profiling")
    
    server: ServerConfig = Field(default_factory=ServerConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    clickhouse: ClickHouseConfig = Field(default_factory=ClickHouseConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    features: FeatureFlags = Field(default_factory=FeatureFlags)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


class ConfigManager:
    """Manages configuration loading and validation."""
    
    def __init__(self, environment: Optional[Environment] = None):
        self.environment = environment or self._detect_environment()
        self.config: Optional[AppConfig] = None
        self.logger = logger.bind(component="config_manager")
    
    def _detect_environment(self) -> Environment:
        """Detect environment from environment variables."""
        env = os.getenv("ENVIRONMENT", "development").lower()
        try:
            return Environment(env)
        except ValueError:
            self.logger.warning("Invalid environment, defaulting to development", environment=env)
            return Environment.DEVELOPMENT
    
    def load_config(self, config_path: Optional[Union[str, Path]] = None) -> AppConfig:
        """Load configuration from environment file."""
        if self.config is not None:
            return self.config
        
        # Determine config file path
        if config_path is None:
            config_dir = Path(__file__).parent.parent.parent / "projects" / "product_intelligence_project" / "config"
            config_path = config_dir / f"{self.environment.value}.env"
        
        config_path = Path(config_path)
        
        if not config_path.exists():
            self.logger.warning("Config file not found, using defaults", path=str(config_path))
            self.config = AppConfig(environment=self.environment)
            return self.config
        
        # Load environment variables from file
        self._load_env_file(config_path)
        
        # Create configuration with environment-specific overrides
        self.config = AppConfig(environment=self.environment)
        
        self.logger.info(
            "Configuration loaded",
            environment=self.environment.value,
            config_file=str(config_path),
            debug_mode=self.config.debug_mode,
        )
        
        return self.config
    
    def _load_env_file(self, config_path: Path):
        """Load environment variables from file."""
        try:
            with open(config_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        # Remove quotes if present
                        value = value.strip('"\'')
                        os.environ[key.strip()] = value
        except Exception as e:
            self.logger.error("Failed to load config file", path=str(config_path), error=str(e))
            raise
    
    def get_config(self) -> AppConfig:
        """Get current configuration."""
        if self.config is None:
            return self.load_config()
        return self.config
    
    def reload_config(self, config_path: Optional[Union[str, Path]] = None) -> AppConfig:
        """Reload configuration from file."""
        self.config = None
        return self.load_config(config_path)
    
    def validate_config(self) -> List[str]:
        """Validate current configuration and return any issues."""
        issues = []
        
        try:
            config = self.get_config()
            
            # Validate server configuration
            if config.server.workers > 1 and config.server.reload:
                issues.append("Auto-reload should be disabled in production with multiple workers")
            
            # Validate database configuration
            if config.database.pool_size > config.database.max_overflow:
                issues.append("Database pool_size should not exceed max_overflow")
            
            # Validate performance configuration
            if config.performance.rate_limit_requests < 10:
                issues.append("Rate limit requests should be at least 10 for production")
            
            if config.environment == Environment.PRODUCTION and config.debug_mode:
                issues.append("Debug mode should be disabled in production")
            
            if config.environment == Environment.PRODUCTION and config.mock_database:
                issues.append("Mock database should not be used in production")
            
        except Exception as e:
            issues.append(f"Configuration validation error: {str(e)}")
        
        return issues
    
    def get_feature_flag(self, feature_name: str) -> bool:
        """Get feature flag value."""
        config = self.get_config()
        return getattr(config.features, feature_name, False)
    
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == Environment.DEVELOPMENT
    
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == Environment.PRODUCTION
    
    def get_database_url(self) -> str:
        """Get database connection URL."""
        config = self.get_config()
        return f"postgresql://{config.database.user}:{config.database.password}@{config.database.host}:{config.database.port}/{config.database.db}"
    
    def get_clickhouse_url(self) -> str:
        """Get ClickHouse connection URL."""
        config = self.get_config()
        return f"clickhouse://{config.clickhouse.user}:{config.clickhouse.password}@{config.clickhouse.host}:{config.clickhouse.port}/{config.clickhouse.db}"
    
    def get_redis_url(self) -> str:
        """Get Redis connection URL."""
        config = self.get_config()
        if config.redis.password:
            return f"redis://:{config.redis.password}@{config.redis.host}:{config.redis.port}/{config.redis.db}"
        else:
            return f"redis://{config.redis.host}:{config.redis.port}/{config.redis.db}"


# Global config manager instance
config_manager = ConfigManager()


def get_config() -> AppConfig:
    """Get the current application configuration."""
    return config_manager.get_config()


def get_feature_flag(feature_name: str) -> bool:
    """Get a feature flag value."""
    return config_manager.get_feature_flag(feature_name)


def is_development() -> bool:
    """Check if running in development environment."""
    return config_manager.is_development()


def is_production() -> bool:
    """Check if running in production environment."""
    return config_manager.is_production()
