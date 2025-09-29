"""
Dropshipping Automation Database Components
Handles database operations for automation workflows, platform integrations, and analytics.
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import asyncpg
import clickhouse_connect
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    WorkflowExecutionRequest,
    WorkflowExecutionResponse,
    PlatformIntegrationRequest,
    PlatformIntegrationResponse,
    ProcessOptimizationRequest,
    ProcessOptimizationResponse,
    ExceptionHandlingRequest,
    ExceptionHandlingResponse,
    PerformanceMonitoringRequest,
    PerformanceMonitoringResponse,
    WorkflowDefinition,
    PlatformSyncRequest,
    PlatformSyncResponse,
    AutomationTask,
    DatabaseQueryResult,
    SyncResult,
)

logger = structlog.get_logger(__name__)


class DatabaseConfig:
    """Database configuration."""
    
    def __init__(
        self,
        postgres_url: str = "postgresql://postgres:password@localhost:5432/dropshipping_automation",
        clickhouse_url: str = "http://localhost:8123",
        redis_url: str = "redis://localhost:6379/0",
        max_connections: int = 20,
        min_connections: int = 5,
        connection_timeout: int = 30,
    ):
        self.postgres_url = postgres_url
        self.clickhouse_url = clickhouse_url
        self.redis_url = redis_url
        self.max_connections = max_connections
        self.min_connections = min_connections
        self.connection_timeout = connection_timeout


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.postgres_pool: Optional[asyncpg.Pool] = None
        self.clickhouse_client: Optional[clickhouse_connect.Client] = None
        self.logger = logger.bind(component="database_manager")
    
    async def initialize(self):
        """Initialize database connections."""
        try:
            # Initialize PostgreSQL connection pool
            self.postgres_pool = await asyncpg.create_pool(
                self.config.postgres_url,
                min_size=self.config.min_connections,
                max_size=self.config.max_connections,
                command_timeout=self.config.connection_timeout,
            )
            self.logger.info("PostgreSQL connection pool initialized")
            
            # Initialize ClickHouse client
            self.clickhouse_client = clickhouse_connect.get_client(
                host='localhost',
                port=8123,
                database='dropshipping_automation_analytics'
            )
            self.logger.info("ClickHouse client initialized")
            
        except Exception as e:
            self.logger.error("Failed to initialize database connections", error=str(e))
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
                
        except Exception as e:
            self.logger.error("Error closing database connections", error=str(e))
    
    async def health_check(self) -> Dict[str, Any]:
        """Check database health."""
        health_status = {
            "postgres": {"status": "unknown", "response_time_ms": None},
            "clickhouse": {"status": "unknown", "response_time_ms": None},
        }
        
        # Check PostgreSQL
        if self.postgres_pool:
            try:
                start_time = datetime.now()
                async with self.postgres_pool.acquire() as conn:
                    await conn.fetchval("SELECT 1")
                response_time = (datetime.now() - start_time).total_seconds() * 1000
                health_status["postgres"] = {
                    "status": "healthy",
                    "response_time_ms": round(response_time, 2)
                }
            except Exception as e:
                health_status["postgres"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
        
        # Check ClickHouse
        if self.clickhouse_client:
            try:
                start_time = datetime.now()
                self.clickhouse_client.query("SELECT 1")
                response_time = (datetime.now() - start_time).total_seconds() * 1000
                health_status["clickhouse"] = {
                    "status": "healthy",
                    "response_time_ms": round(response_time, 2)
                }
            except Exception as e:
                health_status["clickhouse"] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
        
        return health_status


class WorkflowDataAccess:
    """Data access layer for workflow operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="workflow_data_access")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_workflow_execution(self, request: WorkflowExecutionRequest) -> WorkflowExecutionResponse:
        """Create a new workflow execution."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                execution_id = uuid4()
                
                # Insert workflow execution
                await conn.execute("""
                    INSERT INTO workflow_executions 
                    (id, workflow_id, execution_status, execution_data, created_by)
                    VALUES ($1, $2, $3, $4, $5)
                """, execution_id, request.workflow_id, "pending", 
                json.dumps(request.execution_data), request.created_by)
                
                self.logger.info("Workflow execution created", execution_id=str(execution_id))
                
                return WorkflowExecutionResponse(
                    execution_id=execution_id,
                    workflow_id=request.workflow_id,
                    status="pending",
                    started_at=datetime.now(timezone.utc)
                )
                
        except Exception as e:
            self.logger.error("Failed to create workflow execution", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_workflow_execution(self, execution_id: UUID) -> Optional[WorkflowExecutionResponse]:
        """Get workflow execution by ID."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                row = await conn.fetchrow("""
                    SELECT id, workflow_id, execution_status, execution_started_at, 
                           execution_completed_at, execution_results, error_details, created_by
                    FROM workflow_executions 
                    WHERE id = $1
                """, execution_id)
                
                if not row:
                    return None
                
                # Calculate duration
                duration_seconds = None
                if row['execution_completed_at'] and row['execution_started_at']:
                    duration_seconds = (row['execution_completed_at'] - row['execution_started_at']).total_seconds()
                
                return WorkflowExecutionResponse(
                    execution_id=row['id'],
                    workflow_id=row['workflow_id'],
                    status=row['execution_status'],
                    started_at=row['execution_started_at'],
                    completed_at=row['execution_completed_at'],
                    duration_seconds=duration_seconds,
                    results=json.loads(row['execution_results']) if row['execution_results'] else None,
                    error_details=json.loads(row['error_details']) if row['error_details'] else None
                )
                
        except Exception as e:
            self.logger.error("Failed to get workflow execution", execution_id=str(execution_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def update_workflow_execution(self, execution_id: UUID, updates: Dict[str, Any]) -> bool:
        """Update workflow execution."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                # Build dynamic update query
                set_clauses = []
                values = []
                param_count = 1
                
                for key, value in updates.items():
                    if key == 'execution_results' or key == 'error_details':
                        value = json.dumps(value)
                    set_clauses.append(f"{key} = ${param_count}")
                    values.append(value)
                    param_count += 1
                
                if not set_clauses:
                    return False
                
                values.append(execution_id)
                query = f"""
                    UPDATE workflow_executions 
                    SET {', '.join(set_clauses)}
                    WHERE id = ${param_count}
                """
                
                result = await conn.execute(query, *values)
                updated = result.split()[-1] == '1'
                
                self.logger.info("Workflow execution updated", execution_id=str(execution_id), updated=updated)
                return updated
                
        except Exception as e:
            self.logger.error("Failed to update workflow execution", execution_id=str(execution_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def list_workflow_executions(self, limit: int = 10, offset: int = 0) -> List[WorkflowExecutionResponse]:
        """List workflow executions with pagination."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                rows = await conn.fetch("""
                    SELECT id, workflow_id, execution_status, execution_started_at, 
                           execution_completed_at, execution_results, error_details, created_by
                    FROM workflow_executions 
                    ORDER BY execution_started_at DESC
                    LIMIT $1 OFFSET $2
                """, limit, offset)
                
                executions = []
                for row in rows:
                    # Calculate duration
                    duration_seconds = None
                    if row['execution_completed_at'] and row['execution_started_at']:
                        duration_seconds = (row['execution_completed_at'] - row['execution_started_at']).total_seconds()
                    
                    executions.append(WorkflowExecutionResponse(
                        execution_id=row['id'],
                        workflow_id=row['workflow_id'],
                        status=row['execution_status'],
                        started_at=row['execution_started_at'],
                        completed_at=row['execution_completed_at'],
                        duration_seconds=duration_seconds,
                        results=json.loads(row['execution_results']) if row['execution_results'] else None,
                        error_details=json.loads(row['error_details']) if row['error_details'] else None
                    ))
                
                return executions
                
        except Exception as e:
            self.logger.error("Failed to list workflow executions", error=str(e))
            raise


class PlatformIntegrationDataAccess:
    """Data access layer for platform integration operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="platform_integration_data_access")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_platform_integration(self, request: PlatformIntegrationRequest) -> PlatformIntegrationResponse:
        """Create a new platform integration."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                integration_id = uuid4()
                
                # Insert platform integration
                await conn.execute("""
                    INSERT INTO platform_integrations 
                    (id, platform_name, platform_type, integration_config, credentials, is_active, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                """, integration_id, request.platform_name, request.platform_type.value,
                json.dumps(request.integration_config), json.dumps(request.credentials),
                request.is_active, datetime.now(timezone.utc), datetime.now(timezone.utc))
                
                self.logger.info("Platform integration created", integration_id=str(integration_id))
                
                return PlatformIntegrationResponse(
                    integration_id=integration_id,
                    platform_name=request.platform_name,
                    platform_type=request.platform_type,
                    status="active" if request.is_active else "inactive",
                    sync_frequency_minutes=request.sync_frequency_minutes,
                    is_active=request.is_active
                )
                
        except Exception as e:
            self.logger.error("Failed to create platform integration", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_platform_integration(self, integration_id: UUID) -> Optional[PlatformIntegrationResponse]:
        """Get platform integration by ID."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                row = await conn.fetchrow("""
                    SELECT id, platform_name, platform_type, is_active, last_sync, created_at, updated_at
                    FROM platform_integrations 
                    WHERE id = $1
                """, integration_id)
                
                if not row:
                    return None
                
                return PlatformIntegrationResponse(
                    integration_id=row['id'],
                    platform_name=row['platform_name'],
                    platform_type=row['platform_type'],
                    status="active" if row['is_active'] else "inactive",
                    last_sync=row['last_sync'],
                    sync_frequency_minutes=60,  # Default value
                    is_active=row['is_active']
                )
                
        except Exception as e:
            self.logger.error("Failed to get platform integration", integration_id=str(integration_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def update_platform_integration(self, integration_id: UUID, is_active: bool) -> bool:
        """Update platform integration status."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                await conn.execute("""
                    UPDATE platform_integrations 
                    SET is_active = $1, updated_at = $2
                    WHERE id = $3
                """, is_active, datetime.now(timezone.utc), integration_id)
                
                self.logger.info("Platform integration updated", integration_id=str(integration_id), is_active=is_active)
                return True
                
        except Exception as e:
            self.logger.error("Failed to update platform integration", integration_id=str(integration_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def list_platform_integrations(self, limit: int = 10, offset: int = 0) -> List[PlatformIntegrationResponse]:
        """List platform integrations with pagination."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                rows = await conn.fetch("""
                    SELECT id, platform_name, platform_type, integration_config, 
                           credentials, is_active, last_sync, created_at, updated_at
                    FROM platform_integrations 
                    ORDER BY created_at DESC
                    LIMIT $1 OFFSET $2
                """, limit, offset)
                
                integrations = []
                for row in rows:
                    integrations.append(PlatformIntegrationResponse(
                        integration_id=row['id'],
                        platform_name=row['platform_name'],
                        platform_type=row['platform_type'],
                        status="active" if row['is_active'] else "inactive",
                        last_sync=row['last_sync'],
                        sync_frequency_minutes=60,  # Default value
                        is_active=row['is_active']
                    ))
                
                return integrations
                
        except Exception as e:
            self.logger.error("Failed to list platform integrations", error=str(e))
            raise


class ProcessOptimizationDataAccess:
    """Data access layer for process optimization operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="process_optimization_data_access")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def create_optimization_rule(self, request: ProcessOptimizationRequest) -> ProcessOptimizationResponse:
        """Create a new process optimization rule."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                rule_id = uuid4()
                
                # Insert optimization rule
                await conn.execute("""
                    INSERT INTO process_optimization_rules 
                    (id, rule_name, rule_type, rule_conditions, rule_actions, rule_priority, is_active, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                """, rule_id, request.rule_name, request.rule_type.value,
                json.dumps(request.rule_conditions), json.dumps(request.rule_actions),
                request.priority, request.is_active, datetime.now(timezone.utc), datetime.now(timezone.utc))
                
                self.logger.info("Process optimization rule created", rule_id=str(rule_id))
                
                return ProcessOptimizationResponse(
                    rule_id=rule_id,
                    rule_name=request.rule_name,
                    rule_type=request.rule_type,
                    is_active=request.is_active,
                    priority=request.priority
                )
                
        except Exception as e:
            self.logger.error("Failed to create process optimization rule", error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_optimization_rule(self, rule_id: UUID) -> Optional[ProcessOptimizationResponse]:
        """Get process optimization rule by ID."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                row = await conn.fetchrow("""
                    SELECT id, rule_name, rule_type, rule_conditions, rule_actions, 
                           rule_priority, is_active, created_at, updated_at
                    FROM process_optimization_rules 
                    WHERE id = $1
                """, rule_id)
                
                if not row:
                    return None
                
                return ProcessOptimizationResponse(
                    rule_id=row['id'],
                    rule_name=row['rule_name'],
                    rule_type=row['rule_type'],
                    is_active=row['is_active'],
                    priority=row['rule_priority']
                )
                
        except Exception as e:
            self.logger.error("Failed to get process optimization rule", rule_id=str(rule_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def update_optimization_rule(self, rule_id: UUID, is_active: bool) -> bool:
        """Update process optimization rule status."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                await conn.execute("""
                    UPDATE process_optimization_rules 
                    SET is_active = $1, updated_at = $2
                    WHERE id = $3
                """, is_active, datetime.now(timezone.utc), rule_id)
                
                self.logger.info("Process optimization rule updated", rule_id=str(rule_id), is_active=is_active)
                return True
                
        except Exception as e:
            self.logger.error("Failed to update process optimization rule", rule_id=str(rule_id), error=str(e))
            raise
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def list_optimization_rules(self, limit: int = 10, offset: int = 0) -> List[ProcessOptimizationResponse]:
        """List process optimization rules with pagination."""
        try:
            async with self.db_manager.postgres_pool.acquire() as conn:
                rows = await conn.fetch("""
                    SELECT id, rule_name, rule_type, rule_conditions, rule_actions, 
                           rule_priority, is_active, created_at, updated_at
                    FROM process_optimization_rules 
                    ORDER BY created_at DESC
                    LIMIT $1 OFFSET $2
                """, limit, offset)
                
                rules = []
                for row in rows:
                    rules.append(ProcessOptimizationResponse(
                        rule_id=row['id'],
                        rule_name=row['rule_name'],
                        rule_type=row['rule_type'],
                        is_active=row['is_active'],
                        priority=row['rule_priority']
                    ))
                
                return rules
                
        except Exception as e:
            self.logger.error("Failed to list process optimization rules", error=str(e))
            raise


class AnalyticsDataAccess:
    """Data access layer for analytics operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="analytics_data_access")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def insert_workflow_analytics(self, analytics_data: List[Dict[str, Any]]) -> bool:
        """Insert workflow execution analytics data."""
        try:
            if not self.db_manager.clickhouse_client:
                self.logger.warning("ClickHouse client not available, skipping analytics insert")
                return False
            
            # Prepare data for ClickHouse
            clickhouse_data = []
            for data in analytics_data:
                clickhouse_data.append([
                    data.get('event_date'),
                    data.get('event_time'),
                    data.get('workflow_id'),
                    data.get('workflow_name'),
                    data.get('workflow_type'),
                    data.get('execution_status'),
                    data.get('execution_duration_seconds', 0),
                    data.get('steps_completed', 0),
                    data.get('total_steps', 0),
                    data.get('success_rate', 0.0),
                    data.get('country', 'US'),
                    data.get('user_id', ''),
                    data.get('session_id', '')
                ])
            
            # Insert into ClickHouse
            self.db_manager.clickhouse_client.insert(
                'workflow_execution_analytics',
                clickhouse_data,
                column_names=[
                    'event_date', 'event_time', 'workflow_id', 'workflow_name',
                    'workflow_type', 'execution_status', 'execution_duration_seconds',
                    'steps_completed', 'total_steps', 'success_rate', 'country',
                    'user_id', 'session_id'
                ]
            )
            
            self.logger.info("Workflow analytics data inserted", record_count=len(clickhouse_data))
            return True
            
        except Exception as e:
            self.logger.error("Failed to insert workflow analytics", error=str(e))
            return False
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_workflow_analytics(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Get workflow analytics data for date range."""
        try:
            if not self.db_manager.clickhouse_client:
                self.logger.warning("ClickHouse client not available, returning empty analytics")
                return []
            
            query = """
                SELECT 
                    event_date,
                    workflow_type,
                    execution_status,
                    count() as execution_count,
                    avg(execution_duration_seconds) as avg_duration_seconds,
                    avg(success_rate) as avg_success_rate
                FROM workflow_execution_analytics
                WHERE event_date >= %(start_date)s AND event_date <= %(end_date)s
                GROUP BY event_date, workflow_type, execution_status
                ORDER BY event_date DESC
            """
            
            result = self.db_manager.clickhouse_client.query(
                query,
                parameters={
                    'start_date': start_date.date(),
                    'end_date': end_date.date()
                }
            )
            
            analytics_data = []
            for row in result.result_rows:
                analytics_data.append({
                    'event_date': str(row[0]),
                    'workflow_type': row[1],
                    'execution_status': row[2],
                    'execution_count': row[3],
                    'avg_duration_seconds': round(row[4], 2),
                    'avg_success_rate': round(row[5], 3)
                })
            
            self.logger.info("Workflow analytics retrieved", record_count=len(analytics_data))
            return analytics_data
            
        except Exception as e:
            self.logger.error("Failed to get workflow analytics", error=str(e))
            return []
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_platform_analytics(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Get platform analytics data for date range."""
        try:
            if not self.db_manager.clickhouse_client:
                self.logger.warning("ClickHouse client not available, returning empty analytics")
                return []
            
            query = """
                SELECT 
                    event_date,
                    platform_name,
                    platform_type,
                    integration_status,
                    count() as integration_count,
                    avg(sync_duration_seconds) as avg_sync_duration_seconds,
                    avg(success_rate) as avg_success_rate
                FROM platform_integration_analytics
                WHERE event_date >= %(start_date)s AND event_date <= %(end_date)s
                GROUP BY event_date, platform_name, platform_type, integration_status
                ORDER BY event_date DESC
            """
            
            result = self.db_manager.clickhouse_client.query(
                query,
                parameters={'start_date': start_date.strftime('%Y-%m-%d'), 'end_date': end_date.strftime('%Y-%m-%d')}
            )
            
            analytics_data = []
            for row in result.result_rows:
                analytics_data.append({
                    'event_date': row[0],
                    'platform_name': row[1],
                    'platform_type': row[2],
                    'integration_status': row[3],
                    'integration_count': row[4],
                    'avg_sync_duration_seconds': row[5],
                    'avg_success_rate': row[6]
                })
            
            return analytics_data
            
        except Exception as e:
            self.logger.error("Failed to get platform analytics", error=str(e))
            return []
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_optimization_analytics(self, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
        """Get optimization analytics data for date range."""
        try:
            if not self.db_manager.clickhouse_client:
                self.logger.warning("ClickHouse client not available, returning empty analytics")
                return []
            
            query = """
                SELECT 
                    event_date,
                    rule_name,
                    rule_type,
                    rule_status,
                    count() as rule_application_count,
                    avg(performance_improvement) as avg_performance_improvement,
                    avg(execution_time_seconds) as avg_execution_time_seconds
                FROM process_optimization_analytics
                WHERE event_date >= %(start_date)s AND event_date <= %(end_date)s
                GROUP BY event_date, rule_name, rule_type, rule_status
                ORDER BY event_date DESC
            """
            
            result = self.db_manager.clickhouse_client.query(
                query,
                parameters={'start_date': start_date.strftime('%Y-%m-%d'), 'end_date': end_date.strftime('%Y-%m-%d')}
            )
            
            analytics_data = []
            for row in result.result_rows:
                analytics_data.append({
                    'event_date': row[0],
                    'rule_name': row[1],
                    'rule_type': row[2],
                    'rule_status': row[3],
                    'rule_application_count': row[4],
                    'avg_performance_improvement': row[5],
                    'avg_execution_time_seconds': row[6]
                })
            
            return analytics_data
            
        except Exception as e:
            self.logger.error("Failed to get optimization analytics", error=str(e))
            return []


class DatabaseQueryExecutor:
    """Executes database queries and returns results."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="database_query_executor")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def execute_query(self, query: str, limit: int = 100) -> DatabaseQueryResult:
        """Execute a database query and return results."""
        try:
            start_time = datetime.now()
            
            async with self.db_manager.postgres_pool.acquire() as conn:
                # Add LIMIT clause if not present
                if 'LIMIT' not in query.upper():
                    query = f"{query.rstrip(';')} LIMIT {limit}"
                
                # Execute query
                rows = await conn.fetch(query)
                
                # Convert rows to dictionaries
                results = [dict(row) for row in rows]
                
                # Get column names
                columns = list(results[0].keys()) if results else []
                
                # Calculate execution time
                execution_time = (datetime.now() - start_time).total_seconds()
                
                self.logger.info("Database query executed", 
                               row_count=len(results), execution_time=execution_time)
                
                return DatabaseQueryResult(
                    query=query,
                    results=results,
                    row_count=len(results),
                    execution_time=execution_time,
                    columns=columns
                )
                
        except Exception as e:
            self.logger.error("Failed to execute database query", query=query[:100], error=str(e))
            return DatabaseQueryResult(
                query=query,
                results=[],
                row_count=0,
                execution_time=0.0,
                columns=[],
                error=str(e)
            )
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def execute_analytics_query(self, query: str, params: List[Any] = None) -> List[List[Any]]:
        """Execute analytics query using ClickHouse."""
        try:
            if not self.db_manager.clickhouse_client:
                self.logger.warning("ClickHouse client not available")
                return []
            
            start_time = time.time()
            
            # Execute query with parameters
            if params:
                # Convert parameters to dictionary format for ClickHouse
                param_dict = {f'param_{i}': param for i, param in enumerate(params)}
                result = self.db_manager.clickhouse_client.query(query, parameters=param_dict)
            else:
                result = self.db_manager.clickhouse_client.query(query)
            
            execution_time = time.time() - start_time
            
            self.logger.info("Analytics query executed", 
                           query=query[:100], 
                           row_count=len(result.result_rows),
                           execution_time=execution_time)
            
            return result.result_rows
            
        except Exception as e:
            self.logger.error("Failed to execute analytics query", query=query[:100], error=str(e))
            raise
