"""
Platform BI Cache Manager

This module provides caching functionality for the Platform BI MCP server,
including Redis-based caching and cache invalidation strategies.
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from enum import Enum

from .database import RedisManager, DatabaseConfig

logger = logging.getLogger(__name__)


class CacheStrategy(Enum):
    """Cache strategy enumeration."""
    WRITE_THROUGH = "write_through"
    WRITE_BEHIND = "write_behind"
    CACHE_ASIDE = "cache_aside"
    REFRESH_AHEAD = "refresh_ahead"


class CacheConfig:
    """Cache configuration model."""
    
    def __init__(
        self,
        default_ttl: int = 3600,  # 1 hour
        max_ttl: int = 86400,     # 24 hours
        min_ttl: int = 60,        # 1 minute
        strategy: CacheStrategy = CacheStrategy.CACHE_ASIDE,
        enable_compression: bool = True,
        enable_serialization: bool = True
    ):
        self.default_ttl = default_ttl
        self.max_ttl = max_ttl
        self.min_ttl = min_ttl
        self.strategy = strategy
        self.enable_compression = enable_compression
        self.enable_serialization = enable_serialization


class CacheManager:
    """Cache manager for Platform BI data."""
    
    def __init__(self, redis_manager: RedisManager, config: CacheConfig = None):
        """Initialize cache manager."""
        self.redis = redis_manager
        self.config = config or CacheConfig()
        self.logger = logging.getLogger(__name__)
        self._cache_stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0,
            "errors": 0
        }
    
    def _get_cache_key(self, prefix: str, key: str, version: str = "v1") -> str:
        """Generate cache key with prefix and version."""
        return f"platform_bi:{prefix}:{version}:{key}"
    
    def _serialize_value(self, value: Any) -> str:
        """Serialize value for caching."""
        if not self.config.enable_serialization:
            return str(value)
        
        try:
            return json.dumps(value, default=str)
        except Exception as e:
            self.logger.error(f"Failed to serialize value: {e}")
            return str(value)
    
    def _deserialize_value(self, value: str) -> Any:
        """Deserialize value from cache."""
        if not self.config.enable_serialization:
            return value
        
        try:
            return json.loads(value)
        except Exception as e:
            self.logger.error(f"Failed to deserialize value: {e}")
            return value
    
    def _calculate_ttl(self, ttl: Optional[int] = None) -> int:
        """Calculate TTL with bounds checking."""
        if ttl is None:
            return self.config.default_ttl
        
        return max(self.config.min_ttl, min(ttl, self.config.max_ttl))
    
    async def get(self, prefix: str, key: str, version: str = "v1") -> Optional[Any]:
        """Get value from cache."""
        try:
            cache_key = self._get_cache_key(prefix, key, version)
            value = await self.redis.get(cache_key)
            
            if value is not None:
                self._cache_stats["hits"] += 1
                self.logger.debug(f"Cache hit for key: {cache_key}")
                return self._deserialize_value(value)
            else:
                self._cache_stats["misses"] += 1
                self.logger.debug(f"Cache miss for key: {cache_key}")
                return None
                
        except Exception as e:
            self._cache_stats["errors"] += 1
            self.logger.error(f"Failed to get from cache: {e}")
            return None
    
    async def set(
        self, 
        prefix: str, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None,
        version: str = "v1"
    ) -> bool:
        """Set value in cache."""
        try:
            cache_key = self._get_cache_key(prefix, key, version)
            serialized_value = self._serialize_value(value)
            calculated_ttl = self._calculate_ttl(ttl)
            
            success = await self.redis.set(cache_key, serialized_value, calculated_ttl)
            
            if success:
                self._cache_stats["sets"] += 1
                self.logger.debug(f"Cache set for key: {cache_key}, TTL: {calculated_ttl}")
            
            return success
            
        except Exception as e:
            self._cache_stats["errors"] += 1
            self.logger.error(f"Failed to set cache: {e}")
            return False
    
    async def delete(self, prefix: str, key: str, version: str = "v1") -> bool:
        """Delete value from cache."""
        try:
            cache_key = self._get_cache_key(prefix, key, version)
            success = await self.redis.delete(cache_key)
            
            if success:
                self._cache_stats["deletes"] += 1
                self.logger.debug(f"Cache delete for key: {cache_key}")
            
            return success
            
        except Exception as e:
            self._cache_stats["errors"] += 1
            self.logger.error(f"Failed to delete from cache: {e}")
            return False
    
    async def exists(self, prefix: str, key: str, version: str = "v1") -> bool:
        """Check if key exists in cache."""
        try:
            cache_key = self._get_cache_key(prefix, key, version)
            return await self.redis.exists(cache_key)
        except Exception as e:
            self.logger.error(f"Failed to check cache existence: {e}")
            return False
    
    async def get_or_set(
        self,
        prefix: str,
        key: str,
        factory_func,
        ttl: Optional[int] = None,
        version: str = "v1"
    ) -> Any:
        """Get value from cache or set it using factory function."""
        try:
            # Try to get from cache first
            cached_value = await self.get(prefix, key, version)
            if cached_value is not None:
                return cached_value
            
            # Generate value using factory function
            value = await factory_func() if asyncio.iscoroutinefunction(factory_func) else factory_func()
            
            # Set in cache
            await self.set(prefix, key, value, ttl, version)
            
            return value
            
        except Exception as e:
            self.logger.error(f"Failed to get or set cache: {e}")
            # Return factory result even if caching fails
            return await factory_func() if asyncio.iscoroutinefunction(factory_func) else factory_func()
    
    async def invalidate_pattern(self, prefix: str, pattern: str, version: str = "v1") -> int:
        """Invalidate cache keys matching pattern."""
        try:
            # This would require Redis SCAN command implementation
            # For now, we'll use a simple approach
            cache_pattern = self._get_cache_key(prefix, pattern, version)
            # In a real implementation, you'd use Redis SCAN to find matching keys
            self.logger.warning("Pattern invalidation not fully implemented")
            return 0
            
        except Exception as e:
            self.logger.error(f"Failed to invalidate pattern: {e}")
            return 0
    
    async def clear_prefix(self, prefix: str, version: str = "v1") -> int:
        """Clear all cache keys with given prefix."""
        try:
            # This would require Redis SCAN command implementation
            # For now, we'll use a simple approach
            self.logger.warning("Prefix clearing not fully implemented")
            return 0
            
        except Exception as e:
            self.logger.error(f"Failed to clear prefix: {e}")
            return 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self._cache_stats["hits"] + self._cache_stats["misses"]
        hit_rate = (self._cache_stats["hits"] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "hits": self._cache_stats["hits"],
            "misses": self._cache_stats["misses"],
            "sets": self._cache_stats["sets"],
            "deletes": self._cache_stats["deletes"],
            "errors": self._cache_stats["errors"],
            "hit_rate_percent": round(hit_rate, 2),
            "total_requests": total_requests
        }
    
    def reset_stats(self):
        """Reset cache statistics."""
        self._cache_stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0,
            "errors": 0
        }
    
    # Business-specific cache methods
    async def get_sales_dashboard_cache(
        self, 
        start_date: str, 
        end_date: str, 
        customer_id: Optional[str] = None,
        product_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Get sales dashboard from cache."""
        key = f"sales_dashboard:{start_date}:{end_date}:{customer_id or 'all'}:{product_id or 'all'}"
        return await self.get("dashboard", key)
    
    async def set_sales_dashboard_cache(
        self, 
        start_date: str, 
        end_date: str, 
        data: Dict[str, Any],
        customer_id: Optional[str] = None,
        product_id: Optional[str] = None,
        ttl: int = 1800  # 30 minutes
    ) -> bool:
        """Set sales dashboard in cache."""
        key = f"sales_dashboard:{start_date}:{end_date}:{customer_id or 'all'}:{product_id or 'all'}"
        return await self.set("dashboard", key, data, ttl)
    
    async def get_revenue_analysis_cache(
        self, 
        start_date: str, 
        end_date: str, 
        analysis_type: str
    ) -> Optional[Dict[str, Any]]:
        """Get revenue analysis from cache."""
        key = f"revenue_analysis:{start_date}:{end_date}:{analysis_type}"
        return await self.get("analysis", key)
    
    async def set_revenue_analysis_cache(
        self, 
        start_date: str, 
        end_date: str, 
        analysis_type: str,
        data: Dict[str, Any],
        ttl: int = 3600  # 1 hour
    ) -> bool:
        """Set revenue analysis in cache."""
        key = f"revenue_analysis:{start_date}:{end_date}:{analysis_type}"
        return await self.set("analysis", key, data, ttl)
    
    async def get_customer_analytics_cache(
        self, 
        customer_id: Optional[str], 
        segment: Optional[str],
        analysis_type: str
    ) -> Optional[Dict[str, Any]]:
        """Get customer analytics from cache."""
        key = f"customer_analytics:{customer_id or 'all'}:{segment or 'all'}:{analysis_type}"
        return await self.get("analytics", key)
    
    async def set_customer_analytics_cache(
        self, 
        customer_id: Optional[str], 
        segment: Optional[str],
        analysis_type: str,
        data: Dict[str, Any],
        ttl: int = 1800  # 30 minutes
    ) -> bool:
        """Set customer analytics in cache."""
        key = f"customer_analytics:{customer_id or 'all'}:{segment or 'all'}:{analysis_type}"
        return await self.set("analytics", key, data, ttl)
    
    async def get_roi_analysis_cache(
        self, 
        start_date: str, 
        end_date: str, 
        campaign_id: Optional[str]
    ) -> Optional[Dict[str, Any]]:
        """Get ROI analysis from cache."""
        key = f"roi_analysis:{start_date}:{end_date}:{campaign_id or 'all'}"
        return await self.get("roi", key)
    
    async def set_roi_analysis_cache(
        self, 
        start_date: str, 
        end_date: str, 
        campaign_id: Optional[str],
        data: Dict[str, Any],
        ttl: int = 3600  # 1 hour
    ) -> bool:
        """Set ROI analysis in cache."""
        key = f"roi_analysis:{start_date}:{end_date}:{campaign_id or 'all'}"
        return await self.set("roi", key, data, ttl)
    
    async def get_business_report_cache(
        self, 
        report_type: str, 
        start_date: str, 
        end_date: str
    ) -> Optional[Dict[str, Any]]:
        """Get business report from cache."""
        key = f"business_report:{report_type}:{start_date}:{end_date}"
        return await self.get("reports", key)
    
    async def set_business_report_cache(
        self, 
        report_type: str, 
        start_date: str, 
        end_date: str,
        data: Dict[str, Any],
        ttl: int = 7200  # 2 hours
    ) -> bool:
        """Set business report in cache."""
        key = f"business_report:{report_type}:{start_date}:{end_date}"
        return await self.set("reports", key, data, ttl)
    
    async def invalidate_sales_cache(self, start_date: str, end_date: str):
        """Invalidate sales-related cache entries."""
        try:
            # Invalidate dashboard cache
            await self.delete("dashboard", f"sales_dashboard:{start_date}:{end_date}:all:all")
            
            # Invalidate analysis cache
            await self.delete("analysis", f"revenue_analysis:{start_date}:{end_date}:monthly")
            
            self.logger.info(f"Invalidated sales cache for period {start_date} to {end_date}")
            
        except Exception as e:
            self.logger.error(f"Failed to invalidate sales cache: {e}")
    
    async def invalidate_customer_cache(self, customer_id: Optional[str] = None):
        """Invalidate customer-related cache entries."""
        try:
            if customer_id:
                # Invalidate specific customer cache
                await self.delete("analytics", f"customer_analytics:{customer_id}:all:individual")
            else:
                # Invalidate all customer analytics cache
                await self.clear_prefix("analytics")
            
            self.logger.info(f"Invalidated customer cache for customer: {customer_id or 'all'}")
            
        except Exception as e:
            self.logger.error(f"Failed to invalidate customer cache: {e}")
    
    async def invalidate_roi_cache(self, campaign_id: Optional[str] = None):
        """Invalidate ROI-related cache entries."""
        try:
            if campaign_id:
                # Invalidate specific campaign cache
                await self.delete("roi", f"roi_analysis:all:all:{campaign_id}")
            else:
                # Invalidate all ROI cache
                await self.clear_prefix("roi")
            
            self.logger.info(f"Invalidated ROI cache for campaign: {campaign_id or 'all'}")
            
        except Exception as e:
            self.logger.error(f"Failed to invalidate ROI cache: {e}")
    
    async def warm_up_cache(self, common_queries: List[Dict[str, Any]]):
        """Warm up cache with common queries."""
        try:
            for query in common_queries:
                query_type = query.get("type")
                if query_type == "sales_dashboard":
                    await self.get_sales_dashboard_cache(
                        query["start_date"],
                        query["end_date"],
                        query.get("customer_id"),
                        query.get("product_id")
                    )
                elif query_type == "revenue_analysis":
                    await self.get_revenue_analysis_cache(
                        query["start_date"],
                        query["end_date"],
                        query["analysis_type"]
                    )
                elif query_type == "customer_analytics":
                    await self.get_customer_analytics_cache(
                        query.get("customer_id"),
                        query.get("segment"),
                        query["analysis_type"]
                    )
            
            self.logger.info(f"Warmed up cache with {len(common_queries)} queries")
            
        except Exception as e:
            self.logger.error(f"Failed to warm up cache: {e}")
    
    async def get_cache_health(self) -> Dict[str, Any]:
        """Get cache health status."""
        try:
            # Test Redis connection
            test_key = "health_check"
            await self.redis.set(test_key, "ok", 10)
            test_value = await self.redis.get(test_key)
            await self.redis.delete(test_key)
            
            if test_value == "ok":
                return {
                    "status": "healthy",
                    "redis_connected": True,
                    "stats": self.get_stats(),
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "status": "unhealthy",
                    "redis_connected": False,
                    "error": "Redis test failed",
                    "timestamp": datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "redis_connected": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }


# Global cache manager instance
_cache_manager: Optional[CacheManager] = None


async def init_cache() -> CacheManager:
    """Initialize the global cache manager."""
    global _cache_manager
    
    if _cache_manager is None:
        try:
            # Create database config
            from .database import DatabaseConfig
            config = DatabaseConfig()
            
            # Create Redis manager
            redis_manager = RedisManager(config)
            await redis_manager.connect()
            
            # Create cache manager
            _cache_manager = CacheManager(redis_manager)
            
            logger.info("✅ Cache manager initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize cache manager: {e}")
            raise
    
    return _cache_manager


def get_cache_manager() -> Optional[CacheManager]:
    """Get the global cache manager instance."""
    return _cache_manager
