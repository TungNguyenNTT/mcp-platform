"""
Dependency Management Service
Handles workflow dependency resolution and management.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set
from uuid import UUID

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import WorkflowDependency

logger = structlog.get_logger(__name__)


class DependencyManager:
    """Manager for workflow dependency operations."""
    
    def __init__(self, db_manager: Optional[Any] = None, cache_manager: Optional[Any] = None):
        """Initialize the dependency manager."""
        self.logger = logger.bind(service="dependency_management")
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        self.logger.info("Dependency Manager initialized")
    
    async def create_dependency(self, dependency: WorkflowDependency) -> Dict[str, Any]:
        """Create a new workflow dependency."""
        try:
            self.logger.info("Creating workflow dependency", 
                           dependency_id=str(dependency.id), 
                           workflow_id=str(dependency.workflow_id))
            
            # Validate dependency doesn't create cycles
            if await self._would_create_cycle(dependency):
                raise ValueError("Dependency would create a cycle")
            
            # Save to database
            if self.db_manager:
                result = await self.db_manager.create_workflow_dependency(dependency)
            else:
                result = {"success": True, "dependency_id": str(dependency.id)}
            
            # Cache dependency
            if self.cache_manager:
                await self.cache_manager.set(
                    f"dependency:{dependency.id}",
                    dependency.dict(),
                    ttl=3600
                )
            
            self.logger.info("Workflow dependency created successfully", 
                           dependency_id=str(dependency.id))
            return result
            
        except Exception as e:
            self.logger.error("Failed to create workflow dependency", 
                            error=str(e), dependency_id=str(dependency.id))
            raise
    
    async def _would_create_cycle(self, dependency: WorkflowDependency) -> bool:
        """Check if adding this dependency would create a cycle."""
        try:
            # Get all dependencies for the target workflow
            target_deps = await self.get_dependencies(dependency.depends_on_workflow_id)
            
            # Check if any dependency chain leads back to the source workflow
            visited = set()
            return await self._has_path_to_workflow(
                dependency.depends_on_workflow_id,
                dependency.workflow_id,
                visited
            )
            
        except Exception as e:
            self.logger.error("Failed to check for cycles", error=str(e))
            return False
    
    async def _has_path_to_workflow(
        self,
        from_workflow_id: UUID,
        to_workflow_id: UUID,
        visited: Set[UUID]
    ) -> bool:
        """Check if there's a path from one workflow to another."""
        if from_workflow_id == to_workflow_id:
            return True
        
        if from_workflow_id in visited:
            return False
        
        visited.add(from_workflow_id)
        
        # Get dependencies for this workflow
        deps = await self.get_dependencies(from_workflow_id)
        
        for dep in deps:
            if await self._has_path_to_workflow(
                dep.depends_on_workflow_id,
                to_workflow_id,
                visited.copy()
            ):
                return True
        
        return False
    
    async def get_dependencies(self, workflow_id: UUID) -> List[WorkflowDependency]:
        """Get all dependencies for a workflow."""
        try:
            self.logger.info("Getting workflow dependencies", workflow_id=str(workflow_id))
            
            # Try cache first
            if self.cache_manager:
                cached = await self.cache_manager.get(f"dependencies:{workflow_id}")
                if cached:
                    return [WorkflowDependency(**dep) for dep in cached]
            
            # Get from database
            if self.db_manager:
                deps_data = await self.db_manager.get_workflow_dependencies(workflow_id)
                dependencies = [WorkflowDependency(**dep) for dep in deps_data]
            else:
                dependencies = []
            
            # Cache the result
            if self.cache_manager:
                await self.cache_manager.set(
                    f"dependencies:{workflow_id}",
                    [dep.dict() for dep in dependencies],
                    ttl=3600
                )
            
            self.logger.info("Workflow dependencies retrieved successfully", 
                           workflow_id=str(workflow_id), count=len(dependencies))
            return dependencies
            
        except Exception as e:
            self.logger.error("Failed to get workflow dependencies", 
                            error=str(e), workflow_id=str(workflow_id))
            return []
    
    async def check_dependencies(self, workflow_id: UUID) -> bool:
        """Check if all dependencies for a workflow are resolved."""
        try:
            self.logger.info("Checking workflow dependencies", workflow_id=str(workflow_id))
            
            dependencies = await self.get_dependencies(workflow_id)
            
            for dependency in dependencies:
                if not dependency.is_active:
                    continue
                
                # Check if dependency is resolved
                if not await self._is_dependency_resolved(dependency):
                    self.logger.warning("Dependency not resolved", 
                                      dependency_id=str(dependency.id),
                                      depends_on=str(dependency.depends_on_workflow_id))
                    return False
            
            self.logger.info("All workflow dependencies resolved", workflow_id=str(workflow_id))
            return True
            
        except Exception as e:
            self.logger.error("Failed to check workflow dependencies", 
                            error=str(e), workflow_id=str(workflow_id))
            return False
    
    async def _is_dependency_resolved(self, dependency: WorkflowDependency) -> bool:
        """Check if a specific dependency is resolved."""
        try:
            # Check dependency type and conditions
            if dependency.dependency_type == "sequential":
                return await self._check_sequential_dependency(dependency)
            elif dependency.dependency_type == "parallel":
                return await self._check_parallel_dependency(dependency)
            elif dependency.dependency_type == "conditional":
                return await self._check_conditional_dependency(dependency)
            elif dependency.dependency_type == "data_dependency":
                return await self._check_data_dependency(dependency)
            elif dependency.dependency_type == "time_dependency":
                return await self._check_time_dependency(dependency)
            else:
                self.logger.warning("Unknown dependency type", 
                                  dependency_type=dependency.dependency_type)
                return False
                
        except Exception as e:
            self.logger.error("Failed to check dependency resolution", 
                            error=str(e), dependency_id=str(dependency.id))
            return False
    
    async def _check_sequential_dependency(self, dependency: WorkflowDependency) -> bool:
        """Check if sequential dependency is resolved."""
        try:
            # Check if the dependent workflow has completed successfully
            if self.db_manager:
                execution_data = await self.db_manager.get_latest_execution(
                    dependency.depends_on_workflow_id
                )
                if execution_data:
                    return execution_data.get("execution_status") == "completed"
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to check sequential dependency", error=str(e))
            return False
    
    async def _check_parallel_dependency(self, dependency: WorkflowDependency) -> bool:
        """Check if parallel dependency is resolved."""
        try:
            # For parallel dependencies, we just need to check if the workflow exists
            # and is in a runnable state
            if self.db_manager:
                workflow_data = await self.db_manager.get_workflow_definition(
                    dependency.depends_on_workflow_id
                )
                if workflow_data:
                    return workflow_data.get("is_active", False)
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to check parallel dependency", error=str(e))
            return False
    
    async def _check_conditional_dependency(self, dependency: WorkflowDependency) -> bool:
        """Check if conditional dependency is resolved."""
        try:
            conditions = dependency.dependency_conditions or {}
            condition_type = conditions.get("type", "always")
            
            if condition_type == "always":
                return True
            elif condition_type == "data_available":
                data_key = conditions.get("data_key")
                if data_key and self.db_manager:
                    # Check if required data is available
                    data = await self.db_manager.get_workflow_data(
                        dependency.depends_on_workflow_id,
                        data_key
                    )
                    return data is not None
            elif condition_type == "time_based":
                schedule_time = conditions.get("schedule_time")
                if schedule_time:
                    # Check if current time is after schedule time
                    return datetime.now(timezone.utc) >= datetime.fromisoformat(schedule_time)
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to check conditional dependency", error=str(e))
            return False
    
    async def _check_data_dependency(self, dependency: WorkflowDependency) -> bool:
        """Check if data dependency is resolved."""
        try:
            data_requirements = dependency.dependency_conditions or {}
            required_data = data_requirements.get("required_data", [])
            
            if not required_data:
                return True
            
            # Check if all required data is available
            for data_key in required_data:
                if self.db_manager:
                    data = await self.db_manager.get_workflow_data(
                        dependency.depends_on_workflow_id,
                        data_key
                    )
                    if data is None:
                        return False
            
            return True
            
        except Exception as e:
            self.logger.error("Failed to check data dependency", error=str(e))
            return False
    
    async def _check_time_dependency(self, dependency: WorkflowDependency) -> bool:
        """Check if time dependency is resolved."""
        try:
            time_conditions = dependency.dependency_conditions or {}
            required_time = time_conditions.get("required_time")
            
            if not required_time:
                return True
            
            # Check if current time meets the requirement
            current_time = datetime.now(timezone.utc)
            required_datetime = datetime.fromisoformat(required_time)
            
            return current_time >= required_datetime
            
        except Exception as e:
            self.logger.error("Failed to check time dependency", error=str(e))
            return False
    
    async def resolve_dependencies(self, workflow_id: UUID) -> Dict[str, Any]:
        """Resolve all dependencies for a workflow."""
        try:
            self.logger.info("Resolving workflow dependencies", workflow_id=str(workflow_id))
            
            dependencies = await self.get_dependencies(workflow_id)
            resolved_count = 0
            failed_count = 0
            resolution_results = []
            
            for dependency in dependencies:
                if not dependency.is_active:
                    continue
                
                try:
                    is_resolved = await self._is_dependency_resolved(dependency)
                    resolution_results.append({
                        "dependency_id": str(dependency.id),
                        "depends_on": str(dependency.depends_on_workflow_id),
                        "dependency_type": dependency.dependency_type,
                        "resolved": is_resolved
                    })
                    
                    if is_resolved:
                        resolved_count += 1
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    self.logger.error("Failed to resolve dependency", 
                                    error=str(e), dependency_id=str(dependency.id))
                    failed_count += 1
                    resolution_results.append({
                        "dependency_id": str(dependency.id),
                        "depends_on": str(dependency.depends_on_workflow_id),
                        "dependency_type": dependency.dependency_type,
                        "resolved": False,
                        "error": str(e)
                    })
            
            self.logger.info("Workflow dependencies resolved", 
                           workflow_id=str(workflow_id),
                           resolved=resolved_count,
                           failed=failed_count)
            
            return {
                "workflow_id": str(workflow_id),
                "total_dependencies": len(dependencies),
                "resolved_count": resolved_count,
                "failed_count": failed_count,
                "resolution_results": resolution_results,
                "all_resolved": failed_count == 0
            }
            
        except Exception as e:
            self.logger.error("Failed to resolve workflow dependencies", 
                            error=str(e), workflow_id=str(workflow_id))
            return {
                "workflow_id": str(workflow_id),
                "total_dependencies": 0,
                "resolved_count": 0,
                "failed_count": 1,
                "resolution_results": [],
                "all_resolved": False,
                "error": str(e)
            }
    
    async def get_dependency_graph(self, workflow_id: UUID) -> Dict[str, Any]:
        """Get the dependency graph for a workflow."""
        try:
            self.logger.info("Getting dependency graph", workflow_id=str(workflow_id))
            
            # Build dependency graph
            graph = {
                "nodes": [],
                "edges": [],
                "workflow_id": str(workflow_id)
            }
            
            # Add current workflow as root node
            graph["nodes"].append({
                "id": str(workflow_id),
                "type": "workflow",
                "level": 0
            })
            
            # Get all dependencies recursively
            await self._build_dependency_graph(workflow_id, graph, 1)
            
            self.logger.info("Dependency graph built successfully", 
                           workflow_id=str(workflow_id),
                           node_count=len(graph["nodes"]),
                           edge_count=len(graph["edges"]))
            
            return graph
            
        except Exception as e:
            self.logger.error("Failed to get dependency graph", 
                            error=str(e), workflow_id=str(workflow_id))
            return {
                "nodes": [],
                "edges": [],
                "workflow_id": str(workflow_id),
                "error": str(e)
            }
    
    async def _build_dependency_graph(
        self,
        workflow_id: UUID,
        graph: Dict[str, Any],
        level: int
    ) -> None:
        """Recursively build dependency graph."""
        try:
            dependencies = await self.get_dependencies(workflow_id)
            
            for dependency in dependencies:
                if not dependency.is_active:
                    continue
                
                dep_workflow_id = dependency.depends_on_workflow_id
                
                # Add dependency node if not already present
                if not any(node["id"] == str(dep_workflow_id) for node in graph["nodes"]):
                    graph["nodes"].append({
                        "id": str(dep_workflow_id),
                        "type": "workflow",
                        "level": level
                    })
                
                # Add edge
                graph["edges"].append({
                    "from": str(workflow_id),
                    "to": str(dep_workflow_id),
                    "dependency_type": dependency.dependency_type,
                    "dependency_id": str(dependency.id)
                })
                
                # Recursively build graph for dependencies
                await self._build_dependency_graph(dep_workflow_id, graph, level + 1)
                
        except Exception as e:
            self.logger.error("Failed to build dependency graph", error=str(e))
    
    async def query_dependencies(
        self,
        filters: Dict[str, Any],
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Query workflow dependencies with filters."""
        try:
            self.logger.info("Querying workflow dependencies", filters=filters, limit=limit)
            
            # Query from database
            if self.db_manager:
                results = await self.db_manager.query_workflow_dependencies(filters, limit, offset)
            else:
                # Mock implementation
                results = []
            
            self.logger.info("Workflow dependencies queried successfully", result_count=len(results))
            return results
            
        except Exception as e:
            self.logger.error("Failed to query workflow dependencies", error=str(e))
            return []
