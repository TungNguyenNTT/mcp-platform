"""
Kestra Workflow Integration
Handles integration with Kestra workflow orchestration platform.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

import httpx
import structlog

logger = structlog.get_logger(__name__)


class KestraWorkflowManager:
    """Manager for Kestra workflow operations."""
    
    def __init__(
        self,
        kestra_url: str = "http://localhost:8080",
        username: str = "admin",
        password: str = "admin"
    ):
        """Initialize the Kestra workflow manager."""
        self.logger = logger.bind(service="kestra_integration")
        self.kestra_url = kestra_url.rstrip('/')
        self.username = username
        self.password = password
        self._auth_token: Optional[str] = None
        self._client: Optional[httpx.AsyncClient] = None
        
        self.logger.info("Kestra Workflow Manager initialized", url=kestra_url)
    
    async def connect(self) -> bool:
        """Connect to Kestra server and authenticate."""
        try:
            if self._client and self._auth_token:
                return True
            
            # Create HTTP client
            self._client = httpx.AsyncClient(
                base_url=self.kestra_url,
                timeout=30.0
            )
            
            # Authenticate
            auth_response = await self._client.post(
                "/api/v1/authenticate",
                json={
                    "username": self.username,
                    "password": self.password
                }
            )
            
            if auth_response.status_code == 200:
                auth_data = auth_response.json()
                self._auth_token = auth_data.get("token")
                
                # Update client headers
                self._client.headers.update({
                    "Authorization": f"Bearer {self._auth_token}"
                })
                
                self.logger.info("Connected to Kestra server successfully")
                return True
            else:
                self.logger.error("Failed to authenticate with Kestra", 
                                status_code=auth_response.status_code)
                return False
                
        except Exception as e:
            self.logger.error("Failed to connect to Kestra server", error=str(e))
            return False
    
    async def execute_workflow(
        self,
        flow_id: str,
        execution_data: Dict[str, Any],
        execution_id: str,
        flow_namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Execute a Kestra flow.
        
        Args:
            flow_id: Kestra flow ID
            execution_data: Data for flow execution
            execution_id: Unique execution identifier
            flow_namespace: Flow namespace
            
        Returns:
            Dict with execution results
        """
        try:
            self.logger.info("Executing Kestra flow", 
                           flow_id=flow_id, execution_id=execution_id)
            
            # Ensure connection
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            # Prepare execution payload
            execution_payload = {
                "flowId": flow_id,
                "namespace": flow_namespace,
                "inputs": execution_data,
                "labels": {
                    "execution_id": execution_id,
                    "source": "workflow_orchestration"
                }
            }
            
            # Start flow execution
            response = await self._client.post(
                "/api/v1/executions",
                json=execution_payload
            )
            
            if response.status_code == 201:
                execution_info = response.json()
                execution_id_kestra = execution_info.get("id")
                
                # Wait for execution to complete
                result = await self._wait_for_execution_completion(execution_id_kestra)
                
                self.logger.info("Kestra flow executed successfully", 
                               flow_id=flow_id, execution_id=execution_id)
                
                return {
                    "success": True,
                    "flow_id": flow_id,
                    "execution_id": execution_id,
                    "kestra_execution_id": execution_id_kestra,
                    "result": result,
                    "execution_time": datetime.now(timezone.utc).isoformat()
                }
            else:
                error_data = response.json() if response.content else {}
                raise Exception(f"Failed to start flow execution: {error_data}")
                
        except Exception as e:
            self.logger.error("Failed to execute Kestra flow", 
                            flow_id=flow_id, error=str(e))
            return {
                "success": False,
                "error": str(e),
                "flow_id": flow_id,
                "execution_id": execution_id
            }
    
    async def _wait_for_execution_completion(
        self,
        execution_id: str,
        timeout_seconds: int = 300,
        poll_interval: int = 5
    ) -> Dict[str, Any]:
        """Wait for Kestra execution to complete."""
        start_time = datetime.now()
        
        while True:
            try:
                # Check execution status
                response = await self._client.get(f"/api/v1/executions/{execution_id}")
                
                if response.status_code == 200:
                    execution_data = response.json()
                    state = execution_data.get("state", {}).get("current", "RUNNING")
                    
                    if state in ["SUCCESS", "FAILED", "KILLED", "WARNING"]:
                        # Execution completed
                        return {
                            "status": state,
                            "execution_data": execution_data,
                            "duration_seconds": (datetime.now() - start_time).total_seconds()
                        }
                    
                    # Check timeout
                    if (datetime.now() - start_time).total_seconds() > timeout_seconds:
                        return {
                            "status": "TIMEOUT",
                            "execution_data": execution_data,
                            "duration_seconds": (datetime.now() - start_time).total_seconds()
                        }
                    
                    # Wait before next poll
                    await asyncio.sleep(poll_interval)
                else:
                    raise Exception(f"Failed to get execution status: {response.status_code}")
                    
            except Exception as e:
                self.logger.error("Error waiting for execution completion", 
                                execution_id=execution_id, error=str(e))
                return {
                    "status": "ERROR",
                    "error": str(e),
                    "duration_seconds": (datetime.now() - start_time).total_seconds()
                }
    
    async def get_flow_status(self, flow_id: str, execution_id: str) -> Dict[str, Any]:
        """Get the status of a Kestra flow execution."""
        try:
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            # Get execution by flow ID and execution ID
            response = await self._client.get(
                "/api/v1/executions",
                params={
                    "flowId": flow_id,
                    "labels": f"execution_id:{execution_id}"
                }
            )
            
            if response.status_code == 200:
                executions = response.json().get("results", [])
                if executions:
                    execution = executions[0]
                    return {
                        "flow_id": flow_id,
                        "execution_id": execution_id,
                        "status": execution.get("state", {}).get("current", "UNKNOWN"),
                        "start_time": execution.get("state", {}).get("startDate"),
                        "end_time": execution.get("state", {}).get("endDate"),
                        "duration": execution.get("state", {}).get("duration")
                    }
                else:
                    return {
                        "flow_id": flow_id,
                        "execution_id": execution_id,
                        "status": "NOT_FOUND"
                    }
            else:
                raise Exception(f"Failed to get flow status: {response.status_code}")
                
        except Exception as e:
            self.logger.error("Failed to get flow status", 
                            flow_id=flow_id, error=str(e))
            return {
                "flow_id": flow_id,
                "execution_id": execution_id,
                "status": "ERROR",
                "error": str(e)
            }
    
    async def list_flows(
        self,
        namespace: str = "default",
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List available Kestra flows."""
        try:
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            response = await self._client.get(
                "/api/v1/flows",
                params={
                    "namespace": namespace,
                    "size": limit
                }
            )
            
            if response.status_code == 200:
                flows_data = response.json()
                flows = flows_data.get("results", [])
                
                self.logger.info("Listed Kestra flows", count=len(flows))
                
                return flows
            else:
                raise Exception(f"Failed to list flows: {response.status_code}")
                
        except Exception as e:
            self.logger.error("Failed to list flows", error=str(e))
            return []
    
    async def get_flow_definition(self, flow_id: str, namespace: str = "default") -> Dict[str, Any]:
        """Get the definition of a specific flow."""
        try:
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            response = await self._client.get(f"/api/v1/flows/{namespace}/{flow_id}")
            
            if response.status_code == 200:
                flow_data = response.json()
                
                self.logger.info("Retrieved flow definition", flow_id=flow_id)
                
                return flow_data
            else:
                raise Exception(f"Failed to get flow definition: {response.status_code}")
                
        except Exception as e:
            self.logger.error("Failed to get flow definition", 
                            flow_id=flow_id, error=str(e))
            return {}
    
    async def get_execution_logs(
        self,
        execution_id: str,
        task_id: Optional[str] = None,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """Get execution logs for a specific execution."""
        try:
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            params = {"size": limit}
            if task_id:
                params["taskId"] = task_id
            
            response = await self._client.get(
                f"/api/v1/executions/{execution_id}/logs",
                params=params
            )
            
            if response.status_code == 200:
                logs_data = response.json()
                logs = logs_data.get("results", [])
                
                self.logger.info("Retrieved execution logs", 
                               execution_id=execution_id, log_count=len(logs))
                
                return logs
            else:
                raise Exception(f"Failed to get execution logs: {response.status_code}")
                
        except Exception as e:
            self.logger.error("Failed to get execution logs", 
                            execution_id=execution_id, error=str(e))
            return []
    
    async def kill_execution(self, execution_id: str) -> Dict[str, Any]:
        """Kill a running execution."""
        try:
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            response = await self._client.post(f"/api/v1/executions/{execution_id}/kill")
            
            if response.status_code == 200:
                self.logger.info("Execution killed successfully", execution_id=execution_id)
                
                return {
                    "success": True,
                    "execution_id": execution_id,
                    "status": "KILLED"
                }
            else:
                error_data = response.json() if response.content else {}
                raise Exception(f"Failed to kill execution: {error_data}")
                
        except Exception as e:
            self.logger.error("Failed to kill execution", 
                            execution_id=execution_id, error=str(e))
            return {
                "success": False,
                "execution_id": execution_id,
                "error": str(e)
            }
    
    async def create_flow_from_template(
        self,
        template_name: str,
        flow_name: str,
        namespace: str = "default",
        inputs: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create a new flow from a template."""
        try:
            if not await self.connect():
                raise Exception("Failed to connect to Kestra server")
            
            # Get template
            template_response = await self._client.get(f"/api/v1/templates/{template_name}")
            
            if template_response.status_code != 200:
                raise Exception(f"Template not found: {template_name}")
            
            template_data = template_response.json()
            
            # Create flow from template
            flow_definition = {
                "id": flow_name,
                "namespace": namespace,
                "inputs": inputs or {},
                "tasks": template_data.get("tasks", []),
                "triggers": template_data.get("triggers", []),
                "labels": {
                    "created_from_template": template_name,
                    "created_by": "workflow_orchestration"
                }
            }
            
            response = await self._client.post(
                "/api/v1/flows",
                json=flow_definition
            )
            
            if response.status_code == 201:
                flow_data = response.json()
                
                self.logger.info("Flow created from template", 
                               template_name=template_name, flow_name=flow_name)
                
                return {
                    "success": True,
                    "flow_id": flow_name,
                    "namespace": namespace,
                    "flow_data": flow_data
                }
            else:
                error_data = response.json() if response.content else {}
                raise Exception(f"Failed to create flow: {error_data}")
                
        except Exception as e:
            self.logger.error("Failed to create flow from template", 
                            template_name=template_name, error=str(e))
            return {
                "success": False,
                "error": str(e),
                "template_name": template_name,
                "flow_name": flow_name
            }
    
    async def close(self):
        """Close the Kestra client connection."""
        try:
            if self._client:
                await self._client.aclose()
                self._client = None
                self._auth_token = None
                self.logger.info("Kestra client connection closed")
        except Exception as e:
            self.logger.error("Failed to close Kestra client", error=str(e))
