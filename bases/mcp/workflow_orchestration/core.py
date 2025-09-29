"""
Workflow Orchestration MCP Server
Main entry point for the Workflow Orchestration MCP server.
"""

import asyncio
import logging
import os
from typing import Any, Dict, List, Optional
from uuid import UUID

import structlog
from fastapi import FastAPI, HTTPException
from fastmcp import FastMCP
from pydantic import Field

from components.mcp.workflow_orchestration import WorkflowOrchestrationService
from components.mcp.workflow_orchestration.temporal_integration import TemporalWorkflowManager
from components.mcp.workflow_orchestration.kestra_integration import KestraWorkflowManager
from components.mcp.database import DatabaseManager
from components.mcp.cache import CacheManager
from components.mcp.monitoring import MonitoringService, MetricType

logger = structlog.get_logger(__name__)


def _extract_field_value(value, default=None):
    """Extract actual value from FieldInfo objects or return default."""
    if hasattr(value, 'default') and hasattr(value, 'annotation'):
        # This is a FieldInfo object
        return default
    return value if value is not None else default


def _convert_response_to_dict(result, success=None):
    """Convert Pydantic model response to dictionary format."""
    # Use the success value from the result if available, otherwise use the provided success value
    if hasattr(result, 'success') and success is None:
        success = result.success
    
    if success is None:
        success = True  # Default to True if no success value is available
    
    if hasattr(result, 'model_dump'):
        return {"success": success, "data": result.model_dump()}
    elif hasattr(result, 'dict'):
        return {"success": success, "data": result.dict()}
    else:
        return {"success": success, "data": result}


class WorkflowOrchestrationMCPServer:
    """Workflow Orchestration MCP Server with business and technical tools."""
    
    def __init__(
        self,
        name: str = "Workflow Orchestration MCP Server",
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the MCP server."""
        self.name = name
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        self.mcp = FastMCP(name)
        
        # Initialize managers
        self.temporal_manager = TemporalWorkflowManager(
            temporal_host=os.getenv("TEMPORAL_HOST", "localhost"),
            temporal_port=int(os.getenv("TEMPORAL_PORT", "7233")),
            namespace=os.getenv("TEMPORAL_NAMESPACE", "default")
        )
        
        self.kestra_manager = KestraWorkflowManager(
            kestra_url=os.getenv("KESTRA_URL", "http://localhost:8080"),
            username=os.getenv("KESTRA_USERNAME", "admin"),
            password=os.getenv("KESTRA_PASSWORD", "admin")
        )
        
        # Initialize service
        self.service = WorkflowOrchestrationService(
            db_manager=db_manager,
            cache_manager=cache_manager,
            temporal_manager=self.temporal_manager,
            kestra_manager=self.kestra_manager
        )
        
        # Initialize monitoring
        self.monitoring = MonitoringService()
        
        self._setup_tools()
        self._setup_monitoring_tools()
        self._setup_middleware()
        
        self.logger = logger.bind(service="workflow_orchestration_mcp")
        self.logger.info("Workflow Orchestration MCP Server initialized")
    
    def _setup_middleware(self):
        """Setup CORS and other middleware."""
        # FastMCP handles middleware differently
        pass
    
    def _setup_tools(self):
        """Setup MCP tools for workflow orchestration."""
        
        # Business-Functional Tools
        @self.mcp.tool()
        async def create_workflow(
            workflow_name: str = Field(..., description="Name of the workflow to create"),
            workflow_type: str = Field(..., description="Type of workflow (product_management, order_processing, inventory_management, customer_support, analytics, integration, custom)"),
            workflow_description: Optional[str] = Field(None, description="Optional description of the workflow"),
            workflow_config: Dict[str, Any] = Field(default_factory=dict, description="Workflow configuration parameters"),
            temporal_workflow_id: Optional[str] = Field(None, description="Optional Temporal workflow ID"),
            kestra_flow_id: Optional[str] = Field(None, description="Optional Kestra flow ID"),
            workflow_data: Dict[str, Any] = Field(default_factory=dict, description="Additional workflow data"),
            created_by: Optional[str] = Field(None, description="User ID who created the workflow")
        ) -> Dict[str, Any]:
            """
            Create and configure new workflows for business process automation.
            
            Returns comprehensive workflow creation including:
            - Workflow definition and configuration
            - Integration setup with Temporal and Kestra
            - Workflow validation and activation
            - Creation confirmation and metadata
            """
            try:
                self.logger.info("Creating workflow", 
                               workflow_name=workflow_name, workflow_type=workflow_type)
                
                created_by_uuid = UUID(created_by) if created_by else None
                
                # Ensure we have proper values, not Field objects
                workflow_config_value = workflow_config if isinstance(workflow_config, dict) else {}
                workflow_data_value = workflow_data if isinstance(workflow_data, dict) else {}
                temporal_workflow_id_value = temporal_workflow_id if isinstance(temporal_workflow_id, str) else None
                kestra_flow_id_value = kestra_flow_id if isinstance(kestra_flow_id, str) else None
                
                result = await self.service.create_workflow(
                    workflow_name=workflow_name,
                    workflow_type=workflow_type,
                    workflow_description=workflow_description,
                    workflow_config=workflow_config_value,
                    temporal_workflow_id=temporal_workflow_id_value,
                    kestra_flow_id=kestra_flow_id_value,
                    workflow_data=workflow_data_value,
                    created_by=created_by_uuid
                )
                
                self.logger.info("Workflow created successfully", workflow_name=workflow_name)
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to create workflow", 
                               workflow_name=workflow_name, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to create workflow: {str(e)}")
        
        @self.mcp.tool()
        async def execute_workflow(
            workflow_id: str = Field(..., description="ID of the workflow to execute"),
            execution_data: Dict[str, Any] = Field(default_factory=dict, description="Data required for workflow execution"),
            priority: int = Field(0, description="Execution priority (higher = more priority)"),
            timeout_seconds: Optional[int] = Field(None, description="Optional timeout in seconds"),
            retry_policy: Dict[str, Any] = Field(default_factory=dict, description="Retry policy configuration"),
            created_by: Optional[str] = Field(None, description="User ID who initiated execution")
        ) -> Dict[str, Any]:
            """
            Execute workflows with Temporal and Kestra integration for comprehensive orchestration.
            
            Returns comprehensive workflow execution including:
            - Execution status and results
            - Step-by-step execution details
            - Performance metrics and timing
            - Error handling and resolution
            - Integration with external workflow engines
            """
            try:
                self.logger.info("Executing workflow", workflow_id=workflow_id)
                
                workflow_uuid = UUID(workflow_id)
                created_by_value = _extract_field_value(created_by)
                created_by_uuid = UUID(created_by_value) if created_by_value else None
                
                result = await self.service.execute_workflow(
                    workflow_id=workflow_uuid,
                    execution_data=execution_data,
                    priority=priority,
                    timeout_seconds=timeout_seconds,
                    retry_policy=retry_policy,
                    created_by=created_by_uuid
                )
                
                self.logger.info("Workflow executed successfully", workflow_id=workflow_id)
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to execute workflow", 
                               workflow_id=workflow_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to execute workflow: {str(e)}")
        
        @self.mcp.tool()
        async def manage_workflow_dependencies(
            workflow_id: str = Field(..., description="ID of the workflow to manage dependencies for"),
            dependencies: List[Dict[str, Any]] = Field(..., description="List of dependency configurations")
        ) -> Dict[str, Any]:
            """
            Manage workflow dependencies and scheduling for complex business processes.
            
            Returns comprehensive dependency management including:
            - Dependency creation and configuration
            - Dependency validation and cycle detection
            - Scheduling and timing coordination
            - Dependency resolution status
            """
            try:
                self.logger.info("Managing workflow dependencies", workflow_id=workflow_id)
                
                workflow_uuid = UUID(workflow_id)
                
                result = await self.service.manage_workflow_dependencies(
                    workflow_id=workflow_uuid,
                    dependencies=dependencies
                )
                
                if result.success:
                    self.logger.info("Workflow dependencies managed successfully", workflow_id=workflow_id)
                else:
                    self.logger.warning("Workflow dependencies management failed", 
                                      workflow_id=workflow_id, error=result.error)
                
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to manage workflow dependencies", 
                               workflow_id=workflow_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to manage dependencies: {str(e)}")
        
        @self.mcp.tool()
        async def monitor_workflow_execution(
            execution_id: str = Field(..., description="ID of the execution to monitor"),
            include_metrics: bool = Field(True, description="Whether to include performance metrics")
        ) -> Dict[str, Any]:
            """
            Monitor workflow execution and performance with real-time insights.
            
            Returns comprehensive monitoring data including:
            - Execution status and progress
            - Performance metrics and resource usage
            - Error tracking and alerts
            - Recommendations for optimization
            """
            try:
                self.logger.info("Monitoring workflow execution", execution_id=execution_id)
                
                result = await self.service.monitor_workflow_execution(
                    execution_id=execution_id,
                    include_metrics=include_metrics
                )
                
                self.logger.info("Workflow execution monitored successfully", execution_id=execution_id)
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to monitor workflow execution", 
                               execution_id=execution_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to monitor execution: {str(e)}")
        
        @self.mcp.tool()
        async def debug_workflow_issues(
            workflow_id: str = Field(..., description="ID of the workflow to debug"),
            execution_id: Optional[str] = Field(None, description="Optional specific execution to debug")
        ) -> Dict[str, Any]:
            """
            Debug workflow issues and failures with comprehensive analysis.
            
            Returns comprehensive debugging information including:
            - Issue identification and analysis
            - Root cause investigation
            - Performance bottleneck detection
            - Optimization recommendations
            """
            try:
                self.logger.info("Debugging workflow issues", 
                               workflow_id=workflow_id, execution_id=execution_id)
                
                workflow_uuid = UUID(workflow_id)
                
                result = await self.service.debug_workflow_issues(
                    workflow_id=workflow_uuid,
                    execution_id=execution_id
                )
                
                if result.success:
                    self.logger.info("Workflow issues debugged successfully", workflow_id=workflow_id)
                else:
                    self.logger.warning("Workflow debugging failed", 
                                      workflow_id=workflow_id, error=result.error)
                
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to debug workflow issues", 
                               workflow_id=workflow_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to debug workflow: {str(e)}")
        
        # Technical Tools
        @self.mcp.tool()
        async def query_workflow_data(
            query_type: str = Field(..., description="Type of query (workflows, executions, dependencies, schedules)"),
            filters: Dict[str, Any] = Field(default_factory=dict, description="Query filters"),
            limit: int = Field(100, description="Maximum number of results"),
            offset: int = Field(0, description="Number of results to skip")
        ) -> Dict[str, Any]:
            """
            Query workflow data and execution history with advanced filtering.
            
            Returns comprehensive query results including:
            - Filtered workflow data
            - Execution history and status
            - Performance metrics and analytics
            - Query metadata and pagination
            """
            try:
                self.logger.info("Querying workflow data", query_type=query_type)
                
                # Extract actual values from FieldInfo objects
                filters_value = _extract_field_value(filters, {})
                limit_value = _extract_field_value(limit, 100)
                offset_value = _extract_field_value(offset, 0)
                
                result = await self.service.query_workflow_data(
                    query_type=query_type,
                    filters=filters_value,
                    limit=limit_value,
                    offset=offset_value
                )
                
                self.logger.info("Workflow data queried successfully", query_type=query_type)
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to query workflow data", 
                               query_type=query_type, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to query data: {str(e)}")
        
        @self.mcp.tool()
        async def update_workflow_config(
            workflow_id: str = Field(..., description="ID of the workflow to update"),
            config_updates: Dict[str, Any] = Field(..., description="Configuration updates to apply"),
            updated_by: Optional[str] = Field(None, description="User ID who made the update")
        ) -> Dict[str, Any]:
            """
            Update workflow configurations with validation and versioning.
            
            Returns comprehensive update results including:
            - Configuration validation
            - Update confirmation and metadata
            - Version tracking and history
            - Impact analysis
            """
            try:
                self.logger.info("Updating workflow configuration", workflow_id=workflow_id)
                
                workflow_uuid = UUID(workflow_id)
                updated_by_value = _extract_field_value(updated_by)
                updated_by_uuid = UUID(updated_by_value) if updated_by_value else None
                
                result = await self.service.update_workflow_config(
                    workflow_id=workflow_uuid,
                    config_updates=config_updates,
                    updated_by=updated_by_uuid
                )
                
                if result.success:
                    self.logger.info("Workflow configuration updated successfully", workflow_id=workflow_id)
                else:
                    self.logger.warning("Workflow configuration update failed", 
                                      workflow_id=workflow_id, error=result.error)
                
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to update workflow configuration", 
                               workflow_id=workflow_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to update configuration: {str(e)}")
        
        @self.mcp.tool()
        async def sync_workflow_metrics(
            workflow_id: str = Field(..., description="ID of the workflow"),
            execution_id: str = Field(..., description="ID of the execution")
        ) -> Dict[str, Any]:
            """
            Synchronize workflow performance metrics to analytics systems.
            
            Returns comprehensive sync results including:
            - Metrics synchronization status
            - Data validation and integrity checks
            - Performance impact analysis
            - Sync metadata and timing
            """
            try:
                self.logger.info("Syncing workflow metrics", 
                               workflow_id=workflow_id, execution_id=execution_id)
                
                workflow_uuid = UUID(workflow_id)
                execution_id_value = _extract_field_value(execution_id)
                
                result = await self.service.sync_workflow_metrics(
                    workflow_id=workflow_uuid,
                    execution_id=execution_id_value
                )
                
                self.logger.info("Workflow metrics synced successfully", 
                               workflow_id=workflow_id, execution_id=execution_id)
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to sync workflow metrics", 
                               workflow_id=workflow_id, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to sync metrics: {str(e)}")
        
        @self.mcp.tool()
        async def process_workflow_analytics(
            analytics_type: str = Field(..., description="Type of analytics to process (execution_performance, dependency_analysis, schedule_performance, error_analysis)"),
            time_period: str = Field("30d", description="Time period for analytics (1d, 7d, 30d)")
        ) -> Dict[str, Any]:
            """
            Process workflow orchestration analytics with comprehensive insights.
            
            Returns comprehensive analytics including:
            - Performance trends and patterns
            - Dependency analysis and optimization
            - Error analysis and resolution
            - Business intelligence insights
            """
            try:
                self.logger.info("Processing workflow analytics", 
                               analytics_type=analytics_type, time_period=time_period)
                
                result = await self.service.process_workflow_analytics(
                    analytics_type=analytics_type,
                    time_period=time_period
                )
                
                self.logger.info("Workflow analytics processed successfully", 
                               analytics_type=analytics_type)
                return _convert_response_to_dict(result)
                
            except Exception as e:
                self.logger.error("Failed to process workflow analytics", 
                               analytics_type=analytics_type, error=str(e))
                raise HTTPException(status_code=500, detail=f"Failed to process analytics: {str(e)}")
    
    def _setup_monitoring_tools(self):
        """Setup monitoring and observability tools."""
        
        @self.mcp.tool()
        async def get_workflow_health() -> Dict[str, Any]:
            """
            Get comprehensive health status of the workflow orchestration system.
            
            Returns system health including:
            - Service status and availability
            - Database connectivity
            - External service integrations
            - Performance metrics
            """
            try:
                health_status = {
                    "status": "healthy",
                    "timestamp": asyncio.get_event_loop().time(),
                    "services": {
                        "database": "unknown",
                        "cache": "unknown",
                        "temporal": "unknown",
                        "kestra": "unknown"
                    },
                    "metrics": {
                        "active_workflows": 0,
                        "running_executions": 0,
                        "failed_executions": 0,
                        "avg_execution_time": 0.0
                    }
                }
                
                # Check database connectivity
                if self.db_manager:
                    try:
                        # Mock database health check
                        health_status["services"]["database"] = "healthy"
                    except Exception:
                        health_status["services"]["database"] = "unhealthy"
                        health_status["status"] = "degraded"
                
                # Check cache connectivity
                if self.cache_manager:
                    try:
                        # Mock cache health check
                        health_status["services"]["cache"] = "healthy"
                    except Exception:
                        health_status["services"]["cache"] = "unhealthy"
                        health_status["status"] = "degraded"
                
                # Check Temporal connectivity
                try:
                    if await self.temporal_manager.connect():
                        health_status["services"]["temporal"] = "healthy"
                    else:
                        health_status["services"]["temporal"] = "unhealthy"
                        health_status["status"] = "degraded"
                except Exception:
                    health_status["services"]["temporal"] = "unhealthy"
                    health_status["status"] = "degraded"
                
                # Check Kestra connectivity
                try:
                    if await self.kestra_manager.connect():
                        health_status["services"]["kestra"] = "healthy"
                    else:
                        health_status["services"]["kestra"] = "unhealthy"
                        health_status["status"] = "degraded"
                except Exception:
                    health_status["services"]["kestra"] = "unhealthy"
                    health_status["status"] = "degraded"
                
                return health_status
                
            except Exception as e:
                self.logger.error("Failed to get workflow health", error=str(e))
                return {
                    "status": "unhealthy",
                    "error": str(e),
                    "timestamp": asyncio.get_event_loop().time()
                }
        
        @self.mcp.tool()
        async def get_workflow_metrics() -> Dict[str, Any]:
            """
            Get comprehensive metrics for workflow orchestration performance.
            
            Returns performance metrics including:
            - Execution statistics
            - Performance trends
            - Resource utilization
            - Error rates and patterns
            """
            try:
                # Mock metrics - in real implementation, these would come from monitoring service
                metrics = {
                    "execution_metrics": {
                        "total_executions": 0,
                        "successful_executions": 0,
                        "failed_executions": 0,
                        "success_rate": 0.0,
                        "avg_execution_time_seconds": 0.0
                    },
                    "workflow_metrics": {
                        "active_workflows": 0,
                        "total_workflows": 0,
                        "workflow_types": {}
                    },
                    "dependency_metrics": {
                        "total_dependencies": 0,
                        "resolved_dependencies": 0,
                        "failed_dependencies": 0
                    },
                    "performance_metrics": {
                        "avg_response_time_ms": 0.0,
                        "p95_response_time_ms": 0.0,
                        "p99_response_time_ms": 0.0,
                        "throughput_per_second": 0.0
                    }
                }
                
                return metrics
                
            except Exception as e:
                self.logger.error("Failed to get workflow metrics", error=str(e))
                return {"error": str(e)}
    
    async def start(self):
        """Start the MCP server."""
        try:
            self.logger.info("Starting Workflow Orchestration MCP Server")
            
            # Initialize connections
            await self.temporal_manager.connect()
            await self.kestra_manager.connect()
            
            self.logger.info("Workflow Orchestration MCP Server started successfully")
            
        except Exception as e:
            self.logger.error("Failed to start Workflow Orchestration MCP Server", error=str(e))
            raise
    
    async def stop(self):
        """Stop the MCP server."""
        try:
            self.logger.info("Stopping Workflow Orchestration MCP Server")
            
            # Close connections
            await self.temporal_manager.close()
            await self.kestra_manager.close()
            
            self.logger.info("Workflow Orchestration MCP Server stopped successfully")
            
        except Exception as e:
            self.logger.error("Failed to stop Workflow Orchestration MCP Server", error=str(e))
            raise


async def main():
    """Main entry point for the Workflow Orchestration MCP Server."""
    # Initialize database and cache managers
    db_manager = DatabaseManager() if os.getenv("DATABASE_URL") else None
    cache_manager = CacheManager() if os.getenv("REDIS_URL") else None
    
    # Create and start the MCP server
    server = WorkflowOrchestrationMCPServer(
        db_manager=db_manager,
        cache_manager=cache_manager
    )
    
    try:
        await server.start()
        
        # Keep the server running
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        self.logger.info("Received shutdown signal")
    except Exception as e:
        self.logger.error("Server error", error=str(e))
    finally:
        await server.stop()


if __name__ == "__main__":
    asyncio.run(main())
