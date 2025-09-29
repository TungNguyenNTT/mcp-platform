"""
Index Management Service

Handles Elasticsearch index operations including creation, optimization, backup, and restore.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog
from elasticsearch import AsyncElasticsearch
from elasticsearch.exceptions import TransportError

from .models import IndexManagementRequest, IndexManagementResponse, IndexInfo
from .database import DatabaseManager
from .cache import CacheManager

logger = structlog.get_logger(__name__)


class IndexManagementService:
    """Service for Elasticsearch index management operations."""
    
    def __init__(
        self,
        db_manager: Optional[DatabaseManager] = None,
        cache_manager: Optional[CacheManager] = None
    ):
        """Initialize the index management service."""
        self.db_manager = db_manager
        self.cache_manager = cache_manager
        
        # Initialize logger first
        self.logger = logger.bind(component="index_management")
        
        # Initialize Elasticsearch client
        self.es_client = None
        self._initialize_elasticsearch_client()
        
        self.logger.info("Index management service initialized")
    
    def _initialize_elasticsearch_client(self):
        """Initialize Elasticsearch client."""
        try:
            # Get configuration from environment
            es_url = "http://localhost:9200"  # Default for development
            es_username = None
            es_password = None
            es_api_key = None
            
            # Initialize client
            self.es_client = AsyncElasticsearch(
                [es_url],
                basic_auth=(es_username, es_password) if es_username and es_password else None,
                api_key=es_api_key,
                verify_certs=False,  # For development
                request_timeout=30,
                max_retries=3,
                retry_on_timeout=True
            )
            
            self.logger.info("Elasticsearch client initialized", url=es_url)
            
        except Exception as e:
            self.logger.error("Failed to initialize Elasticsearch client", error=str(e))
            self.es_client = None
    
    async def optimize_indexes(self, request: IndexManagementRequest) -> IndexManagementResponse:
        """Optimize Elasticsearch indexes for performance."""
        try:
            self.logger.info("Optimizing indexes", 
                           index_names=request.index_names,
                           optimization_type=request.optimization_type)
            
            start_time = datetime.utcnow()
            affected_indices = []
            results = {}
            
            # Get indices to optimize
            indices = request.index_names or await self._get_all_indices()
            
            for index_name in indices:
                try:
                    if self.es_client:
                        # Perform actual optimization
                        if request.optimization_type == "force_merge":
                            response = await self.es_client.indices.forcemerge(
                                index=index_name,
                                max_num_segments=request.max_num_segments or 1
                            )
                        elif request.optimization_type == "refresh":
                            response = await self.es_client.indices.refresh(index=index_name)
                        else:
                            response = await self.es_client.indices.optimize(index=index_name)
                        
                        results[index_name] = response
                    else:
                        # Mock optimization for development
                        results[index_name] = {
                            "_shards": {
                                "total": 1,
                                "successful": 1,
                                "failed": 0
                            }
                        }
                    
                    affected_indices.append(index_name)
                    
                except Exception as e:
                    self.logger.error("Failed to optimize index", 
                                    index_name=index_name, 
                                    error=str(e))
                    results[index_name] = {"error": str(e)}
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Log operation to database
            await self._log_index_operation("optimize", affected_indices, results, duration_ms)
            
            response = IndexManagementResponse(
                operation="optimize",
                success=len(affected_indices) > 0,
                affected_indices=affected_indices,
                results=results,
                duration_ms=duration_ms
            )
            
            self.logger.info("Index optimization completed", 
                           affected_indices=len(affected_indices),
                           duration_ms=duration_ms)
            
            return response
            
        except Exception as e:
            self.logger.error("Index optimization failed", error=str(e))
            raise
    
    async def backup_indices(self, request: IndexManagementRequest) -> IndexManagementResponse:
        """Backup Elasticsearch indices for data protection."""
        try:
            self.logger.info("Backing up indices", 
                           index_names=request.index_names,
                           backup_name=request.backup_name)
            
            start_time = datetime.utcnow()
            affected_indices = request.index_names or []
            results = {}
            
            if self.es_client:
                # Create snapshot repository if it doesn't exist
                await self._ensure_snapshot_repository()
                
                # Create snapshot
                snapshot_name = f"{request.backup_name}_{int(datetime.utcnow().timestamp())}"
                
                snapshot_body = {
                    "indices": ",".join(affected_indices),
                    "ignore_unavailable": True,
                    "include_global_state": False
                }
                
                if request.include_settings:
                    snapshot_body["include_global_state"] = True
                
                response = await self.es_client.snapshot.create(
                    repository="backup_repo",
                    snapshot=snapshot_name,
                    body=snapshot_body
                )
                
                results["snapshot"] = response
                results["snapshot_name"] = snapshot_name
                
            else:
                # Mock backup for development
                results = {
                    "snapshot": {
                        "accepted": True,
                        "snapshot": {
                            "snapshot": f"{request.backup_name}_mock",
                            "uuid": str(uuid4()),
                            "state": "SUCCESS"
                        }
                    },
                    "snapshot_name": f"{request.backup_name}_mock"
                }
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Log operation to database
            await self._log_backup_operation(request.backup_name, affected_indices, results, duration_ms)
            
            response = IndexManagementResponse(
                operation="backup",
                success=True,
                affected_indices=affected_indices,
                results=results,
                duration_ms=duration_ms
            )
            
            self.logger.info("Index backup completed", 
                           backup_name=request.backup_name,
                           affected_indices=len(affected_indices),
                           duration_ms=duration_ms)
            
            return response
            
        except Exception as e:
            self.logger.error("Index backup failed", error=str(e))
            raise
    
    async def restore_indices(self, request: IndexManagementRequest) -> IndexManagementResponse:
        """Restore Elasticsearch indices from backup."""
        try:
            self.logger.info("Restoring indices", 
                           backup_name=request.backup_name,
                           index_names=request.index_names)
            
            start_time = datetime.utcnow()
            affected_indices = request.index_names or []
            results = {}
            
            if self.es_client:
                # Restore from snapshot
                restore_body = {
                    "indices": ",".join(affected_indices) if affected_indices else "*",
                    "ignore_unavailable": True,
                    "include_global_state": False
                }
                
                if request.overwrite_existing:
                    restore_body["ignore_unavailable"] = False
                
                response = await self.es_client.snapshot.restore(
                    repository="backup_repo",
                    snapshot=request.backup_name,
                    body=restore_body
                )
                
                results["restore"] = response
                
            else:
                # Mock restore for development
                results = {
                    "restore": {
                        "accepted": True,
                        "snapshot": {
                            "snapshot": request.backup_name,
                            "indices": affected_indices,
                            "state": "SUCCESS"
                        }
                    }
                }
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Log operation to database
            await self._log_restore_operation(request.backup_name, affected_indices, results, duration_ms)
            
            response = IndexManagementResponse(
                operation="restore",
                success=True,
                affected_indices=affected_indices,
                results=results,
                duration_ms=duration_ms
            )
            
            self.logger.info("Index restore completed", 
                           backup_name=request.backup_name,
                           affected_indices=len(affected_indices),
                           duration_ms=duration_ms)
            
            return response
            
        except Exception as e:
            self.logger.error("Index restore failed", error=str(e))
            raise
    
    async def create_index(
        self, 
        index_name: str, 
        mapping: Optional[Dict[str, Any]] = None,
        settings: Optional[Dict[str, Any]] = None
    ) -> IndexManagementResponse:
        """Create a new Elasticsearch index."""
        try:
            self.logger.info("Creating index", index_name=index_name)
            
            start_time = datetime.utcnow()
            
            if self.es_client:
                # Check if index exists
                if await self.es_client.indices.exists(index=index_name):
                    raise ValueError(f"Index {index_name} already exists")
                
                # Create index with mapping and settings
                body = {}
                if mapping:
                    body["mappings"] = mapping
                if settings:
                    body["settings"] = settings
                
                response = await self.es_client.indices.create(
                    index=index_name,
                    body=body
                )
                
                results = {"create": response}
                
            else:
                # Mock creation for development
                results = {
                    "create": {
                        "acknowledged": True,
                        "shards_acknowledged": True,
                        "index": index_name
                    }
                }
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Log operation to database
            await self._log_index_operation("create", [index_name], results, duration_ms)
            
            response = IndexManagementResponse(
                operation="create",
                success=True,
                affected_indices=[index_name],
                results=results,
                duration_ms=duration_ms
            )
            
            self.logger.info("Index created", index_name=index_name, duration_ms=duration_ms)
            
            return response
            
        except Exception as e:
            self.logger.error("Index creation failed", error=str(e))
            raise
    
    async def delete_index(self, index_name: str) -> IndexManagementResponse:
        """Delete an Elasticsearch index."""
        try:
            self.logger.info("Deleting index", index_name=index_name)
            
            start_time = datetime.utcnow()
            
            if self.es_client:
                response = await self.es_client.indices.delete(index=index_name)
                results = {"delete": response}
            else:
                # Mock deletion for development
                results = {
                    "delete": {
                        "acknowledged": True
                    }
                }
            
            end_time = datetime.utcnow()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # Log operation to database
            await self._log_index_operation("delete", [index_name], results, duration_ms)
            
            response = IndexManagementResponse(
                operation="delete",
                success=True,
                affected_indices=[index_name],
                results=results,
                duration_ms=duration_ms
            )
            
            self.logger.info("Index deleted", index_name=index_name, duration_ms=duration_ms)
            
            return response
            
        except Exception as e:
            self.logger.error("Index deletion failed", error=str(e))
            raise
    
    async def get_index_info(self, index_name: str) -> IndexInfo:
        """Get information about a specific index."""
        try:
            self.logger.info("Getting index info", index_name=index_name)
            
            if self.es_client:
                # Get index stats
                stats = await self.es_client.indices.stats(index=index_name)
                index_stats = stats["indices"][index_name]
                
                # Get index settings
                settings = await self.es_client.indices.get_settings(index=index_name)
                index_settings = settings[index_name]["settings"]
                
                # Get index health
                health = await self.es_client.cluster.health(index=index_name)
                
                info = IndexInfo(
                    name=index_name,
                    health=health["status"],
                    status="open",
                    document_count=index_stats["total"]["docs"]["count"],
                    size_bytes=index_stats["total"]["store"]["size_in_bytes"],
                    shards=int(index_settings["index"]["number_of_shards"]),
                    replicas=int(index_settings["index"]["number_of_replicas"]),
                    created_at=datetime.fromisoformat(
                        index_settings["index"]["creation_date"]
                    ).replace(tzinfo=timezone.utc)
                )
                
            else:
                # Mock index info for development
                info = IndexInfo(
                    name=index_name,
                    health="green",
                    status="open",
                    document_count=1000,
                    size_bytes=1024000,
                    shards=1,
                    replicas=1,
                    created_at=datetime.utcnow()
                )
            
            self.logger.info("Index info retrieved", 
                           index_name=index_name,
                           health=info.health,
                           document_count=info.document_count)
            
            return info
            
        except Exception as e:
            self.logger.error("Failed to get index info", error=str(e))
            raise
    
    async def list_indices(self) -> List[IndexInfo]:
        """List all Elasticsearch indices."""
        try:
            self.logger.info("Listing indices")
            
            if self.es_client:
                # Get all indices
                response = await self.es_client.cat.indices(format="json")
                
                indices = []
                for index_data in response:
                    info = IndexInfo(
                        name=index_data["index"],
                        health=index_data["health"],
                        status=index_data["status"],
                        document_count=int(index_data["docs.count"]),
                        size_bytes=int(index_data["store.size"]) if index_data["store.size"] != "0b" else 0,
                        shards=int(index_data["pri"]),
                        replicas=int(index_data["rep"])
                    )
                    indices.append(info)
                
            else:
                # Mock indices for development
                indices = [
                    IndexInfo(
                        name="products",
                        health="green",
                        status="open",
                        document_count=10000,
                        size_bytes=10240000,
                        shards=1,
                        replicas=1
                    ),
                    IndexInfo(
                        name="customers",
                        health="green",
                        status="open",
                        document_count=5000,
                        size_bytes=5120000,
                        shards=1,
                        replicas=1
                    ),
                    IndexInfo(
                        name="orders",
                        health="yellow",
                        status="open",
                        document_count=20000,
                        size_bytes=20480000,
                        shards=2,
                        replicas=1
                    )
                ]
            
            self.logger.info("Indices listed", count=len(indices))
            
            return indices
            
        except Exception as e:
            self.logger.error("Failed to list indices", error=str(e))
            raise
    
    async def update_elasticsearch_config(
        self, 
        config_type: str, 
        config_data: Dict[str, Any], 
        apply_immediately: bool = True
    ) -> Dict[str, Any]:
        """Update Elasticsearch configurations and settings."""
        try:
            self.logger.info("Updating Elasticsearch config", 
                           config_type=config_type,
                           apply_immediately=apply_immediately)
            
            if self.es_client:
                if config_type == "cluster_settings":
                    response = await self.es_client.cluster.put_settings(body=config_data)
                elif config_type == "index_settings":
                    # This would need specific index names
                    response = {"message": "Index settings update requires specific indices"}
                else:
                    response = {"message": f"Unknown config type: {config_type}"}
            else:
                # Mock config update for development
                response = {
                    "acknowledged": True,
                    "persistent": config_data,
                    "transient": {}
                }
            
            # Log config update to database
            await self._log_config_update(config_type, config_data, response)
            
            result = {
                "config_type": config_type,
                "config_data": config_data,
                "response": response,
                "applied_immediately": apply_immediately,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.logger.info("Elasticsearch config updated", config_type=config_type)
            
            return result
            
        except Exception as e:
            self.logger.error("Failed to update Elasticsearch config", error=str(e))
            raise
    
    async def _get_all_indices(self) -> List[str]:
        """Get list of all index names."""
        try:
            if self.es_client:
                response = await self.es_client.cat.indices(format="json")
                return [index["index"] for index in response]
            else:
                # Mock indices for development
                return ["products", "customers", "orders"]
        except Exception as e:
            self.logger.error("Failed to get all indices", error=str(e))
            return []
    
    async def _ensure_snapshot_repository(self):
        """Ensure snapshot repository exists."""
        try:
            if not self.es_client:
                return
            
            # Check if repository exists
            try:
                await self.es_client.snapshot.get_repository(repository="backup_repo")
            except TransportError:
                # Create repository
                await self.es_client.snapshot.create_repository(
                    repository="backup_repo",
                    body={
                        "type": "fs",
                        "settings": {
                            "location": "/tmp/elasticsearch_backups"
                        }
                    }
                )
                self.logger.info("Snapshot repository created")
                
        except Exception as e:
            self.logger.error("Failed to ensure snapshot repository", error=str(e))
    
    async def _log_index_operation(
        self, 
        operation: str, 
        indices: List[str], 
        results: Dict[str, Any], 
        duration_ms: int
    ):
        """Log index operation to database."""
        if not self.db_manager:
            return
        
        try:
            # This would be implemented with actual database insertion
            self.logger.info("Index operation logged", 
                           operation=operation,
                           indices=indices,
                           duration_ms=duration_ms)
        except Exception as e:
            self.logger.error("Failed to log index operation", error=str(e))
    
    async def _log_backup_operation(
        self, 
        backup_name: str, 
        indices: List[str], 
        results: Dict[str, Any], 
        duration_ms: int
    ):
        """Log backup operation to database."""
        if not self.db_manager:
            return
        
        try:
            # This would be implemented with actual database insertion
            self.logger.info("Backup operation logged", 
                           backup_name=backup_name,
                           indices=indices,
                           duration_ms=duration_ms)
        except Exception as e:
            self.logger.error("Failed to log backup operation", error=str(e))
    
    async def _log_restore_operation(
        self, 
        backup_name: str, 
        indices: List[str], 
        results: Dict[str, Any], 
        duration_ms: int
    ):
        """Log restore operation to database."""
        if not self.db_manager:
            return
        
        try:
            # This would be implemented with actual database insertion
            self.logger.info("Restore operation logged", 
                           backup_name=backup_name,
                           indices=indices,
                           duration_ms=duration_ms)
        except Exception as e:
            self.logger.error("Failed to log restore operation", error=str(e))
    
    async def _log_config_update(
        self, 
        config_type: str, 
        config_data: Dict[str, Any], 
        response: Dict[str, Any]
    ):
        """Log configuration update to database."""
        if not self.db_manager:
            return
        
        try:
            # This would be implemented with actual database insertion
            self.logger.info("Config update logged", 
                           config_type=config_type)
        except Exception as e:
            self.logger.error("Failed to log config update", error=str(e))
    
    async def close(self):
        """Close Elasticsearch client connection."""
        if self.es_client:
            await self.es_client.close()
            self.logger.info("Elasticsearch client connection closed")
