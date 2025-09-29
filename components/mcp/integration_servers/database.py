"""
Integration Servers Database Components

This module contains database access components for the Integration Servers MCP server,
including PostgreSQL and ClickHouse data access layers.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import asyncpg
import clickhouse_connect
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    IntegrationPlatform,
    IntegrationMapping,
    DataSyncJob,
    IntegrationWebhook,
    IntegrationLog,
    IntegrationQueryRequest,
    IntegrationMetricsRequest,
    IntegrationAnalyticsRequest,
)

logger = structlog.get_logger(__name__)


class DatabaseConfig:
    """Database configuration."""
    
    def __init__(
        self,
        postgres_host: str = "localhost",
        postgres_port: int = 5432,
        postgres_db: str = "integration_servers",
        postgres_user: str = "postgres",
        postgres_password: str = "password",
        clickhouse_host: str = "localhost",
        clickhouse_port: int = 8123,
        clickhouse_db: str = "integration_analytics",
        clickhouse_user: str = "default",
        clickhouse_password: str = "",
        redis_host: str = "localhost",
        redis_port: int = 6379,
        redis_db: int = 0,
    ):
        self.postgres_host = postgres_host
        self.postgres_port = postgres_port
        self.postgres_db = postgres_db
        self.postgres_user = postgres_user
        self.postgres_password = postgres_password
        self.clickhouse_host = clickhouse_host
        self.clickhouse_port = clickhouse_port
        self.clickhouse_db = clickhouse_db
        self.clickhouse_user = clickhouse_user
        self.clickhouse_password = clickhouse_password
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_db = redis_db


class DatabaseManager:
    """Database manager for Integration Servers."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize database manager."""
        self.config = config
        self.logger = logger.bind(service="database_manager")
        self.postgres_pool: Optional[asyncpg.Pool] = None
        self.clickhouse_client: Optional[clickhouse_connect.Client] = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize database connections."""
        if self._initialized:
            return
        
        try:
            # Initialize PostgreSQL connection pool
            self.postgres_pool = await asyncpg.create_pool(
                host=self.config.postgres_host,
                port=self.config.postgres_port,
                database=self.config.postgres_db,
                user=self.config.postgres_user,
                password=self.config.postgres_password,
                min_size=5,
                max_size=20,
                command_timeout=60,
            )
            self.logger.info("PostgreSQL connection pool initialized")
            
            # Initialize ClickHouse client
            self.clickhouse_client = clickhouse_connect.get_client(
                host=self.config.clickhouse_host,
                port=self.config.clickhouse_port,
                database=self.config.clickhouse_db,
                username=self.config.clickhouse_user,
                password=self.config.clickhouse_password,
            )
            self.logger.info("ClickHouse client initialized")
            
            self._initialized = True
            self.logger.info("Database manager initialized successfully")
            
        except Exception as e:
            self.logger.error("Failed to initialize database manager", error=str(e))
            raise
    
    async def close(self):
        """Close database connections."""
        try:
            if self.postgres_pool:
                await self.postgres_pool.close()
                self.logger.info("PostgreSQL connection pool closed")
            
            if self.clickhouse_client:
                self.clickhouse_client.close()
                self.logger.info("ClickHouse client closed")
            
            self._initialized = False
            self.logger.info("Database manager closed successfully")
            
        except Exception as e:
            self.logger.error("Failed to close database manager", error=str(e))
    
    async def health_check(self) -> Dict[str, Any]:
        """Check database health."""
        health_status = {
            "postgres": {"status": "unknown", "response_time_ms": None},
            "clickhouse": {"status": "unknown", "response_time_ms": None},
        }
        
        # Check PostgreSQL
        try:
            start_time = datetime.now()
            async with self.postgres_pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            health_status["postgres"] = {"status": "healthy", "response_time_ms": response_time}
        except Exception as e:
            health_status["postgres"] = {"status": "unhealthy", "error": str(e)}
        
        # Check ClickHouse
        try:
            start_time = datetime.now()
            self.clickhouse_client.command("SELECT 1")
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            health_status["clickhouse"] = {"status": "healthy", "response_time_ms": response_time}
        except Exception as e:
            health_status["clickhouse"] = {"status": "unhealthy", "error": str(e)}
        
        return health_status


class IntegrationDataAccess:
    """PostgreSQL data access for integration data."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize data access."""
        self.db_manager = db_manager
        self.logger = logger.bind(service="integration_data_access")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_integration_platform(self, platform: IntegrationPlatform) -> IntegrationPlatform:
        """Create a new integration platform."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = """
                    INSERT INTO integration_platforms 
                    (id, platform_name, platform_type, platform_version, integration_config, 
                     credentials, is_active, sync_frequency_minutes, platform_data)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    RETURNING *
                """
                row = await conn.fetchrow(
                    query,
                    platform.id,
                    platform.platform_name,
                    platform.platform_type,
                    platform.platform_version,
                    platform.integration_config,
                    platform.credentials,
                    platform.is_active,
                    platform.sync_frequency_minutes,
                    platform.platform_data,
                )
                
                self.logger.info("Integration platform created", platform_id=str(platform.id))
                return IntegrationPlatform(**dict(row))
                
        except Exception as e:
            self.logger.error("Failed to create integration platform", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_integration_platform(self, platform_id: UUID) -> Optional[IntegrationPlatform]:
        """Get integration platform by ID."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = "SELECT * FROM integration_platforms WHERE id = $1"
                row = await conn.fetchrow(query, platform_id)
                
                if row:
                    return IntegrationPlatform(**dict(row))
                return None
                
        except Exception as e:
            self.logger.error("Failed to get integration platform", platform_id=str(platform_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def list_integration_platforms(
        self, 
        platform_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[IntegrationPlatform]:
        """List integration platforms with optional filters."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                conditions = []
                params = []
                param_count = 0
                
                if platform_type:
                    param_count += 1
                    conditions.append(f"platform_type = ${param_count}")
                    params.append(platform_type)
                
                if is_active is not None:
                    param_count += 1
                    conditions.append(f"is_active = ${param_count}")
                    params.append(is_active)
                
                where_clause = " AND ".join(conditions) if conditions else "1=1"
                param_count += 1
                params.append(limit)
                param_count += 1
                params.append(offset)
                
                query = f"""
                    SELECT * FROM integration_platforms 
                    WHERE {where_clause}
                    ORDER BY created_at DESC
                    LIMIT ${param_count - 1} OFFSET ${param_count}
                """
                
                rows = await conn.fetch(query, *params)
                platforms = [IntegrationPlatform(**dict(row)) for row in rows]
                
                self.logger.info("Integration platforms listed", count=len(platforms))
                return platforms
                
        except Exception as e:
            self.logger.error("Failed to list integration platforms", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def update_integration_platform(self, platform: IntegrationPlatform) -> IntegrationPlatform:
        """Update integration platform."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = """
                    UPDATE integration_platforms 
                    SET platform_name = $2, platform_type = $3, platform_version = $4,
                        integration_config = $5, credentials = $6, is_active = $7,
                        last_sync = $8, sync_frequency_minutes = $9, platform_data = $10,
                        updated_at = NOW()
                    WHERE id = $1
                    RETURNING *
                """
                row = await conn.fetchrow(
                    query,
                    platform.id,
                    platform.platform_name,
                    platform.platform_type,
                    platform.platform_version,
                    platform.integration_config,
                    platform.credentials,
                    platform.is_active,
                    platform.last_sync,
                    platform.sync_frequency_minutes,
                    platform.platform_data,
                )
                
                self.logger.info("Integration platform updated", platform_id=str(platform.id))
                return IntegrationPlatform(**dict(row))
                
        except Exception as e:
            self.logger.error("Failed to update integration platform", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def delete_integration_platform(self, platform_id: UUID) -> bool:
        """Delete integration platform."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = "DELETE FROM integration_platforms WHERE id = $1"
                result = await conn.execute(query, platform_id)
                
                deleted = result.split()[-1] == "1"
                self.logger.info("Integration platform deleted", platform_id=str(platform_id), deleted=deleted)
                return deleted
                
        except Exception as e:
            self.logger.error("Failed to delete integration platform", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_sync_job(self, job: DataSyncJob) -> DataSyncJob:
        """Create a new sync job."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = """
                    INSERT INTO data_sync_jobs 
                    (id, job_name, platform_id, job_type, job_config, job_status, 
                     started_at, completed_at, records_processed, records_failed, 
                     error_details, job_data)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
                    RETURNING *
                """
                row = await conn.fetchrow(
                    query,
                    job.id,
                    job.job_name,
                    job.platform_id,
                    job.job_type,
                    job.job_config,
                    job.job_status,
                    job.started_at,
                    job.completed_at,
                    job.records_processed,
                    job.records_failed,
                    job.error_details,
                    job.job_data,
                )
                
                self.logger.info("Sync job created", job_id=str(job.id))
                return DataSyncJob(**dict(row))
                
        except Exception as e:
            self.logger.error("Failed to create sync job", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def update_sync_job(self, job: DataSyncJob) -> DataSyncJob:
        """Update sync job."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = """
                    UPDATE data_sync_jobs 
                    SET job_name = $2, job_type = $3, job_config = $4, job_status = $5,
                        started_at = $6, completed_at = $7, records_processed = $8,
                        records_failed = $9, error_details = $10, job_data = $11
                    WHERE id = $1
                    RETURNING *
                """
                row = await conn.fetchrow(
                    query,
                    job.id,
                    job.job_name,
                    job.job_type,
                    job.job_config,
                    job.job_status,
                    job.started_at,
                    job.completed_at,
                    job.records_processed,
                    job.records_failed,
                    job.error_details,
                    job.job_data,
                )
                
                self.logger.info("Sync job updated", job_id=str(job.id))
                return DataSyncJob(**dict(row))
                
        except Exception as e:
            self.logger.error("Failed to update sync job", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_integration_log(self, log: IntegrationLog) -> IntegrationLog:
        """Create integration log entry."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                query = """
                    INSERT INTO integration_logs 
                    (id, platform_id, log_type, log_message, log_level, log_data, log_metadata)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                    RETURNING *
                """
                row = await conn.fetchrow(
                    query,
                    log.id,
                    log.platform_id,
                    log.log_type,
                    log.log_message,
                    log.log_level,
                    log.log_data,
                    log.log_metadata,
                )
                
                self.logger.info("Integration log created", log_id=str(log.id))
                return IntegrationLog(**dict(row))
                
        except Exception as e:
            self.logger.error("Failed to create integration log", error=str(e))
            raise


class AnalyticsDataAccess:
    """ClickHouse data access for analytics data."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize analytics data access."""
        self.db_manager = db_manager
        self.logger = logger.bind(service="analytics_data_access")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_integration_metrics(self, request: IntegrationMetricsRequest) -> Dict[str, Any]:
        """Get integration performance metrics."""
        try:
            # Build query based on request parameters
            where_conditions = []
            params = []
            param_count = 0
            
            if request.platform_id:
                param_count += 1
                where_conditions.append(f"platform_id = '{request.platform_id}'")
            
            if request.metric_types:
                metric_conditions = []
                for metric_type in request.metric_types:
                    param_count += 1
                    metric_conditions.append(f"operation_type = '{metric_type}'")
                if metric_conditions:
                    where_conditions.append(f"({' OR '.join(metric_conditions)})")
            
            where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
            
            # Determine aggregation level
            if request.aggregation_level == "hourly":
                time_group = "toStartOfHour(event_time)"
            elif request.aggregation_level == "daily":
                time_group = "toDate(event_time)"
            elif request.aggregation_level == "weekly":
                time_group = "toMonday(event_time)"
            else:
                time_group = "toDate(event_time)"
            
            query = f"""
                SELECT 
                    {time_group} as time_period,
                    platform_id,
                    platform_name,
                    platform_type,
                    operation_type,
                    avg(response_time_ms) as avg_response_time_ms,
                    avg(success_rate) as avg_success_rate,
                    sum(records_processed) as total_records_processed,
                    sum(error_count) as total_errors
                FROM integration_performance_analytics
                WHERE {where_clause}
                AND event_date >= '{request.start_date.date()}'
                AND event_date <= '{request.end_date.date()}'
                GROUP BY {time_group}, platform_id, platform_name, platform_type, operation_type
                ORDER BY time_period DESC
            """
            
            result = self.db_manager.clickhouse_client.query(query)
            metrics = []
            
            for row in result.result_rows:
                metrics.append({
                    "time_period": str(row[0]),
                    "platform_id": row[1],
                    "platform_name": row[2],
                    "platform_type": row[3],
                    "operation_type": row[4],
                    "avg_response_time_ms": row[5],
                    "avg_success_rate": row[6],
                    "total_records_processed": row[7],
                    "total_errors": row[8],
                })
            
            self.logger.info("Integration metrics retrieved", count=len(metrics))
            return {
                "metrics": metrics,
                "time_range": {
                    "start": request.start_date.isoformat(),
                    "end": request.end_date.isoformat(),
                },
                "aggregation_level": request.aggregation_level,
            }
            
        except Exception as e:
            self.logger.error("Failed to get integration metrics", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_sync_analytics(self, platform_id: Optional[UUID] = None, days: int = 30) -> Dict[str, Any]:
        """Get data synchronization analytics."""
        try:
            where_clause = f"event_date >= today() - {days}"
            if platform_id:
                where_clause += f" AND platform_name = (SELECT platform_name FROM integration_platforms WHERE id = '{platform_id}')"
            
            query = f"""
                SELECT 
                    platform_name,
                    sync_type,
                    count(*) as sync_jobs,
                    avg(sync_duration_seconds) as avg_duration_seconds,
                    avg(sync_success_rate) as avg_success_rate,
                    sum(records_synced) as total_records_synced,
                    sum(data_volume_bytes) as total_data_volume_bytes
                FROM data_sync_analytics
                WHERE {where_clause}
                GROUP BY platform_name, sync_type
                ORDER BY total_records_synced DESC
            """
            
            result = self.db_manager.clickhouse_client.query(query)
            analytics = []
            
            for row in result.result_rows:
                analytics.append({
                    "platform_name": row[0],
                    "sync_type": row[1],
                    "sync_jobs": row[2],
                    "avg_duration_seconds": row[3],
                    "avg_success_rate": row[4],
                    "total_records_synced": row[5],
                    "total_data_volume_bytes": row[6],
                })
            
            self.logger.info("Sync analytics retrieved", count=len(analytics))
            return {
                "analytics": analytics,
                "period_days": days,
            }
            
        except Exception as e:
            self.logger.error("Failed to get sync analytics", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_webhook_analytics(self, platform_id: Optional[UUID] = None, days: int = 30) -> Dict[str, Any]:
        """Get webhook analytics."""
        try:
            where_clause = f"event_date >= today() - {days}"
            if platform_id:
                where_clause += f" AND platform_name = (SELECT platform_name FROM integration_platforms WHERE id = '{platform_id}')"
            
            query = f"""
                SELECT 
                    platform_name,
                    webhook_event,
                    count(*) as total_webhooks,
                    avg(response_time_ms) as avg_response_time_ms,
                    avg(response_status) as avg_response_status,
                    sum(case when response_status >= 200 and response_status < 300 then 1 else 0 end) as successful_webhooks,
                    sum(retry_count) as total_retries
                FROM webhook_analytics
                WHERE {where_clause}
                GROUP BY platform_name, webhook_event
                ORDER BY total_webhooks DESC
            """
            
            result = self.db_manager.clickhouse_client.query(query)
            analytics = []
            
            for row in result.result_rows:
                success_rate = (row[5] / row[2]) * 100 if row[2] > 0 else 0
                analytics.append({
                    "platform_name": row[0],
                    "webhook_event": row[1],
                    "total_webhooks": row[2],
                    "avg_response_time_ms": row[3],
                    "avg_response_status": row[4],
                    "successful_webhooks": row[5],
                    "success_rate": success_rate,
                    "total_retries": row[6],
                })
            
            self.logger.info("Webhook analytics retrieved", count=len(analytics))
            return {
                "analytics": analytics,
                "period_days": days,
            }
            
        except Exception as e:
            self.logger.error("Failed to get webhook analytics", error=str(e))
            raise
