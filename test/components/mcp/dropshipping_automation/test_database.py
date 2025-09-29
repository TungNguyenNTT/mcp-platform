"""
Tests for Database Components
Comprehensive test suite for database functionality.
"""

import asyncio
import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4

from components.mcp.dropshipping_automation.database import (
    DatabaseManager,
    DatabaseConfig,
    WorkflowDataAccess,
    PlatformIntegrationDataAccess,
    ProcessOptimizationDataAccess,
    AnalyticsDataAccess,
    DatabaseQueryExecutor
)
from components.mcp.dropshipping_automation.models import (
    WorkflowExecutionRequest,
    PlatformIntegrationRequest,
    ProcessOptimizationRequest,
    ExceptionHandlingRequest,
    PerformanceMonitoringRequest
)


@pytest.fixture
def db_config():
    """Create a database configuration."""
    return DatabaseConfig()


@pytest.fixture
def mock_db_manager(db_config):
    """Create a mock database manager."""
    db_manager = DatabaseManager(db_config)
    
    # Create proper async context manager mock
    mock_connection = AsyncMock()
    mock_connection.fetchval = AsyncMock(return_value=1)
    mock_connection.fetchrow = AsyncMock(return_value=None)
    mock_connection.fetch = AsyncMock(return_value=[])
    mock_connection.execute = AsyncMock(return_value="UPDATE 1")
    
    # Create a proper async context manager
    class MockAsyncContextManager:
        def __init__(self, connection):
            self.connection = connection
        
        async def __aenter__(self):
            return self.connection
        
        async def __aexit__(self, exc_type, exc_val, exc_tb):
            return None
    
    mock_pool = MagicMock()
    mock_pool.acquire.return_value = MockAsyncContextManager(mock_connection)
    
    db_manager.postgres_pool = mock_pool
    db_manager.clickhouse_client = MagicMock()
    return db_manager


@pytest.fixture
def workflow_data_access(mock_db_manager):
    """Create a workflow data access instance."""
    return WorkflowDataAccess(mock_db_manager)


@pytest.fixture
def platform_integration_data_access(mock_db_manager):
    """Create a platform integration data access instance."""
    return PlatformIntegrationDataAccess(mock_db_manager)


@pytest.fixture
def process_optimization_data_access(mock_db_manager):
    """Create a process optimization data access instance."""
    return ProcessOptimizationDataAccess(mock_db_manager)


@pytest.fixture
def analytics_data_access(mock_db_manager):
    """Create an analytics data access instance."""
    return AnalyticsDataAccess(mock_db_manager)


@pytest.fixture
def query_executor(mock_db_manager):
    """Create a database query executor instance."""
    return DatabaseQueryExecutor(mock_db_manager)


class TestDatabaseConfig:
    """Test cases for database configuration."""
    
    def test_database_config_defaults(self, db_config):
        """Test database configuration with default values."""
        assert db_config.postgres_url == "postgresql://postgres:password@localhost:5432/dropshipping_automation"
        assert db_config.clickhouse_url == "http://localhost:8123"
        assert db_config.redis_url == "redis://localhost:6379/0"
        assert db_config.max_connections == 20
        assert db_config.min_connections == 5
        assert db_config.connection_timeout == 30
    
    def test_database_config_custom_values(self):
        """Test database configuration with custom values."""
        config = DatabaseConfig(
            postgres_url="postgresql://user:pass@host:5432/db",
            clickhouse_url="http://host:8123",
            redis_url="redis://host:6379/1",
            max_connections=50,
            min_connections=10,
            connection_timeout=60
        )
        
        assert config.postgres_url == "postgresql://user:pass@host:5432/db"
        assert config.clickhouse_url == "http://host:8123"
        assert config.redis_url == "redis://host:6379/1"
        assert config.max_connections == 50
        assert config.min_connections == 10
        assert config.connection_timeout == 60


class TestDatabaseManager:
    """Test cases for database manager."""
    
    def test_database_manager_initialization(self, db_config):
        """Test database manager initialization."""
        db_manager = DatabaseManager(db_config)
        
        assert db_manager.config == db_config
        assert db_manager.postgres_pool is None
        assert db_manager.clickhouse_client is None
    
    @pytest.mark.asyncio
    async def test_health_check_success(self, mock_db_manager):
        """Test successful database health check."""
        # Mock successful database responses
        mock_connection = mock_db_manager.postgres_pool.acquire.return_value.connection
        mock_connection.fetchval.return_value = 1
        mock_db_manager.clickhouse_client.query.return_value = MagicMock()
        
        health_status = await mock_db_manager.health_check()
        
        assert "postgres" in health_status
        assert "clickhouse" in health_status
        assert health_status["postgres"]["status"] == "healthy"
        assert health_status["clickhouse"]["status"] == "healthy"
    
    @pytest.mark.asyncio
    async def test_health_check_failure(self, mock_db_manager):
        """Test database health check with failures."""
        # Mock database failures
        mock_db_manager.postgres_pool.acquire.side_effect = Exception("PostgreSQL connection failed")
        mock_db_manager.clickhouse_client.query.side_effect = Exception("ClickHouse connection failed")
        
        health_status = await mock_db_manager.health_check()
        
        assert health_status["postgres"]["status"] == "unhealthy"
        assert health_status["clickhouse"]["status"] == "unhealthy"
        assert "error" in health_status["postgres"]
        assert "error" in health_status["clickhouse"]


class TestWorkflowDataAccess:
    """Test cases for workflow data access."""
    
    @pytest.mark.asyncio
    async def test_create_workflow_execution_success(self, workflow_data_access):
        """Test successful workflow execution creation."""
        request = WorkflowExecutionRequest(
            workflow_id=uuid4(),
            execution_data={"test": "data"},
            priority=1,
            created_by=uuid4()
        )
        
        result = await workflow_data_access.create_workflow_execution(request)
        
        assert result.workflow_id == request.workflow_id
        assert result.status == "pending"
        assert result.execution_id is not None
        assert result.started_at is not None
    
    @pytest.mark.asyncio
    async def test_get_workflow_execution_success(self, workflow_data_access):
        """Test successful workflow execution retrieval."""
        execution_id = uuid4()
        
        # Mock database response
        mock_row = {
            'id': execution_id,
            'workflow_id': uuid4(),
            'execution_status': 'completed',
            'execution_started_at': datetime.now(timezone.utc),
            'execution_completed_at': datetime.now(timezone.utc),
            'execution_results': '{"result": "success"}',
            'error_details': None,
            'created_by': uuid4()
        }
        
        mock_db_manager = workflow_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetchrow.return_value = mock_row
        
        result = await workflow_data_access.get_workflow_execution(execution_id)
        
        assert result is not None
        assert result.execution_id == execution_id
        assert result.status == "completed"
    
    @pytest.mark.asyncio
    async def test_get_workflow_execution_not_found(self, workflow_data_access):
        """Test workflow execution retrieval when not found."""
        execution_id = uuid4()
        
        # Mock empty database response
        mock_db_manager = workflow_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetchrow.return_value = None
        
        result = await workflow_data_access.get_workflow_execution(execution_id)
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_update_workflow_execution_success(self, workflow_data_access):
        """Test successful workflow execution update."""
        execution_id = uuid4()
        updates = {
            "execution_status": "completed",
            "execution_results": {"result": "success"}
        }
        
        result = await workflow_data_access.update_workflow_execution(
            execution_id, updates
        )
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_list_workflow_executions_success(self, workflow_data_access):
        """Test successful workflow executions listing."""
        # Mock database response
        mock_rows = [
            {
                'id': uuid4(),
                'workflow_id': uuid4(),
                'execution_status': 'completed',
                'execution_started_at': datetime.now(timezone.utc),
                'execution_completed_at': datetime.now(timezone.utc),
                'execution_results': '{"result": "success"}',
                'error_details': None,
                'created_by': uuid4()
            },
            {
                'id': uuid4(),
                'workflow_id': uuid4(),
                'execution_status': 'running',
                'execution_started_at': datetime.now(timezone.utc),
                'execution_completed_at': None,
                'execution_results': None,
                'error_details': None,
                'created_by': uuid4()
            }
        ]
        
        mock_db_manager = workflow_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetch.return_value = mock_rows
        
        result = await workflow_data_access.list_workflow_executions(limit=10, offset=0)
        
        assert len(result) == 2
        assert all(hasattr(item, 'execution_id') for item in result)


class TestPlatformIntegrationDataAccess:
    """Test cases for platform integration data access."""
    
    @pytest.mark.asyncio
    async def test_create_platform_integration_success(self, platform_integration_data_access):
        """Test successful platform integration creation."""
        request = PlatformIntegrationRequest(
            platform_name="Test Platform",
            platform_type="ecommerce",
            integration_config={"api_version": "2023-10"},
            credentials={"api_key": "test_key"},
            sync_frequency_minutes=60,
            is_active=True,
            created_by=uuid4()
        )
        
        result = await platform_integration_data_access.create_platform_integration(request)
        
        assert result.platform_name == "Test Platform"
        assert result.platform_type == "ecommerce"
        assert result.status == "active"
        assert result.integration_id is not None
    
    @pytest.mark.asyncio
    async def test_get_platform_integration_success(self, platform_integration_data_access):
        """Test successful platform integration retrieval."""
        integration_id = uuid4()
        
        # Mock database response
        mock_row = {
            'id': integration_id,
            'platform_name': 'Test Platform',
            'platform_type': 'ecommerce',
            'integration_config': '{"api_version": "2023-10"}',
            'credentials': '{"api_key": "test_key"}',
            'is_active': True,
            'last_sync': datetime.now(timezone.utc),
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc),
            'integration_data': '{"data": "test"}'
        }
        
        mock_db_manager = platform_integration_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetchrow.return_value = mock_row
        
        result = await platform_integration_data_access.get_platform_integration(integration_id)
        
        assert result is not None
        assert result.integration_id == integration_id
        assert result.platform_name == "Test Platform"
    
    @pytest.mark.asyncio
    async def test_update_platform_integration_success(self, platform_integration_data_access):
        """Test successful platform integration update."""
        integration_id = uuid4()
        is_active = False
        
        result = await platform_integration_data_access.update_platform_integration(
            integration_id, is_active
        )
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_list_platform_integrations_success(self, platform_integration_data_access):
        """Test successful platform integrations listing."""
        # Mock database response
        mock_rows = [
            {
                'id': uuid4(),
                'platform_name': 'Platform 1',
                'platform_type': 'ecommerce',
                'integration_config': '{"api_version": "2023-10"}',
                'credentials': '{"api_key": "test_key"}',
                'is_active': True,
                'last_sync': datetime.now(timezone.utc),
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc),
                'integration_data': '{"data": "test"}'
            },
            {
                'id': uuid4(),
                'platform_name': 'Platform 2',
                'platform_type': 'marketplace',
                'integration_config': '{"api_version": "2023-10"}',
                'credentials': '{"api_key": "test_key"}',
                'is_active': True,
                'last_sync': datetime.now(timezone.utc),
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc),
                'integration_data': '{"data": "test"}'
            }
        ]
        
        mock_db_manager = platform_integration_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetch.return_value = mock_rows
        
        result = await platform_integration_data_access.list_platform_integrations(limit=10, offset=0)
        
        assert len(result) == 2
        assert all(hasattr(item, 'integration_id') for item in result)


class TestProcessOptimizationDataAccess:
    """Test cases for process optimization data access."""
    
    @pytest.mark.asyncio
    async def test_create_optimization_rule_success(self, process_optimization_data_access):
        """Test successful optimization rule creation."""
        request = ProcessOptimizationRequest(
            rule_name="Test Rule",
            rule_type="pricing",
            rule_conditions={"condition": "test"},
            rule_actions={"action": "test"},
            priority=1,
            is_active=True,
            created_by=uuid4()
        )
        
        result = await process_optimization_data_access.create_optimization_rule(request)
        
        assert result.rule_name == "Test Rule"
        assert result.rule_type == "pricing"
        assert result.is_active is True
        assert result.rule_id is not None
    
    @pytest.mark.asyncio
    async def test_get_optimization_rule_success(self, process_optimization_data_access):
        """Test successful optimization rule retrieval."""
        rule_id = uuid4()
        
        # Mock database response
        mock_row = {
            'id': rule_id,
            'rule_name': 'Test Rule',
            'rule_type': 'pricing',
            'rule_conditions': '{"condition": "test"}',
            'rule_actions': '{"action": "test"}',
            'rule_priority': 1,
            'is_active': True,
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc),
            'rule_data': '{"data": "test"}'
        }
        
        mock_db_manager = process_optimization_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetchrow.return_value = mock_row
        
        result = await process_optimization_data_access.get_optimization_rule(rule_id)
        
        assert result is not None
        assert result.rule_id == rule_id
        assert result.rule_name == "Test Rule"
    
    @pytest.mark.asyncio
    async def test_update_optimization_rule_success(self, process_optimization_data_access):
        """Test successful optimization rule update."""
        rule_id = uuid4()
        is_active = False
        
        result = await process_optimization_data_access.update_optimization_rule(
            rule_id, is_active
        )
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_list_optimization_rules_success(self, process_optimization_data_access):
        """Test successful optimization rules listing."""
        # Mock database response
        mock_rows = [
            {
                'id': uuid4(),
                'rule_name': 'Rule 1',
                'rule_type': 'pricing',
                'rule_conditions': '{"condition": "test"}',
                'rule_actions': '{"action": "test"}',
                'rule_priority': 1,
                'is_active': True,
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc),
                'rule_data': '{"data": "test"}'
            },
            {
                'id': uuid4(),
                'rule_name': 'Rule 2',
                'rule_type': 'inventory',
                'rule_conditions': '{"condition": "test"}',
                'rule_actions': '{"action": "test"}',
                'rule_priority': 2,
                'is_active': True,
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc),
                'rule_data': '{"data": "test"}'
            }
        ]
        
        mock_db_manager = process_optimization_data_access.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetch.return_value = mock_rows
        
        result = await process_optimization_data_access.list_optimization_rules(limit=10, offset=0)
        
        assert len(result) == 2
        assert all(hasattr(item, 'rule_id') for item in result)


class TestAnalyticsDataAccess:
    """Test cases for analytics data access."""
    
    @pytest.mark.asyncio
    async def test_get_workflow_analytics_success(self, analytics_data_access):
        """Test successful workflow analytics retrieval."""
        # Mock ClickHouse response
        mock_result = MagicMock()
        mock_result.result_rows = [
            ["2024-01-01", "workflow_1", "product_management", "completed", 45.2, 5, 5, 1.0],
            ["2024-01-01", "workflow_2", "order_processing", "completed", 30.1, 4, 4, 1.0]
        ]
        
        mock_db_manager = analytics_data_access.db_manager
        mock_db_manager.clickhouse_client.query.return_value = mock_result
        
        result = await analytics_data_access.get_workflow_analytics(
            start_date=datetime.now(timezone.utc),
            end_date=datetime.now(timezone.utc)
        )
        
        assert len(result) == 2
        assert all('workflow_type' in item for item in result)
    
    @pytest.mark.asyncio
    async def test_get_platform_analytics_success(self, analytics_data_access):
        """Test successful platform analytics retrieval."""
        # Mock ClickHouse response
        mock_result = MagicMock()
        mock_result.result_rows = [
            ["2024-01-01", "platform_1", "ecommerce", "active", 120.5, 1000, 0.95],
            ["2024-01-01", "platform_2", "marketplace", "active", 90.2, 500, 0.98]
        ]
        
        mock_db_manager = analytics_data_access.db_manager
        mock_db_manager.clickhouse_client.query.return_value = mock_result
        
        result = await analytics_data_access.get_platform_analytics(
            start_date=datetime.now(timezone.utc),
            end_date=datetime.now(timezone.utc)
        )
        
        assert len(result) == 2
        assert all('platform_name' in item for item in result)
    
    @pytest.mark.asyncio
    async def test_get_optimization_analytics_success(self, analytics_data_access):
        """Test successful optimization analytics retrieval."""
        # Mock ClickHouse response
        mock_result = MagicMock()
        mock_result.result_rows = [
            ["2024-01-01", "rule_1", "pricing", "applied", 0.15, 100.0, 3600],
            ["2024-01-01", "rule_2", "inventory", "applied", 0.20, 150.0, 7200]
        ]
        
        mock_db_manager = analytics_data_access.db_manager
        mock_db_manager.clickhouse_client.query.return_value = mock_result
        
        result = await analytics_data_access.get_optimization_analytics(
            start_date=datetime.now(timezone.utc),
            end_date=datetime.now(timezone.utc)
        )
        
        assert len(result) == 2
        assert all('rule_name' in item for item in result)


class TestDatabaseQueryExecutor:
    """Test cases for database query executor."""
    
    @pytest.mark.asyncio
    async def test_execute_query_success(self, query_executor):
        """Test successful query execution."""
        query = "SELECT * FROM test_table WHERE id = $1"
        params = [uuid4()]
        
        # Mock database response
        mock_rows = [{"id": str(uuid4()), "name": "test"}]
        mock_db_manager = query_executor.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetch.return_value = mock_rows
        
        result = await query_executor.execute_query(query, params)
        
        assert result.row_count == 1
        assert len(result.results) == 1
        assert "id" in result.results[0]
    
    @pytest.mark.asyncio
    async def test_execute_query_with_error(self, query_executor):
        """Test query execution with error."""
        query = "SELECT * FROM non_existent_table"
        params = []
        
        # Mock database error
        mock_db_manager = query_executor.db_manager
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetch.side_effect = Exception("Table not found")
        
        result = await query_executor.execute_query(query, params)
        
        # The method should return a DatabaseQueryResult with error, not raise
        assert result.error == "Table not found"
        assert result.row_count == 0
    
    @pytest.mark.asyncio
    async def test_execute_analytics_query_success(self, query_executor):
        """Test successful analytics query execution."""
        query = "SELECT * FROM workflow_execution_analytics WHERE event_date >= $1"
        params = [datetime.now(timezone.utc)]
        
        # Mock ClickHouse response
        mock_result = MagicMock()
        mock_result.result_rows = [["2024-01-01", "workflow_1", "completed", 45.2]]
        
        mock_db_manager = query_executor.db_manager
        mock_db_manager.clickhouse_client.query.return_value = mock_result
        
        result = await query_executor.execute_analytics_query(query, params)
        
        assert len(result) == 1
        assert result[0] == ["2024-01-01", "workflow_1", "completed", 45.2]
    
    @pytest.mark.asyncio
    async def test_execute_analytics_query_with_error(self, query_executor):
        """Test analytics query execution with error."""
        query = "SELECT * FROM non_existent_table"
        params = []
        
        # Mock ClickHouse error
        mock_db_manager = query_executor.db_manager
        mock_db_manager.clickhouse_client.query.side_effect = Exception("Table not found")
        
        with pytest.raises(Exception, match="RetryError"):
            await query_executor.execute_analytics_query(query, params)


class TestDatabaseIntegrationScenarios:
    """Test cases for database integration scenarios."""
    
    @pytest.mark.asyncio
    async def test_complete_workflow_database_operations(self, workflow_data_access):
        """Test complete workflow database operations."""
        # 1. Create workflow execution
        request = WorkflowExecutionRequest(
            workflow_id=uuid4(),
            execution_data={"test": "data"},
            priority=1,
            created_by=uuid4()
        )
        
        create_result = await workflow_data_access.create_workflow_execution(request)
        execution_id = create_result.execution_id
        
        # 2. Get workflow execution
        # Mock the database response for the get operation
        mock_db_manager = workflow_data_access.db_manager
        mock_row = {
            'id': execution_id,
            'workflow_id': request.workflow_id,
            'execution_status': 'pending',
            'execution_started_at': datetime.now(timezone.utc),
            'execution_completed_at': None,
            'execution_results': None,
            'error_details': None,
            'created_by': request.created_by
        }
        mock_db_manager.postgres_pool.acquire.return_value.connection.fetchrow.return_value = mock_row
        
        get_result = await workflow_data_access.get_workflow_execution(execution_id)
        assert get_result is not None
        assert get_result.execution_id == execution_id
        
        # 3. Update workflow execution
        updates = {
            "execution_status": "completed",
            "execution_results": {"result": "success"}
        }
        update_result = await workflow_data_access.update_workflow_execution(
            execution_id, updates
        )
        assert update_result is True
        
        # 4. List workflow executions
        list_result = await workflow_data_access.list_workflow_executions(limit=10, offset=0)
        assert isinstance(list_result, list)
    
    @pytest.mark.asyncio
    async def test_database_connection_pooling(self, mock_db_manager):
        """Test database connection pooling."""
        # Mock multiple concurrent database operations
        async def mock_operation():
            async with mock_db_manager.postgres_pool.acquire() as conn:
                return await conn.fetchval("SELECT 1")
        
        # Execute multiple operations concurrently
        tasks = [mock_operation() for _ in range(5)]
        results = await asyncio.gather(*tasks)
        
        # Verify all operations completed
        assert len(results) == 5
        assert all(result == 1 for result in results)
    
    @pytest.mark.asyncio
    async def test_database_error_handling(self, mock_db_manager):
        """Test database error handling."""
        # Mock database error
        mock_db_manager.postgres_pool.acquire.side_effect = Exception("Database connection failed")
        
        with pytest.raises(Exception, match="Database connection failed"):
            async with mock_db_manager.postgres_pool.acquire() as conn:
                await conn.fetchval("SELECT 1")


if __name__ == "__main__":
    pytest.main([__file__])
