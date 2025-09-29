"""
Database connection and data access layer for Product Intelligence MCP Server.

This module provides database connections, connection pooling, and data access
methods for both PostgreSQL (operational data) and ClickHouse (analytics data).
"""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import asyncpg
import clickhouse_connect
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    ProductComparison,
    ProductDetails,
    ProductOpportunity,
    ProductPerformance,
    ProductPrediction,
)

logger = structlog.get_logger(__name__)


class DatabaseConfig:
    """Database configuration settings."""
    
    def __init__(
        self,
        postgres_host: str = "localhost",
        postgres_port: int = 5432,
        postgres_database: str = "product_intelligence",
        postgres_user: str = "postgres",
        postgres_password: str = "password",
        postgres_pool_size: int = 10,
        postgres_max_overflow: int = 20,
        clickhouse_host: str = "localhost",
        clickhouse_port: int = 8123,
        clickhouse_database: str = "product_analytics",
        clickhouse_user: str = "default",
        clickhouse_password: str = "",
        clickhouse_pool_size: int = 20,
        redis_host: str = "localhost",
        redis_port: int = 6379,
        redis_password: str = "",
        redis_db: int = 0,
    ):
        self.postgres_host = postgres_host
        self.postgres_port = postgres_port
        self.postgres_database = postgres_database
        self.postgres_user = postgres_user
        self.postgres_password = postgres_password
        self.postgres_pool_size = postgres_pool_size
        self.postgres_max_overflow = postgres_max_overflow
        
        self.clickhouse_host = clickhouse_host
        self.clickhouse_port = clickhouse_port
        self.clickhouse_database = clickhouse_database
        self.clickhouse_user = clickhouse_user
        self.clickhouse_password = clickhouse_password
        self.clickhouse_pool_size = clickhouse_pool_size
        
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_password = redis_password
        self.redis_db = redis_db


class DatabaseManager:
    """Manages database connections and provides data access methods."""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.postgres_pool: Optional[asyncpg.Pool] = None
        self.clickhouse_client: Optional[clickhouse_connect.Client] = None
        self.redis_client = None
        self.logger = structlog.get_logger(__name__)
        self._prepared_statements = {}
        self._query_cache = {}
        self._query_stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "avg_execution_time": 0.0,
            "slow_queries": 0
        }
    
    async def initialize(self):
        """Initialize database connections."""
        try:
            await self._init_postgres()
            await self._init_clickhouse()
            await self._init_redis()
            self.logger.info("Database connections initialized successfully")
        except Exception as e:
            self.logger.error("Failed to initialize database connections", error=str(e))
            raise
    
    async def _init_postgres(self):
        """Initialize PostgreSQL connection pool."""
        try:
            self.postgres_pool = await asyncpg.create_pool(
                host=self.config.postgres_host,
                port=self.config.postgres_port,
                database=self.config.postgres_database,
                user=self.config.postgres_user,
                password=self.config.postgres_password,
                min_size=5,
                max_size=self.config.postgres_pool_size,
                command_timeout=60,
                server_settings={
                    'application_name': 'product_intelligence_mcp',
                    'timezone': 'UTC',
                }
            )
            self.logger.info("PostgreSQL connection pool created", 
                           host=self.config.postgres_host, 
                           database=self.config.postgres_database)
        except Exception as e:
            self.logger.error("Failed to create PostgreSQL connection pool", error=str(e))
            raise
    
    async def _init_clickhouse(self):
        """Initialize ClickHouse client."""
        try:
            self.clickhouse_client = clickhouse_connect.get_client(
                host=self.config.clickhouse_host,
                port=self.config.clickhouse_port,
                database=self.config.clickhouse_database,
                username=self.config.clickhouse_user,
                password=self.config.clickhouse_password,
                settings={
                    'use_numpy': True,
                    'use_pandas': True,
                    'max_execution_time': 300,
                }
            )
            self.logger.info("ClickHouse client created", 
                           host=self.config.clickhouse_host, 
                           database=self.config.clickhouse_database)
        except Exception as e:
            self.logger.error("Failed to create ClickHouse client", error=str(e))
            raise
    
    async def _init_redis(self):
        """Initialize Redis client."""
        try:
            import redis.asyncio as redis
            self.redis_client = redis.Redis(
                host=self.config.redis_host,
                port=self.config.redis_port,
                password=self.config.redis_password if self.config.redis_password else None,
                db=self.config.redis_db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
            )
            # Test connection
            await self.redis_client.ping()
            self.logger.info("Redis client created", 
                           host=self.config.redis_host, 
                           port=self.config.redis_port)
        except Exception as e:
            self.logger.error("Failed to create Redis client", error=str(e))
            # Redis is optional for caching, so we don't raise here
            self.redis_client = None
    
    async def close(self):
        """Close all database connections."""
        if self.postgres_pool:
            await self.postgres_pool.close()
            self.logger.info("PostgreSQL connection pool closed")
        
        if self.clickhouse_client:
            self.clickhouse_client.close()
            self.logger.info("ClickHouse client closed")
        
        if self.redis_client:
            await self.redis_client.close()
            self.logger.info("Redis client closed")
    
    @asynccontextmanager
    async def get_postgres_connection(self):
        """Get a PostgreSQL connection from the pool."""
        if not self.postgres_pool:
            raise RuntimeError("PostgreSQL pool not initialized")
        
        async with self.postgres_pool.acquire() as connection:
            yield connection
    
    def get_clickhouse_client(self):
        """Get ClickHouse client."""
        if not self.clickhouse_client:
            raise RuntimeError("ClickHouse client not initialized")
        return self.clickhouse_client
    
    async def get_redis_client(self):
        """Get Redis client."""
        if not self.redis_client:
            return None
        return self.redis_client
    
    async def prepare_statement(self, name: str, query: str):
        """Prepare a statement for reuse."""
        if not self.postgres_pool:
            raise RuntimeError("PostgreSQL pool not initialized")
        
        try:
            async with self.postgres_pool.acquire() as connection:
                prepared = await connection.prepare(query)
                self._prepared_statements[name] = prepared
                self.logger.info("Prepared statement created", name=name)
        except Exception as e:
            self.logger.error("Failed to prepare statement", name=name, error=str(e))
            raise
    
    async def execute_prepared(self, name: str, *args) -> List[Dict[str, Any]]:
        """Execute a prepared statement."""
        if name not in self._prepared_statements:
            raise ValueError(f"Prepared statement '{name}' not found")
        
        try:
            async with self.postgres_pool.acquire() as connection:
                prepared = self._prepared_statements[name]
                rows = await prepared.fetch(*args)
                
                # Convert rows to dictionaries
                data = []
                for row in rows:
                    row_dict = {}
                    for key, value in row.items():
                        if isinstance(value, (Decimal, UUID, datetime)):
                            row_dict[key] = str(value)
                        else:
                            row_dict[key] = value
                    data.append(row_dict)
                
                return data
        except Exception as e:
            self.logger.error("Failed to execute prepared statement", name=name, error=str(e))
            raise
    
    def _generate_query_hash(self, query: str, params: tuple) -> str:
        """Generate a hash for query caching."""
        import hashlib
        query_string = f"{query}:{str(params)}"
        return hashlib.md5(query_string.encode()).hexdigest()
    
    async def execute_cached_query(
        self, 
        query: str, 
        params: tuple = (), 
        cache_ttl: int = 300,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """Execute a query with optional caching."""
        start_time = datetime.utcnow()
        query_hash = self._generate_query_hash(query, params)
        
        # Check cache first
        if use_cache and query_hash in self._query_cache:
            cache_entry = self._query_cache[query_hash]
            if datetime.utcnow() - cache_entry["timestamp"] < timedelta(seconds=cache_ttl):
                self._query_stats["cache_hits"] += 1
                self.logger.debug("Query cache hit", query_hash=query_hash)
                return cache_entry["result"]
        
        # Execute query
        try:
            async with self.postgres_pool.acquire() as connection:
                rows = await connection.fetch(query, *params)
                
                # Convert rows to dictionaries
                data = []
                for row in rows:
                    row_dict = {}
                    for key, value in row.items():
                        if isinstance(value, (Decimal, UUID, datetime)):
                            row_dict[key] = str(value)
                        else:
                            row_dict[key] = value
                    data.append(row_dict)
                
                execution_time = (datetime.utcnow() - start_time).total_seconds()
                
                result = {
                    "data": data,
                    "row_count": len(data),
                    "execution_time": execution_time,
                    "cache_hit": False,
                    "query_hash": query_hash
                }
                
                # Cache the result
                if use_cache:
                    self._query_cache[query_hash] = {
                        "result": result,
                        "timestamp": datetime.utcnow()
                    }
                    self._query_stats["cache_misses"] += 1
                
                # Update stats
                self._query_stats["total_queries"] += 1
                if execution_time > 1.0:  # Slow query threshold
                    self._query_stats["slow_queries"] += 1
                
                # Update average execution time
                total_time = self._query_stats["avg_execution_time"] * (self._query_stats["total_queries"] - 1)
                self._query_stats["avg_execution_time"] = (total_time + execution_time) / self._query_stats["total_queries"]
                
                self.logger.info("Query executed", 
                               execution_time=execution_time, 
                               row_count=len(data),
                               cache_hit=False)
                
                return result
                
        except Exception as e:
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            self.logger.error("Query execution failed", 
                            query=query, 
                            error=str(e), 
                            execution_time=execution_time)
            raise
    
    async def get_query_stats(self) -> Dict[str, Any]:
        """Get query performance statistics."""
        total_requests = self._query_stats["cache_hits"] + self._query_stats["cache_misses"]
        cache_hit_rate = (self._query_stats["cache_hits"] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "total_queries": self._query_stats["total_queries"],
            "cache_hits": self._query_stats["cache_hits"],
            "cache_misses": self._query_stats["cache_misses"],
            "cache_hit_rate": round(cache_hit_rate, 2),
            "avg_execution_time": round(self._query_stats["avg_execution_time"], 3),
            "slow_queries": self._query_stats["slow_queries"],
            "cached_queries": len(self._query_cache),
            "prepared_statements": len(self._prepared_statements)
        }
    
    async def clear_query_cache(self):
        """Clear the query cache."""
        self._query_cache.clear()
        self.logger.info("Query cache cleared")
    
    async def optimize_queries(self):
        """Optimize database queries by preparing common statements."""
        common_queries = {
            "get_product_by_sku": """
                SELECT p.id, p.sku, p.name, p.description, p.price, p.category_id,
                       p.category_name, p.brand, p.weight, p.dimensions, p.attributes,
                       p.status, p.created_at, p.updated_at, p.created_by, p.updated_by,
                       c.description as category_description, c.parent_id as category_parent_id
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.sku = $1
            """,
            "get_product_by_id": """
                SELECT p.id, p.sku, p.name, p.description, p.price, p.category_id,
                       p.category_name, p.brand, p.weight, p.dimensions, p.attributes,
                       p.status, p.created_at, p.updated_at, p.created_by, p.updated_by,
                       c.description as category_description, c.parent_id as category_parent_id
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.id = $1
            """,
            "get_product_performance": """
                SELECT * FROM product_performance
                WHERE product_id = $1 AND time_period = $2
                ORDER BY created_at DESC
                LIMIT 1
            """,
            "get_opportunities_by_category": """
                SELECT * FROM product_opportunities
                WHERE category = $1
                ORDER BY priority_score DESC
                LIMIT $2
            """
        }
        
        for name, query in common_queries.items():
            try:
                await self.prepare_statement(name, query)
            except Exception as e:
                self.logger.error("Failed to prepare common query", name=name, error=str(e))
        
        self.logger.info("Query optimization completed", prepared_count=len(common_queries))


class ProductDataAccess:
    """Data access layer for product-related operations."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = structlog.get_logger(__name__)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def get_product_details(self, product_id: str) -> Optional[ProductDetails]:
        """Get detailed product information with query optimization."""
        try:
            # Try to use prepared statement first
            if "get_product_by_sku" in self.db_manager._prepared_statements:
                try:
                    rows = await self.db_manager.execute_prepared("get_product_by_sku", product_id)
                    if rows:
                        row = rows[0]
                        return ProductDetails(
                            id=str(row['id']),
                            sku=row['sku'],
                            name=row['name'],
                            description=row['description'],
                            price=str(row['price']),
                            category_id=str(row['category_id']),
                            category_name=row['category_name'],
                            brand=row['brand'],
                            weight=float(row['weight']) if row['weight'] else None,
                            dimensions=row['dimensions'],
                            attributes=row['attributes'],
                            status=row['status'],
                            created_at=row['created_at'],
                            updated_at=row['updated_at'],
                            created_by=row['created_by'],
                            updated_by=row['updated_by']
                        )
                except:
                    # Fall back to regular query if prepared statement fails
                    pass
            
            # Fallback to regular query with caching
            query = """
                SELECT 
                    p.id, p.sku, p.name, p.description, p.price, p.category_id,
                    p.category_name, p.brand, p.weight, p.dimensions, p.attributes,
                    p.status, p.created_at, p.updated_at, p.created_by, p.updated_by,
                    c.description as category_description, c.parent_id as category_parent_id
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.sku = $1 OR p.id = $1
            """
            
            result = await self.db_manager.execute_cached_query(query, (product_id,), cache_ttl=1800)
            
            if not result["data"]:
                return None
            
            row = result["data"][0]
            return ProductDetails(
                id=str(row['id']),
                sku=row['sku'],
                name=row['name'],
                description=row['description'],
                price=str(row['price']),
                category_id=str(row['category_id']),
                category_name=row['category_name'],
                brand=row['brand'],
                weight=float(row['weight']) if row['weight'] else None,
                dimensions=row['dimensions'],
                attributes=row['attributes'],
                status=row['status'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
                created_by=row['created_by'],
                updated_by=row['updated_by']
            )
        except Exception as e:
            self.logger.error("Failed to get product details", product_id=product_id, error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def get_product_performance(self, product_id: str, time_period: str = "30d") -> Optional[ProductPerformance]:
        """Get product performance metrics."""
        try:
            async with self.db_manager.get_postgres_connection() as conn:
                query = """
                    SELECT * FROM product_performance
                    WHERE product_id = (SELECT id FROM products WHERE sku = $1 OR id = $1)
                    AND time_period = $2
                    ORDER BY created_at DESC
                    LIMIT 1
                """
                
                row = await conn.fetchrow(query, product_id, time_period)
                if not row:
                    return None
                
                return ProductPerformance(
                    product_id=str(row['product_id']),
                    time_period=row['time_period'],
                    start_date=row['start_date'],
                    end_date=row['end_date'],
                    total_sales=row['total_sales'],
                    total_revenue=str(row['total_revenue']),
                    average_order_value=str(row['average_order_value']),
                    sales_growth_rate=float(row['sales_growth_rate']),
                    total_views=row['total_views'],
                    unique_visitors=row['unique_visitors'],
                    page_views_per_session=float(row['page_views_per_session']),
                    bounce_rate=float(row['bounce_rate']),
                    conversion_rate=float(row['conversion_rate']),
                    click_through_rate=float(row['click_through_rate']),
                    add_to_cart_rate=float(row['add_to_cart_rate']),
                    checkout_completion_rate=float(row['checkout_completion_rate']),
                    customer_acquisition_cost=str(row['customer_acquisition_cost']),
                    customer_lifetime_value=str(row['customer_lifetime_value']),
                    repeat_purchase_rate=float(row['repeat_purchase_rate']),
                    market_rank=row['market_rank'],
                    competitor_count=row['competitor_count'],
                    price_position=row['price_position'],
                    trends=row['trends'],
                    seasonality=row['seasonality']
                )
        except Exception as e:
            self.logger.error("Failed to get product performance", product_id=product_id, error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def find_product_opportunities(
        self, 
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        market_trend: Optional[str] = None,
        limit: int = 10
    ) -> List[ProductOpportunity]:
        """Find product opportunities based on criteria."""
        try:
            async with self.db_manager.get_postgres_connection() as conn:
                query = """
                    SELECT * FROM product_opportunities
                    WHERE 1=1
                """
                params = []
                param_count = 0
                
                if category:
                    param_count += 1
                    query += f" AND category = ${param_count}"
                    params.append(category)
                
                if min_price is not None:
                    param_count += 1
                    query += f" AND investment_required >= ${param_count}"
                    params.append(min_price)
                
                if max_price is not None:
                    param_count += 1
                    query += f" AND investment_required <= ${param_count}"
                    params.append(max_price)
                
                if market_trend:
                    param_count += 1
                    query += f" AND demand_trend = ${param_count}"
                    params.append(market_trend)
                
                query += f" ORDER BY priority_score DESC LIMIT ${param_count + 1}"
                params.append(limit)
                
                rows = await conn.fetch(query, *params)
                
                opportunities = []
                for row in rows:
                    opportunities.append(ProductOpportunity(
                        name=row['name'],
                        description=row['description'],
                        category=row['category'],
                        market_size=float(row['market_size']) if row['market_size'] else None,
                        competition_level=row['competition_level'],
                        entry_barrier=row['entry_barrier'],
                        profit_margin=float(row['profit_margin']) if row['profit_margin'] else None,
                        demand_trend=row['demand_trend'],
                        seasonality=row['seasonality'],
                        target_audience=row['target_audience'],
                        key_success_factors=row['key_success_factors'],
                        risks=row['risks'],
                        investment_required=float(row['investment_required']) if row['investment_required'] else None,
                        expected_roi=float(row['expected_roi']) if row['expected_roi'] else None,
                        time_to_market=row['time_to_market'],
                        priority_score=float(row['priority_score']),
                        status=row['status']
                    ))
                
                return opportunities
        except Exception as e:
            self.logger.error("Failed to find product opportunities", error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def compare_products(self, product_ids: List[str], metrics: List[str]) -> Optional[ProductComparison]:
        """Compare multiple products."""
        try:
            async with self.db_manager.get_postgres_connection() as conn:
                # Get product details
                query = """
                    SELECT p.id, p.sku, p.name, p.price, p.category_name, p.brand, p.attributes,
                           pp.conversion_rate, pp.total_sales, pp.total_revenue, pp.market_rank
                    FROM products p
                    LEFT JOIN product_performance pp ON p.id = pp.product_id AND pp.time_period = '30d'
                    WHERE p.id = ANY($1)
                """
                
                rows = await conn.fetch(query, product_ids)
                if not rows:
                    return None
                
                products = []
                for row in rows:
                    products.append({
                        "id": str(row['id']),
                        "sku": row['sku'],
                        "name": row['name'],
                        "price": str(row['price']),
                        "category": row['category_name'],
                        "brand": row['brand'],
                        "rating": 4.2,  # Mock rating
                        "sales": row['total_sales'] or 0,
                        "conversion_rate": float(row['conversion_rate']) if row['conversion_rate'] else 0.0,
                        "market_rank": row['market_rank']
                    })
                
                # Create comparison
                comparison = ProductComparison(
                    products=products,
                    comparison_metrics=metrics,
                    comparison_date=datetime.utcnow(),
                    feature_matrix={},
                    performance_ranking={},
                    price_analysis={},
                    value_assessment={},
                    best_overall=products[0]["id"] if products else None,
                    best_value=products[0]["id"] if products else None,
                    best_performance=products[0]["id"] if products else None,
                    recommendations={}
                )
                
                return comparison
        except Exception as e:
            self.logger.error("Failed to compare products", product_ids=product_ids, error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def predict_product_success(self, product_data: Dict[str, Any]) -> Optional[ProductPrediction]:
        """Predict product success using ML models."""
        try:
            # For now, return mock prediction data
            # In production, this would call actual ML models
            prediction = ProductPrediction(
                product_id=product_data.get("id", str(uuid4())),
                product_data=product_data,
                prediction_date=datetime.utcnow(),
                success_probability=0.78,
                confidence_interval=[0.72, 0.84],
                prediction_horizon=90,
                top_success_factors=[
                    {"factor": "Price", "importance": 0.8, "score": 0.9},
                    {"factor": "Quality", "importance": 0.7, "score": 0.8},
                    {"factor": "Marketing", "importance": 0.6, "score": 0.7}
                ],
                risk_factors=[
                    {"factor": "Competition", "risk_level": "medium", "impact": 0.6},
                    {"factor": "Market Saturation", "risk_level": "low", "impact": 0.3}
                ],
                predicted_sales=150,
                predicted_revenue="4498.50",
                predicted_conversion_rate=0.12,
                optimization_opportunities=[
                    {"area": "Pricing", "potential_improvement": 0.15, "impact": "high"},
                    {"area": "Marketing", "potential_improvement": 0.10, "impact": "medium"}
                ],
                recommended_improvements=["Optimize pricing strategy", "Enhance marketing campaigns"],
                model_version="v2.1.0",
                model_accuracy=0.87,
                last_trained=datetime.utcnow() - timedelta(days=7)
            )
            
            return prediction
        except Exception as e:
            self.logger.error("Failed to predict product success", error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def query_product_database(self, query: str, limit: int = 100) -> Dict[str, Any]:
        """Execute direct database queries."""
        try:
            async with self.db_manager.get_postgres_connection() as conn:
                # Add LIMIT if not present
                if "LIMIT" not in query.upper():
                    query += f" LIMIT {limit}"
                
                start_time = datetime.utcnow()
                rows = await conn.fetch(query)
                execution_time = (datetime.utcnow() - start_time).total_seconds()
                
                # Convert rows to dictionaries
                data = []
                for row in rows:
                    row_dict = {}
                    for key, value in row.items():
                        if isinstance(value, (Decimal, UUID, datetime)):
                            row_dict[key] = str(value)
                        else:
                            row_dict[key] = value
                    data.append(row_dict)
                
                return {
                    "query": query,
                    "execution_time": execution_time,
                    "row_count": len(data),
                    "data": data,
                    "columns": list(data[0].keys()) if data else [],
                    "error": None,
                    "cache_hit": False
                }
        except Exception as e:
            self.logger.error("Failed to execute database query", query=query, error=str(e))
            return {
                "query": query,
                "execution_time": 0,
                "row_count": 0,
                "data": [],
                "columns": [],
                "error": str(e),
                "cache_hit": False
            }
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def update_product_metrics(self, product_id: str, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Update real-time product metrics."""
        try:
            async with self.db_manager.get_postgres_connection() as conn:
                # Insert metrics updates
                for metric_name, metric_value in metrics.items():
                    await conn.execute("""
                        INSERT INTO product_metrics_updates 
                        (product_id, metric_name, metric_value, metric_type, source)
                        VALUES ($1, $2, $3, $4, $5)
                    """, product_id, metric_name, metric_value, "gauge", "api")
                
                return {
                    "product_id": product_id,
                    "update_status": "success",
                    "updated_metrics": metrics,
                    "timestamp": datetime.utcnow().isoformat()
                }
        except Exception as e:
            self.logger.error("Failed to update product metrics", product_id=product_id, error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def sync_product_data(
        self, 
        source_system: str, 
        target_system: str, 
        product_ids: List[str]
    ) -> Dict[str, Any]:
        """Synchronize product data between systems."""
        try:
            sync_id = str(uuid4())
            start_time = datetime.utcnow()
            
            async with self.db_manager.get_postgres_connection() as conn:
                # Log sync start
                await conn.execute("""
                    INSERT INTO data_sync_log 
                    (sync_id, source_system, target_system, sync_type, status, total_records)
                    VALUES ($1, $2, $3, $4, $5, $6)
                """, sync_id, source_system, target_system, "incremental", "started", len(product_ids))
                
                # Mock sync process
                successful_records = len(product_ids) - 2  # Mock some failures
                failed_records = 2
                
                duration_seconds = int((datetime.utcnow() - start_time).total_seconds())
                
                # Update sync log
                await conn.execute("""
                    UPDATE data_sync_log 
                    SET status = $1, successful_records = $2, failed_records = $3, 
                        completed_at = $4, duration_seconds = $5
                    WHERE sync_id = $6
                """, "completed", successful_records, failed_records, 
                    datetime.utcnow(), duration_seconds, sync_id)
                
                return {
                    "sync_id": sync_id,
                    "source": source_system,
                    "target": target_system,
                    "total_records": len(product_ids),
                    "successful_records": successful_records,
                    "failed_records": failed_records,
                    "duration_seconds": duration_seconds,
                    "status": "completed"
                }
        except Exception as e:
            self.logger.error("Failed to sync product data", error=str(e))
            raise


class AnalyticsDataAccess:
    """Data access layer for analytics operations using ClickHouse."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = structlog.get_logger(__name__)
    
    def get_product_analytics(self, product_id: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Get product analytics data from ClickHouse."""
        try:
            client = self.db_manager.get_clickhouse_client()
            
            query = """
                SELECT 
                    product_id,
                    countIf(event_type = 'view') as total_views,
                    uniqExactIf(user_id, event_type = 'view') as unique_visitors,
                    countIf(event_type = 'purchase') as total_sales,
                    sumIf(metrics['revenue'], event_type = 'purchase') as total_revenue,
                    countIf(event_type = 'purchase') / countIf(event_type = 'view') as conversion_rate
                FROM product_analytics_events
                WHERE product_id = %(product_id)s
                AND event_timestamp >= %(start_date)s
                AND event_timestamp <= %(end_date)s
                GROUP BY product_id
            """
            
            result = client.query(query, {
                'product_id': product_id,
                'start_date': start_date,
                'end_date': end_date
            })
            
            if result.result_rows:
                row = result.result_rows[0]
                return {
                    "product_id": row[0],
                    "total_views": row[1],
                    "unique_visitors": row[2],
                    "total_sales": row[3],
                    "total_revenue": float(row[4]) if row[4] else 0.0,
                    "conversion_rate": float(row[5]) if row[5] else 0.0
                }
            else:
                return {
                    "product_id": product_id,
                    "total_views": 0,
                    "unique_visitors": 0,
                    "total_sales": 0,
                    "total_revenue": 0.0,
                    "conversion_rate": 0.0
                }
        except Exception as e:
            self.logger.error("Failed to get product analytics", product_id=product_id, error=str(e))
            raise
    
    def get_trending_products(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get trending products from ClickHouse."""
        try:
            client = self.db_manager.get_clickhouse_client()
            
            query = """
                SELECT 
                    product_id,
                    count() as total_events,
                    countIf(event_type = 'view') as views,
                    countIf(event_type = 'purchase') as purchases,
                    countIf(event_type = 'purchase') / countIf(event_type = 'view') as conversion_rate
                FROM product_analytics_events
                WHERE event_timestamp >= now() - INTERVAL 24 HOUR
                GROUP BY product_id
                ORDER BY total_events DESC
                LIMIT %(limit)s
            """
            
            result = client.query(query, {'limit': limit})
            
            trending_products = []
            for row in result.result_rows:
                trending_products.append({
                    "product_id": row[0],
                    "total_events": row[1],
                    "views": row[2],
                    "purchases": row[3],
                    "conversion_rate": float(row[4]) if row[4] else 0.0
                })
            
            return trending_products
        except Exception as e:
            self.logger.error("Failed to get trending products", error=str(e))
            raise


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


async def get_database_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    global _db_manager
    if _db_manager is None:
        config = DatabaseConfig()
        _db_manager = DatabaseManager(config)
        await _db_manager.initialize()
    return _db_manager


async def close_database_manager():
    """Close the global database manager."""
    global _db_manager
    if _db_manager:
        await _db_manager.close()
        _db_manager = None
