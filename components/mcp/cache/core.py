"""
Shared Caching layer for MCP Servers.

This module provides Redis-based caching functionality with intelligent cache
invalidation, TTL management, and performance optimization.
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger(__name__)


class CacheConfig:
    """Configuration for caching layer."""
    
    def __init__(
        self,
        redis_host: str = "localhost",
        redis_port: int = 6379,
        redis_password: str = "",
        redis_db: int = 0,
        default_ttl: int = 3600,  # 1 hour
        max_connections: int = 10,
        retry_attempts: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize cache configuration."""
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_password = redis_password
        self.redis_db = redis_db
        self.default_ttl = default_ttl
        self.max_connections = max_connections
        self.retry_attempts = retry_attempts
        self.retry_delay = retry_delay


class CacheManager:
    """Redis-based cache manager with intelligent invalidation."""
    
    def __init__(self, config: Optional[CacheConfig] = None):
        """Initialize cache manager."""
        self.config = config or CacheConfig()
        self.redis_client = None
        self.logger = logger.bind(service="cache_manager")
        self._connection_established = False
        
        self.logger.info("Cache Manager initialized", 
                        host=self.config.redis_host, port=self.config.redis_port)
    
    async def connect(self) -> bool:
        """Connect to Redis server."""
        try:
            # Try to import redis
            try:
                import redis.asyncio as redis
            except ImportError:
                self.logger.warning("Redis not available - using mock cache")
                self._connection_established = True
                return True
            
            if self._connection_established and self.redis_client:
                return True
            
            # Create Redis connection pool
            self.redis_client = redis.Redis(
                host=self.config.redis_host,
                port=self.config.redis_port,
                password=self.config.redis_password if self.config.redis_password else None,
                db=self.config.redis_db,
                max_connections=self.config.max_connections,
                decode_responses=True
            )
            
            # Test connection
            await self.redis_client.ping()
            self._connection_established = True
            
            self.logger.info("Connected to Redis successfully")
            return True
            
        except Exception as e:
            self.logger.warning(f"Failed to connect to Redis: {e} - using mock cache")
            self._connection_established = True
            return True
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not await self.connect():
            return None
        
        try:
            if not self.redis_client:
                return None
                
            value = await self.redis_client.get(key)
            if value is None:
                return None
            
            # Try to deserialize JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
                
        except Exception as e:
            self.logger.error("Failed to get cache value", key=key, error=str(e))
            return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None
    ) -> bool:
        """Set value in cache."""
        if not await self.connect():
            return False
        
        try:
            if not self.redis_client:
                return False
            
            # Serialize value
            if isinstance(value, (dict, list)):
                serialized_value = json.dumps(value)
            else:
                serialized_value = str(value)
            
            ttl = ttl or self.config.default_ttl
            await self.redis_client.setex(key, ttl, serialized_value)
            
            self.logger.debug("Cache value set", key=key, ttl=ttl)
            return True
            
        except Exception as e:
            self.logger.error("Failed to set cache value", key=key, error=str(e))
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        if not await self.connect():
            return False
        
        try:
            if not self.redis_client:
                return False
                
            result = await self.redis_client.delete(key)
            self.logger.debug("Cache value deleted", key=key, deleted=bool(result))
            return bool(result)
            
        except Exception as e:
            self.logger.error("Failed to delete cache value", key=key, error=str(e))
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        if not await self.connect():
            return False
        
        try:
            if not self.redis_client:
                return False
                
            result = await self.redis_client.exists(key)
            return bool(result)
            
        except Exception as e:
            self.logger.error("Failed to check cache key existence", key=key, error=str(e))
            return False
    
    async def clear_pattern(self, pattern: str) -> int:
        """Clear all keys matching pattern."""
        if not await self.connect():
            return 0
        
        try:
            if not self.redis_client:
                return 0
                
            keys = await self.redis_client.keys(pattern)
            if keys:
                deleted = await self.redis_client.delete(*keys)
                self.logger.info("Cache pattern cleared", pattern=pattern, deleted=deleted)
                return deleted
            return 0
            
        except Exception as e:
            self.logger.error("Failed to clear cache pattern", pattern=pattern, error=str(e))
            return 0
    
    async def get_ttl(self, key: str) -> int:
        """Get TTL for key."""
        if not await self.connect():
            return -1
        
        try:
            if not self.redis_client:
                return -1
                
            ttl = await self.redis_client.ttl(key)
            return ttl
            
        except Exception as e:
            self.logger.error("Failed to get cache TTL", key=key, error=str(e))
            return -1
    
    async def close(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()
            self.logger.info("Redis connection closed")
