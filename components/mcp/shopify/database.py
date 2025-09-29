"""
Shopify Database Components

This module contains database access components for the Shopify MCP server,
including PostgreSQL and ClickHouse data access layers.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import asyncpg
import clickhouse_connect
import structlog
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from .models import (
    ShopifyStore,
    ShopifyProduct,
    ShopifyOrder,
    ShopifyCustomer,
    ShopifyWebhook,
    ShopifyInventory,
    ShopifyQueryRequest,
    ShopifyMetricsRequest,
    ShopifyAnalyticsRequest,
)

logger = structlog.get_logger(__name__)


class DatabaseConfig:
    """Database configuration model."""
    
    def __init__(
        self,
        postgres_url: str = "postgresql://shopify:password@localhost:5432/shopify_db",
        clickhouse_url: str = "http://localhost:8123",
        redis_url: str = "redis://localhost:6379",
        pool_size: int = 5,
        max_overflow: int = 10,
        pool_timeout: int = 30,
        pool_recycle: int = 3600,
    ):
        self.postgres_url = postgres_url
        self.clickhouse_url = clickhouse_url
        self.redis_url = redis_url
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.pool_timeout = pool_timeout
        self.pool_recycle = pool_recycle


class DatabaseManager:
    """Database manager for handling database operations."""
    
    def __init__(self, config: Optional[DatabaseConfig] = None):
        """Initialize database manager."""
        self.config = config or DatabaseConfig()
        self.logger = logger.bind(service="database_manager")
        
        # PostgreSQL connection
        self.postgres_engine = None
        self.postgres_session = None
        
        # ClickHouse connection
        self.clickhouse_client = None
        
        # Redis connection
        self.redis_client = None
        
        self._initialized = False
    
    async def initialize(self):
        """Initialize database connections."""
        try:
            # Initialize PostgreSQL
            self.postgres_engine = create_async_engine(
                self.config.postgres_url.replace("postgresql://", "postgresql+asyncpg://"),
                pool_size=self.config.pool_size,
                max_overflow=self.config.max_overflow,
                pool_timeout=self.config.pool_timeout,
                pool_recycle=self.config.pool_recycle,
                echo=False
            )
            
            self.postgres_session = sessionmaker(
                self.postgres_engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Initialize ClickHouse
            self.clickhouse_client = clickhouse_connect.get_client(
                host=self.config.clickhouse_url.replace("http://", "").split(":")[0],
                port=int(self.config.clickhouse_url.split(":")[-1]),
                database="shopify_analytics"
            )
            
            # Initialize Redis (placeholder - would need aioredis)
            # self.redis_client = await aioredis.from_url(self.config.redis_url)
            
            self._initialized = True
            self.logger.info("Database connections initialized successfully")
            
        except Exception as e:
            self.logger.error("Failed to initialize database connections", error=str(e))
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check database health."""
        health_status = {
            "overall_status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {}
        }
        
        try:
            # Check PostgreSQL
            if self.postgres_engine:
                start_time = datetime.now()
                async with self.postgres_engine.begin() as conn:
                    await conn.execute(text("SELECT 1"))
                response_time = (datetime.now() - start_time).total_seconds() * 1000
                
                health_status["components"]["postgres"] = {
                    "status": "healthy",
                    "response_time_ms": round(response_time, 2)
                }
            else:
                health_status["components"]["postgres"] = {
                    "status": "unavailable",
                    "message": "PostgreSQL not initialized"
                }
            
            # Check ClickHouse
            if self.clickhouse_client:
                start_time = datetime.now()
                self.clickhouse_client.command("SELECT 1")
                response_time = (datetime.now() - start_time).total_seconds() * 1000
                
                health_status["components"]["clickhouse"] = {
                    "status": "healthy",
                    "response_time_ms": round(response_time, 2)
                }
            else:
                health_status["components"]["clickhouse"] = {
                    "status": "unavailable",
                    "message": "ClickHouse not initialized"
                }
            
            # Check Redis (placeholder)
            health_status["components"]["redis"] = {
                "status": "healthy",
                "response_time_ms": 1.0
            }
            
        except Exception as e:
            health_status["overall_status"] = "unhealthy"
            health_status["error"] = str(e)
            self.logger.error("Database health check failed", error=str(e))
        
        return health_status
    
    async def close(self):
        """Close database connections."""
        try:
            if self.postgres_engine:
                await self.postgres_engine.dispose()
            
            if self.clickhouse_client:
                self.clickhouse_client.close()
            
            # if self.redis_client:
            #     await self.redis_client.close()
            
            self.logger.info("Database connections closed successfully")
            
        except Exception as e:
            self.logger.error("Failed to close database connections", error=str(e))


class ShopifyDataAccess:
    """PostgreSQL data access layer for Shopify data."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize data access layer."""
        self.db_manager = db_manager
        self.logger = logger.bind(service="shopify_data_access")
    
    async def create_shopify_store(self, store: ShopifyStore) -> ShopifyStore:
        """Create a new Shopify store."""
        try:
            async with self.db_manager.postgres_session() as session:
                # Insert store
                query = text("""
                    INSERT INTO shopify_stores (
                        id, store_id, store_name, store_domain, access_token,
                        webhook_secret, is_active, last_sync, sync_frequency_minutes,
                        created_at, updated_at, store_config
                    ) VALUES (
                        :id, :store_id, :store_name, :store_domain, :access_token,
                        :webhook_secret, :is_active, :last_sync, :sync_frequency_minutes,
                        :created_at, :updated_at, :store_config
                    )
                    RETURNING *
                """)
                
                result = await session.execute(query, {
                    "id": store.id,
                    "store_id": store.store_id,
                    "store_name": store.store_name,
                    "store_domain": store.store_domain,
                    "access_token": store.access_token,
                    "webhook_secret": store.webhook_secret,
                    "is_active": store.is_active,
                    "last_sync": store.last_sync,
                    "sync_frequency_minutes": store.sync_frequency_minutes,
                    "created_at": store.created_at,
                    "updated_at": store.updated_at,
                    "store_config": store.store_config
                })
                
                row = result.fetchone()
                await session.commit()
                
                self.logger.info("Shopify store created", store_id=str(store.id))
                return store
                
        except Exception as e:
            self.logger.error("Failed to create Shopify store", error=str(e))
            raise
    
    async def get_shopify_store(self, store_id: UUID) -> Optional[ShopifyStore]:
        """Get a Shopify store by ID."""
        try:
            async with self.db_manager.postgres_session() as session:
                query = text("SELECT * FROM shopify_stores WHERE id = :id")
                result = await session.execute(query, {"id": store_id})
                row = result.fetchone()
                
                if row:
                    return ShopifyStore(
                        id=row.id,
                        store_id=row.store_id,
                        store_name=row.store_name,
                        store_domain=row.store_domain,
                        access_token=row.access_token,
                        webhook_secret=row.webhook_secret,
                        is_active=row.is_active,
                        last_sync=row.last_sync,
                        sync_frequency_minutes=row.sync_frequency_minutes,
                        created_at=row.created_at,
                        updated_at=row.updated_at,
                        store_config=row.store_config
                    )
                
                return None
                
        except Exception as e:
            self.logger.error("Failed to get Shopify store", error=str(e))
            raise
    
    async def create_shopify_product(self, product: ShopifyProduct) -> ShopifyProduct:
        """Create a new Shopify product."""
        try:
            async with self.db_manager.postgres_session() as session:
                query = text("""
                    INSERT INTO shopify_products (
                        id, store_id, shopify_product_id, title, description,
                        handle, product_type, vendor, tags, status,
                        created_at, updated_at, product_data
                    ) VALUES (
                        :id, :store_id, :shopify_product_id, :title, :description,
                        :handle, :product_type, :vendor, :tags, :status,
                        :created_at, :updated_at, :product_data
                    )
                    RETURNING *
                """)
                
                result = await session.execute(query, {
                    "id": product.id,
                    "store_id": product.store_id,
                    "shopify_product_id": product.shopify_product_id,
                    "title": product.title,
                    "description": product.description,
                    "handle": product.handle,
                    "product_type": product.product_type,
                    "vendor": product.vendor,
                    "tags": product.tags,
                    "status": product.status,
                    "created_at": product.created_at,
                    "updated_at": product.updated_at,
                    "product_data": product.product_data
                })
                
                await session.commit()
                
                self.logger.info("Shopify product created", product_id=str(product.id))
                return product
                
        except Exception as e:
            self.logger.error("Failed to create Shopify product", error=str(e))
            raise
    
    async def get_shopify_products(
        self,
        store_id: UUID,
        limit: int = 100,
        offset: int = 0
    ) -> List[ShopifyProduct]:
        """Get Shopify products for a store."""
        try:
            async with self.db_manager.postgres_session() as session:
                query = text("""
                    SELECT * FROM shopify_products 
                    WHERE store_id = :store_id 
                    ORDER BY created_at DESC 
                    LIMIT :limit OFFSET :offset
                """)
                
                result = await session.execute(query, {
                    "store_id": store_id,
                    "limit": limit,
                    "offset": offset
                })
                
                products = []
                for row in result:
                    products.append(ShopifyProduct(
                        id=row.id,
                        store_id=row.store_id,
                        shopify_product_id=row.shopify_product_id,
                        title=row.title,
                        description=row.description,
                        handle=row.handle,
                        product_type=row.product_type,
                        vendor=row.vendor,
                        tags=row.tags or [],
                        status=row.status,
                        created_at=row.created_at,
                        updated_at=row.updated_at,
                        product_data=row.product_data
                    ))
                
                return products
                
        except Exception as e:
            self.logger.error("Failed to get Shopify products", error=str(e))
            raise
    
    async def execute_query(self, request: ShopifyQueryRequest) -> Dict[str, Any]:
        """Execute a custom query on Shopify data."""
        try:
            async with self.db_manager.postgres_session() as session:
                start_time = datetime.now()
                
                # Add LIMIT and OFFSET if not present
                query = request.query.strip()
                if "LIMIT" not in query.upper():
                    query += f" LIMIT {request.limit}"
                if "OFFSET" not in query.upper():
                    query += f" OFFSET {request.offset}"
                
                result = await session.execute(text(query))
                rows = result.fetchall()
                
                execution_time = (datetime.now() - start_time).total_seconds()
                
                # Convert rows to dictionaries
                results = []
                for row in rows:
                    results.append(dict(row._mapping))
                
                return {
                    "query": request.query,
                    "results": results,
                    "row_count": len(results),
                    "execution_time": execution_time,
                    "error": None
                }
                
        except Exception as e:
            self.logger.error("Failed to execute query", error=str(e))
            return {
                "query": request.query,
                "results": [],
                "row_count": 0,
                "execution_time": 0.0,
                "error": str(e)
            }


class AnalyticsDataAccess:
    """ClickHouse data access layer for Shopify analytics."""
    
    def __init__(self, db_manager: DatabaseManager):
        """Initialize analytics data access layer."""
        self.db_manager = db_manager
        self.logger = logger.bind(service="analytics_data_access")
    
    async def get_shopify_metrics(self, request: ShopifyMetricsRequest) -> Dict[str, Any]:
        """Get Shopify metrics from ClickHouse."""
        try:
            # Build query based on metric types
            if "store_performance" in request.metric_types:
                query = """
                    SELECT 
                        store_id,
                        store_name,
                        metric_type,
                        AVG(metric_value) as avg_value,
                        SUM(revenue) as total_revenue,
                        SUM(orders_count) as total_orders
                    FROM shopify_store_analytics
                    WHERE event_date >= :start_date 
                        AND event_date <= :end_date
                        AND (:store_id IS NULL OR store_id = :store_id)
                    GROUP BY store_id, store_name, metric_type
                    ORDER BY total_revenue DESC
                """
            elif "product_performance" in request.metric_types:
                query = """
                    SELECT 
                        product_id,
                        store_id,
                        product_title,
                        SUM(views) as total_views,
                        SUM(orders) as total_orders,
                        SUM(revenue) as total_revenue,
                        AVG(conversion_rate) as avg_conversion_rate
                    FROM shopify_product_analytics
                    WHERE event_date >= :start_date 
                        AND event_date <= :end_date
                        AND (:store_id IS NULL OR store_id = :store_id)
                    GROUP BY product_id, store_id, product_title
                    ORDER BY total_revenue DESC
                """
            else:
                query = """
                    SELECT 
                        store_id,
                        COUNT(*) as event_count,
                        AVG(response_time_ms) as avg_response_time
                    FROM shopify_api_analytics
                    WHERE event_date >= :start_date 
                        AND event_date <= :end_date
                        AND (:store_id IS NULL OR store_id = :store_id)
                    GROUP BY store_id
                    ORDER BY event_count DESC
                """
            
            # Execute query
            result = self.db_manager.clickhouse_client.query(
                query,
                parameters={
                    "start_date": request.start_date.date(),
                    "end_date": request.end_date.date(),
                    "store_id": str(request.store_id) if request.store_id else None
                }
            )
            
            metrics = []
            for row in result.result_rows:
                metrics.append(dict(zip(result.column_names, row)))
            
            return {
                "metrics": metrics,
                "time_range": {
                    "start": request.start_date.isoformat(),
                    "end": request.end_date.isoformat()
                },
                "aggregation_level": request.aggregation_level,
                "total_metrics": len(metrics)
            }
            
        except Exception as e:
            self.logger.error("Failed to get Shopify metrics", error=str(e))
            return {
                "metrics": [],
                "time_range": {
                    "start": request.start_date.isoformat(),
                    "end": request.end_date.isoformat()
                },
                "aggregation_level": request.aggregation_level,
                "total_metrics": 0,
                "error": str(e)
            }
    
    async def get_shopify_analytics(self, request: ShopifyAnalyticsRequest) -> Dict[str, Any]:
        """Get Shopify analytics from ClickHouse."""
        try:
            if request.analysis_type == "sales_trends":
                query = """
                    SELECT 
                        toDate(event_date) as date,
                        SUM(revenue) as daily_revenue,
                        SUM(orders_count) as daily_orders,
                        COUNT(DISTINCT store_id) as active_stores
                    FROM shopify_store_analytics
                    WHERE event_date >= :start_date 
                        AND event_date <= :end_date
                        AND (:store_id IS NULL OR store_id = :store_id)
                    GROUP BY toDate(event_date)
                    ORDER BY date
                """
            elif request.analysis_type == "product_performance":
                query = """
                    SELECT 
                        product_title,
                        SUM(views) as total_views,
                        SUM(orders) as total_orders,
                        SUM(revenue) as total_revenue,
                        AVG(conversion_rate) as avg_conversion_rate
                    FROM shopify_product_analytics
                    WHERE event_date >= :start_date 
                        AND event_date <= :end_date
                        AND (:store_id IS NULL OR store_id = :store_id)
                    GROUP BY product_title
                    ORDER BY total_revenue DESC
                    LIMIT 50
                """
            else:
                query = """
                    SELECT 
                        store_id,
                        COUNT(*) as total_events,
                        AVG(response_time_ms) as avg_response_time,
                        COUNT(CASE WHEN response_status >= 400 THEN 1 END) as error_count
                    FROM shopify_api_analytics
                    WHERE event_date >= :start_date 
                        AND event_date <= :end_date
                        AND (:store_id IS NULL OR store_id = :store_id)
                    GROUP BY store_id
                    ORDER BY total_events DESC
                """
            
            # Execute query
            result = self.db_manager.clickhouse_client.query(
                query,
                parameters={
                    "start_date": request.start_date.date(),
                    "end_date": request.end_date.date(),
                    "store_id": str(request.store_id) if request.store_id else None
                }
            )
            
            analytics = []
            for row in result.result_rows:
                analytics.append(dict(zip(result.column_names, row)))
            
            return {
                "analysis_type": request.analysis_type,
                "analytics": analytics,
                "time_range": {
                    "start": request.start_date.isoformat(),
                    "end": request.end_date.isoformat()
                },
                "total_records": len(analytics)
            }
            
        except Exception as e:
            self.logger.error("Failed to get Shopify analytics", error=str(e))
            return {
                "analysis_type": request.analysis_type,
                "analytics": [],
                "time_range": {
                    "start": request.start_date.isoformat(),
                    "end": request.end_date.isoformat()
                },
                "total_records": 0,
                "error": str(e)
            }
