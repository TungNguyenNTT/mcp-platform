"""
Cache Manager for Elasticsearch MCP

Handles caching operations for Elasticsearch integration data.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import structlog
import redis.asyncio as redis
from pydantic import BaseModel

logger = structlog.get_logger(__name__)


class CacheConfig(BaseModel):
    """Cache configuration model."""
    url: str = "redis://localhost:6379/0"
    max_connections: int = 10
    socket_timeout: int = 5
    socket_connect_timeout: int = 5
    retry_on_timeout: bool = True
    health_check_interval: int = 30
    default_ttl: int = 300  # 5 minutes


class CacheManager:
    """Cache manager for Elasticsearch MCP operations."""
    
    def __init__(self, config: Optional[CacheConfig] = None):
        """Initialize cache manager."""
        self.config = config or CacheConfig()
        self.redis_client = None
        self._initialize_redis_client()
        
        self.logger = logger.bind(component="cache")
        self.logger.info("Cache manager initialized")
    
    def _initialize_redis_client(self):
        """Initialize Redis client."""
        try:
            self.redis_client = redis.from_url(
                self.config.url,
                max_connections=self.config.max_connections,
                socket_timeout=self.config.socket_timeout,
                socket_connect_timeout=self.config.socket_connect_timeout,
                retry_on_timeout=self.config.retry_on_timeout,
                health_check_interval=self.config.health_check_interval,
                decode_responses=True
            )
            
            self.logger.info("Redis client initialized", url=self.config.url)
            
        except Exception as e:
            self.logger.error("Failed to initialize Redis client", error=str(e))
            self.redis_client = None
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        try:
            if not self.redis_client:
                return None
            
            value = await self.redis_client.get(key)
            if value:
                # Try to deserialize JSON
                try:
                    return json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    return value
            
            return None
            
        except Exception as e:
            self.logger.error("Failed to get from cache", key=key, error=str(e))
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache."""
        try:
            if not self.redis_client:
                return False
            
            # Serialize value
            if isinstance(value, (dict, list)):
                serialized_value = json.dumps(value)
            else:
                serialized_value = str(value)
            
            # Set with TTL
            ttl = ttl or self.config.default_ttl
            await self.redis_client.setex(key, ttl, serialized_value)
            
            return True
            
        except Exception as e:
            self.logger.error("Failed to set cache", key=key, error=str(e))
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        try:
            if not self.redis_client:
                return False
            
            result = await self.redis_client.delete(key)
            return result > 0
            
        except Exception as e:
            self.logger.error("Failed to delete from cache", key=key, error=str(e))
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        try:
            if not self.redis_client:
                return False
            
            result = await self.redis_client.exists(key)
            return result > 0
            
        except Exception as e:
            self.logger.error("Failed to check cache existence", key=key, error=str(e))
            return False
    
    async def expire(self, key: str, ttl: int) -> bool:
        """Set expiration for key."""
        try:
            if not self.redis_client:
                return False
            
            result = await self.redis_client.expire(key, ttl)
            return result
            
        except Exception as e:
            self.logger.error("Failed to set cache expiration", key=key, error=str(e))
            return False
    
    async def get_ttl(self, key: str) -> int:
        """Get TTL for key."""
        try:
            if not self.redis_client:
                return -1
            
            ttl = await self.redis_client.ttl(key)
            return ttl
            
        except Exception as e:
            self.logger.error("Failed to get cache TTL", key=key, error=str(e))
            return -1
    
    async def clear_pattern(self, pattern: str) -> int:
        """Clear all keys matching pattern."""
        try:
            if not self.redis_client:
                return 0
            
            keys = await self.redis_client.keys(pattern)
            if keys:
                result = await self.redis_client.delete(*keys)
                return result
            
            return 0
            
        except Exception as e:
            self.logger.error("Failed to clear cache pattern", pattern=pattern, error=str(e))
            return 0
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        try:
            if not self.redis_client:
                return {
                    "status": "not_configured",
                    "hit_rate": 0,
                    "miss_rate": 0,
                    "total_operations": 0,
                    "errors": 0
                }
            
            info = await self.redis_client.info()
            
            # Calculate hit rate
            hits = info.get("keyspace_hits", 0)
            misses = info.get("keyspace_misses", 0)
            total_ops = hits + misses
            hit_rate = (hits / total_ops * 100) if total_ops > 0 else 0
            
            return {
                "status": "healthy",
                "hit_rate": hit_rate,
                "miss_rate": 100 - hit_rate,
                "total_operations": total_ops,
                "connected_clients": info.get("connected_clients", 0),
                "used_memory": info.get("used_memory", 0),
                "used_memory_percent": info.get("used_memory_percentage", 0),
                "keyspace_hits": hits,
                "keyspace_misses": misses,
                "errors": 0  # Would track actual errors
            }
            
        except Exception as e:
            self.logger.error("Failed to get cache stats", error=str(e))
            return {
                "status": "error",
                "error": str(e),
                "hit_rate": 0,
                "miss_rate": 0,
                "total_operations": 0,
                "errors": 1
            }
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform cache health check."""
        try:
            if not self.redis_client:
                return {
                    "status": "not_configured",
                    "error": "Redis client not initialized"
                }
            
            # Test connection with ping
            start_time = asyncio.get_event_loop().time()
            await self.redis_client.ping()
            end_time = asyncio.get_event_loop().time()
            response_time = (end_time - start_time) * 1000  # Convert to ms
            
            return {
                "status": "healthy",
                "response_time_ms": response_time,
                "timestamp": "2024-12-19T10:00:00Z"
            }
            
        except Exception as e:
            self.logger.error("Cache health check failed", error=str(e))
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": "2024-12-19T10:00:00Z"
            }
    
    async def close(self):
        """Close cache connections."""
        try:
            if self.redis_client:
                await self.redis_client.close()
            
            self.logger.info("Cache connections closed")
            
        except Exception as e:
            self.logger.error("Failed to close cache connections", error=str(e))
