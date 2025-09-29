"""
Caching layer for Product Intelligence MCP Server.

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
        max_connections: int = 20,
        connection_timeout: int = 5,
        socket_timeout: int = 5,
        retry_on_timeout: bool = True,
        decode_responses: bool = True,
    ):
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_password = redis_password
        self.redis_db = redis_db
        self.default_ttl = default_ttl
        self.max_connections = max_connections
        self.connection_timeout = connection_timeout
        self.socket_timeout = socket_timeout
        self.retry_on_timeout = retry_on_timeout
        self.decode_responses = decode_responses


class CacheManager:
    """Redis-based cache manager with intelligent invalidation."""
    
    def __init__(self, config: CacheConfig):
        self.config = config
        self.redis_client = None
        self.logger = structlog.get_logger(__name__)
        self._cache_stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0,
            "errors": 0
        }
    
    async def initialize(self):
        """Initialize Redis connection."""
        try:
            import redis.asyncio as redis
            
            self.redis_client = redis.Redis(
                host=self.config.redis_host,
                port=self.config.redis_port,
                password=self.config.redis_password if self.config.redis_password else None,
                db=self.config.redis_db,
                decode_responses=self.config.decode_responses,
                socket_connect_timeout=self.config.connection_timeout,
                socket_timeout=self.config.socket_timeout,
                retry_on_timeout=self.config.retry_on_timeout,
                max_connections=self.config.max_connections,
            )
            
            # Test connection
            await self.redis_client.ping()
            self.logger.info("Redis cache manager initialized successfully")
            
        except Exception as e:
            self.logger.error("Failed to initialize Redis cache manager", error=str(e))
            self.redis_client = None
    
    async def close(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()
            self.logger.info("Redis cache manager closed")
    
    def _get_key(self, prefix: str, identifier: str, version: str = "v1") -> str:
        """Generate cache key with versioning."""
        return f"pi:{prefix}:{version}:{identifier}"
    
    def _serialize_value(self, value: Any) -> str:
        """Serialize value for Redis storage."""
        if isinstance(value, (dict, list, tuple)):
            return json.dumps(value, default=str)
        elif isinstance(value, (int, float, str, bool)):
            return str(value)
        else:
            return json.dumps(value, default=str)
    
    def _deserialize_value(self, value: str, expected_type: type = None) -> Any:
        """Deserialize value from Redis storage."""
        if expected_type in (int, float, str, bool):
            return expected_type(value)
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def get(self, key: str, expected_type: type = None) -> Optional[Any]:
        """Get value from cache."""
        if not self.redis_client:
            return None
        
        try:
            value = await self.redis_client.get(key)
            if value is None:
                self._cache_stats["misses"] += 1
                return None
            
            self._cache_stats["hits"] += 1
            return self._deserialize_value(value, expected_type)
            
        except Exception as e:
            self.logger.error("Cache get error", key=key, error=str(e))
            self._cache_stats["errors"] += 1
            return None
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None,
        tags: Optional[List[str]] = None
    ) -> bool:
        """Set value in cache with TTL and tags."""
        if not self.redis_client:
            return False
        
        try:
            ttl = ttl or self.config.default_ttl
            serialized_value = self._serialize_value(value)
            
            # Set the main value
            await self.redis_client.setex(key, ttl, serialized_value)
            
            # Store tags for invalidation
            if tags:
                for tag in tags:
                    tag_key = f"pi:tags:{tag}"
                    await self.redis_client.sadd(tag_key, key)
                    await self.redis_client.expire(tag_key, ttl)
            
            self._cache_stats["sets"] += 1
            return True
            
        except Exception as e:
            self.logger.error("Cache set error", key=key, error=str(e))
            self._cache_stats["errors"] += 1
            return False
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        if not self.redis_client:
            return False
        
        try:
            result = await self.redis_client.delete(key)
            self._cache_stats["deletes"] += 1
            return bool(result)
            
        except Exception as e:
            self.logger.error("Cache delete error", key=key, error=str(e))
            self._cache_stats["errors"] += 1
            return False
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def invalidate_by_tag(self, tag: str) -> int:
        """Invalidate all keys with a specific tag."""
        if not self.redis_client:
            return 0
        
        try:
            tag_key = f"pi:tags:{tag}"
            keys = await self.redis_client.smembers(tag_key)
            
            if not keys:
                return 0
            
            # Delete all keys with this tag
            deleted_count = 0
            for key in keys:
                if await self.delete(key):
                    deleted_count += 1
            
            # Delete the tag set itself
            await self.redis_client.delete(tag_key)
            
            self.logger.info("Cache invalidation completed", tag=tag, deleted_count=deleted_count)
            return deleted_count
            
        except Exception as e:
            self.logger.error("Cache invalidation error", tag=tag, error=str(e))
            self._cache_stats["errors"] += 1
            return 0
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate all keys matching a pattern."""
        if not self.redis_client:
            return 0
        
        try:
            keys = await self.redis_client.keys(pattern)
            if not keys:
                return 0
            
            deleted_count = await self.redis_client.delete(*keys)
            self.logger.info("Pattern invalidation completed", pattern=pattern, deleted_count=deleted_count)
            return deleted_count
            
        except Exception as e:
            self.logger.error("Pattern invalidation error", pattern=pattern, error=str(e))
            self._cache_stats["errors"] += 1
            return 0
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self._cache_stats["hits"] + self._cache_stats["misses"]
        hit_rate = (self._cache_stats["hits"] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "hits": self._cache_stats["hits"],
            "misses": self._cache_stats["misses"],
            "sets": self._cache_stats["sets"],
            "deletes": self._cache_stats["deletes"],
            "errors": self._cache_stats["errors"],
            "hit_rate": round(hit_rate, 2),
            "total_requests": total_requests
        }
    
    async def clear_all(self) -> bool:
        """Clear all cache entries."""
        if not self.redis_client:
            return False
        
        try:
            await self.redis_client.flushdb()
            self.logger.info("Cache cleared successfully")
            return True
        except Exception as e:
            self.logger.error("Cache clear error", error=str(e))
            return False


class ProductCacheService:
    """High-level caching service for product intelligence operations."""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache = cache_manager
        self.logger = structlog.get_logger(__name__)
    
    async def get_product_details(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Get product details from cache."""
        key = self.cache._get_key("product", product_id)
        return await self.cache.get(key, dict)
    
    async def set_product_details(
        self, 
        product_id: str, 
        details: Dict[str, Any], 
        ttl: int = 1800  # 30 minutes
    ) -> bool:
        """Cache product details."""
        key = self.cache._get_key("product", product_id)
        tags = ["products", f"product:{product_id}"]
        return await self.cache.set(key, details, ttl, tags)
    
    async def get_product_performance(
        self, 
        product_id: str, 
        time_period: str
    ) -> Optional[Dict[str, Any]]:
        """Get product performance from cache."""
        key = self.cache._get_key("performance", f"{product_id}:{time_period}")
        return await self.cache.get(key, dict)
    
    async def set_product_performance(
        self, 
        product_id: str, 
        time_period: str, 
        performance: Dict[str, Any], 
        ttl: int = 900  # 15 minutes
    ) -> bool:
        """Cache product performance."""
        key = self.cache._get_key("performance", f"{product_id}:{time_period}")
        tags = ["performance", f"product:{product_id}"]
        return await self.cache.set(key, performance, ttl, tags)
    
    async def get_product_opportunities(
        self, 
        category: str, 
        filters: Dict[str, Any]
    ) -> Optional[List[Dict[str, Any]]]:
        """Get product opportunities from cache."""
        filter_key = self._generate_filter_key(filters)
        key = self.cache._get_key("opportunities", f"{category}:{filter_key}")
        return await self.cache.get(key, list)
    
    async def set_product_opportunities(
        self, 
        category: str, 
        filters: Dict[str, Any], 
        opportunities: List[Dict[str, Any]], 
        ttl: int = 3600  # 1 hour
    ) -> bool:
        """Cache product opportunities."""
        filter_key = self._generate_filter_key(filters)
        key = self.cache._get_key("opportunities", f"{category}:{filter_key}")
        tags = ["opportunities", f"category:{category}"]
        return await self.cache.set(key, opportunities, ttl, tags)
    
    async def get_product_comparison(
        self, 
        product_ids: List[str]
    ) -> Optional[Dict[str, Any]]:
        """Get product comparison from cache."""
        comparison_key = ":".join(sorted(product_ids))
        key = self.cache._get_key("comparison", comparison_key)
        return await self.cache.get(key, dict)
    
    async def set_product_comparison(
        self, 
        product_ids: List[str], 
        comparison: Dict[str, Any], 
        ttl: int = 1800  # 30 minutes
    ) -> bool:
        """Cache product comparison."""
        comparison_key = ":".join(sorted(product_ids))
        key = self.cache._get_key("comparison", comparison_key)
        tags = ["comparisons"] + [f"product:{pid}" for pid in product_ids]
        return await self.cache.set(key, comparison, ttl, tags)
    
    async def get_product_prediction(
        self, 
        product_data_hash: str
    ) -> Optional[Dict[str, Any]]:
        """Get product prediction from cache."""
        key = self.cache._get_key("prediction", product_data_hash)
        return await self.cache.get(key, dict)
    
    async def set_product_prediction(
        self, 
        product_data_hash: str, 
        prediction: Dict[str, Any], 
        ttl: int = 7200  # 2 hours
    ) -> bool:
        """Cache product prediction."""
        key = self.cache._get_key("prediction", product_data_hash)
        tags = ["predictions"]
        return await self.cache.set(key, prediction, ttl, tags)
    
    async def invalidate_product(self, product_id: str) -> int:
        """Invalidate all cache entries for a specific product."""
        deleted_count = 0
        
        # Invalidate by product tag
        deleted_count += await self.cache.invalidate_by_tag(f"product:{product_id}")
        
        # Invalidate specific patterns
        patterns = [
            f"pi:product:*:{product_id}",
            f"pi:performance:*:{product_id}:*",
            f"pi:comparison:*:{product_id}*",
        ]
        
        for pattern in patterns:
            deleted_count += await self.cache.invalidate_pattern(pattern)
        
        self.logger.info("Product cache invalidation completed", 
                        product_id=product_id, 
                        deleted_count=deleted_count)
        return deleted_count
    
    async def invalidate_category(self, category: str) -> int:
        """Invalidate all cache entries for a specific category."""
        deleted_count = await self.cache.invalidate_by_tag(f"category:{category}")
        
        self.logger.info("Category cache invalidation completed", 
                        category=category, 
                        deleted_count=deleted_count)
        return deleted_count
    
    def _generate_filter_key(self, filters: Dict[str, Any]) -> str:
        """Generate a consistent key for filter combinations."""
        sorted_filters = sorted(filters.items())
        return ":".join([f"{k}={v}" for k, v in sorted_filters if v is not None])
    
    async def warm_cache(self, product_ids: List[str]) -> Dict[str, Any]:
        """Warm cache with frequently accessed data."""
        warmed_count = 0
        errors = 0
        
        for product_id in product_ids:
            try:
                # This would typically call the actual service methods
                # For now, we'll just log the warming attempt
                self.logger.info("Warming cache for product", product_id=product_id)
                warmed_count += 1
            except Exception as e:
                self.logger.error("Cache warming error", product_id=product_id, error=str(e))
                errors += 1
        
        return {
            "warmed_count": warmed_count,
            "errors": errors,
            "total_products": len(product_ids)
        }


# Global cache manager instance
_cache_manager: Optional[CacheManager] = None


async def get_cache_manager() -> Optional[CacheManager]:
    """Get the global cache manager instance."""
    global _cache_manager
    if _cache_manager is None:
        config = CacheConfig()
        _cache_manager = CacheManager(config)
        await _cache_manager.initialize()
    return _cache_manager


async def close_cache_manager():
    """Close the global cache manager."""
    global _cache_manager
    if _cache_manager:
        await _cache_manager.close()
        _cache_manager = None
