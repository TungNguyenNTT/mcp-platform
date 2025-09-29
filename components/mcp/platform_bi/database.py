"""
Platform BI Database Integration

This module provides database connectivity and data access for the Platform BI MCP server,
including PostgreSQL for business data and ClickHouse for analytics.
"""

import asyncio
import logging
from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple, Union
from contextlib import asynccontextmanager

import asyncpg
import clickhouse_connect
import redis.asyncio as redis
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class DatabaseConfig(BaseModel):
    """Database configuration model."""
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="platform_bi")
    postgres_user: str = Field(default="platform_bi")
    postgres_password: str = Field(default="password")
    postgres_pool_size: int = Field(default=10)
    postgres_max_overflow: int = Field(default=20)
    
    clickhouse_host: str = Field(default="localhost")
    clickhouse_port: int = Field(default=9000)
    clickhouse_db: str = Field(default="analytics")
    clickhouse_user: str = Field(default="platform_bi")
    clickhouse_password: str = Field(default="password")
    
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)
    redis_password: Optional[str] = None
    redis_db: int = Field(default=0)
    redis_pool_size: int = Field(default=10)


class PostgreSQLManager:
    """PostgreSQL database manager for business data."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize PostgreSQL manager."""
        self.config = config
        self.pool: Optional[asyncpg.Pool] = None
        self.logger = logging.getLogger(__name__)
    
    async def connect(self):
        """Connect to PostgreSQL database."""
        try:
            self.pool = await asyncpg.create_pool(
                host=self.config.postgres_host,
                port=self.config.postgres_port,
                database=self.config.postgres_db,
                user=self.config.postgres_user,
                password=self.config.postgres_password,
                min_size=5,
                max_size=self.config.postgres_pool_size,
                command_timeout=60
            )
            self.logger.info("Connected to PostgreSQL database")
        except Exception as e:
            self.logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from PostgreSQL database."""
        if self.pool:
            await self.pool.close()
            self.logger.info("Disconnected from PostgreSQL database")
    
    @asynccontextmanager
    async def get_connection(self):
        """Get database connection from pool."""
        if not self.pool:
            await self.connect()
        
        async with self.pool.acquire() as connection:
            yield connection
    
    async def execute_query(self, query: str, params: Optional[Tuple] = None) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results."""
        try:
            async with self.get_connection() as conn:
                if params:
                    rows = await conn.fetch(query, *params)
                else:
                    rows = await conn.fetch(query)
                
                return [dict(row) for row in rows]
        except Exception as e:
            self.logger.error(f"Failed to execute query: {e}")
            raise
    
    async def execute_insert(self, query: str, params: Optional[Tuple] = None) -> str:
        """Execute an INSERT query and return the inserted ID."""
        try:
            async with self.get_connection() as conn:
                if params:
                    result = await conn.fetchval(query, *params)
                else:
                    result = await conn.fetchval(query)
                
                return str(result)
        except Exception as e:
            self.logger.error(f"Failed to execute insert: {e}")
            raise
    
    async def execute_update(self, query: str, params: Optional[Tuple] = None) -> int:
        """Execute an UPDATE query and return the number of affected rows."""
        try:
            async with self.get_connection() as conn:
                if params:
                    result = await conn.execute(query, *params)
                else:
                    result = await conn.execute(query)
                
                return int(result.split()[-1])
        except Exception as e:
            self.logger.error(f"Failed to execute update: {e}")
            raise
    
    # Sales Analytics Queries
    async def get_sales_transactions(
        self, 
        start_date: date, 
        end_date: date,
        customer_id: Optional[str] = None,
        product_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get sales transactions for the specified period."""
        query = """
            SELECT 
                id, customer_id, product_id, amount, quantity,
                transaction_date, status, payment_method, currency,
                metadata, created_at, updated_at
            FROM sales_transactions 
            WHERE transaction_date BETWEEN $1 AND $2
        """
        params = [start_date, end_date]
        
        if customer_id:
            query += " AND customer_id = $3"
            params.append(customer_id)
        elif product_id:
            query += " AND product_id = $3"
            params.append(product_id)
        
        query += " ORDER BY transaction_date DESC"
        
        return await self.execute_query(query, tuple(params))
    
    async def get_revenue_metrics(
        self, 
        start_date: date, 
        end_date: date
    ) -> List[Dict[str, Any]]:
        """Get revenue metrics for the specified period."""
        query = """
            SELECT 
                id, date, total_revenue, gross_profit, net_profit,
                currency, created_at, updated_at
            FROM revenue_metrics 
            WHERE date BETWEEN $1 AND $2
            ORDER BY date DESC
        """
        return await self.execute_query(query, (start_date, end_date))
    
    async def get_customer_analytics(
        self, 
        customer_id: Optional[str] = None,
        segment: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get customer analytics data."""
        query = """
            SELECT 
                id, customer_id, total_orders, total_spent,
                average_order_value, last_order_date, customer_lifetime_value,
                customer_segment, acquisition_channel, created_at, updated_at
            FROM customer_analytics
        """
        params = []
        
        if customer_id:
            query += " WHERE customer_id = $1"
            params.append(customer_id)
        elif segment:
            query += " WHERE customer_segment = $1"
            params.append(segment)
        
        query += " ORDER BY customer_lifetime_value DESC"
        
        return await self.execute_query(query, tuple(params) if params else None)
    
    async def get_business_performance(
        self, 
        start_date: date, 
        end_date: date,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get business performance metrics."""
        query = """
            SELECT 
                id, date, metric_name, metric_value, metric_unit,
                category, created_at
            FROM business_performance 
            WHERE date BETWEEN $1 AND $2
        """
        params = [start_date, end_date]
        
        if category:
            query += " AND category = $3"
            params.append(category)
        
        query += " ORDER BY date DESC, metric_name"
        
        return await self.execute_query(query, tuple(params))
    
    async def get_roi_analysis(
        self, 
        start_date: date, 
        end_date: date,
        campaign_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get ROI analysis data."""
        query = """
            SELECT 
                id, campaign_id, campaign_name, investment_amount,
                return_amount, roi_percentage, period_start, period_end,
                created_at, updated_at
            FROM roi_analysis 
            WHERE period_start >= $1 AND period_end <= $2
        """
        params = [start_date, end_date]
        
        if campaign_id:
            query += " AND campaign_id = $3"
            params.append(campaign_id)
        
        query += " ORDER BY roi_percentage DESC"
        
        return await self.execute_query(query, tuple(params))
    
    async def get_market_analysis(
        self, 
        start_date: date, 
        end_date: date,
        market_segment: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get market analysis data."""
        query = """
            SELECT 
                id, analysis_date, market_segment, market_size,
                market_share, growth_rate, competition_level,
                analysis_data, created_at
            FROM market_analysis 
            WHERE analysis_date BETWEEN $1 AND $2
        """
        params = [start_date, end_date]
        
        if market_segment:
            query += " AND market_segment = $3"
            params.append(market_segment)
        
        query += " ORDER BY analysis_date DESC"
        
        return await self.execute_query(query, tuple(params))
    
    async def get_business_reports(
        self, 
        report_type: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """Get business reports."""
        query = """
            SELECT 
                id, report_name, report_type, report_data,
                generated_at, generated_by, report_period_start,
                report_period_end, status
            FROM business_reports
            WHERE status = 'active'
        """
        params = []
        
        if report_type:
            query += " AND report_type = $" + str(len(params) + 1)
            params.append(report_type)
        
        if start_date:
            query += " AND report_period_start >= $" + str(len(params) + 1)
            params.append(start_date)
        
        if end_date:
            query += " AND report_period_end <= $" + str(len(params) + 1)
            params.append(end_date)
        
        query += " ORDER BY generated_at DESC"
        
        return await self.execute_query(query, tuple(params) if params else None)


class ClickHouseManager:
    """ClickHouse database manager for analytics data."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize ClickHouse manager."""
        self.config = config
        self.client: Optional[clickhouse_connect.get_client] = None
        self.logger = logging.getLogger(__name__)
    
    async def connect(self):
        """Connect to ClickHouse database."""
        try:
            self.client = clickhouse_connect.get_client(
                host=self.config.clickhouse_host,
                port=self.config.clickhouse_port,
                database=self.config.clickhouse_db,
                username=self.config.clickhouse_user,
                password=self.config.clickhouse_password,
                settings={'max_execution_time': 60}
            )
            self.logger.info("Connected to ClickHouse database")
        except Exception as e:
            self.logger.error(f"Failed to connect to ClickHouse: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from ClickHouse database."""
        if self.client:
            self.client.close()
            self.logger.info("Disconnected from ClickHouse database")
    
    async def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Execute a query and return results."""
        try:
            if not self.client:
                await self.connect()
            
            if params:
                result = self.client.query(query, parameters=params)
            else:
                result = self.client.query(query)
            
            return [dict(row) for row in result.result_rows]
        except Exception as e:
            self.logger.error(f"Failed to execute ClickHouse query: {e}")
            raise
    
    async def insert_data(self, table: str, data: List[Dict[str, Any]]):
        """Insert data into ClickHouse table."""
        try:
            if not self.client:
                await self.connect()
            
            self.client.insert(table, data)
            self.logger.info(f"Inserted {len(data)} rows into {table}")
        except Exception as e:
            self.logger.error(f"Failed to insert data into {table}: {e}")
            raise
    
    # Analytics Queries
    async def get_sales_analytics_events(
        self, 
        start_date: date, 
        end_date: date,
        event_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get sales analytics events."""
        query = """
            SELECT 
                event_date, event_time, customer_id, product_id,
                event_type, revenue, quantity, country, device_type,
                campaign_id, session_id, user_agent, ip_address,
                referrer, utm_source, utm_medium, utm_campaign
            FROM sales_analytics_events 
            WHERE event_date BETWEEN %(start_date)s AND %(end_date)s
        """
        params = {"start_date": start_date, "end_date": end_date}
        
        if event_type:
            query += " AND event_type = %(event_type)s"
            params["event_type"] = event_type
        
        query += " ORDER BY event_time DESC"
        
        return await self.execute_query(query, params)
    
    async def get_revenue_trends(
        self, 
        start_date: date, 
        end_date: date
    ) -> List[Dict[str, Any]]:
        """Get revenue trends data."""
        query = """
            SELECT 
                date, total_revenue, daily_orders, average_order_value,
                conversion_rate, customer_acquisition_cost,
                customer_lifetime_value, gross_margin, net_margin,
                refund_rate, chargeback_rate
            FROM revenue_trends 
            WHERE date BETWEEN %(start_date)s AND %(end_date)s
            ORDER BY date DESC
        """
        return await self.execute_query(query, {"start_date": start_date, "end_date": end_date})
    
    async def get_customer_behavior_analytics(
        self, 
        start_date: date, 
        end_date: date,
        customer_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get customer behavior analytics."""
        query = """
            SELECT 
                customer_id, analysis_date, session_count, page_views,
                time_on_site, bounce_rate, conversion_rate,
                cart_abandonment_rate, return_visitor_rate,
                device_preference, browser_preference, os_preference,
                country, city, timezone
            FROM customer_behavior_analytics 
            WHERE analysis_date BETWEEN %(start_date)s AND %(end_date)s
        """
        params = {"start_date": start_date, "end_date": end_date}
        
        if customer_id:
            query += " AND customer_id = %(customer_id)s"
            params["customer_id"] = customer_id
        
        query += " ORDER BY analysis_date DESC, customer_id"
        
        return await self.execute_query(query, params)
    
    async def get_product_performance_analytics(
        self, 
        start_date: date, 
        end_date: date,
        product_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get product performance analytics."""
        query = """
            SELECT 
                product_id, analysis_date, views, clicks, purchases,
                revenue, conversion_rate, average_rating, review_count,
                return_rate, profit_margin, inventory_turnover
            FROM product_performance_analytics 
            WHERE analysis_date BETWEEN %(start_date)s AND %(end_date)s
        """
        params = {"start_date": start_date, "end_date": end_date}
        
        if product_id:
            query += " AND product_id = %(product_id)s"
            params["product_id"] = product_id
        
        query += " ORDER BY analysis_date DESC, revenue DESC"
        
        return await self.execute_query(query, params)
    
    async def get_business_kpi_metrics(
        self, 
        start_date: date, 
        end_date: date,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get business KPI metrics."""
        query = """
            SELECT 
                metric_date, metric_name, metric_value, metric_unit,
                category, subcategory, dimension, dimension_value
            FROM business_kpi_metrics 
            WHERE metric_date BETWEEN %(start_date)s AND %(end_date)s
        """
        params = {"start_date": start_date, "end_date": end_date}
        
        if category:
            query += " AND category = %(category)s"
            params["category"] = category
        
        query += " ORDER BY metric_date DESC, metric_name"
        
        return await self.execute_query(query, params)
    
    async def get_roi_campaign_analytics(
        self, 
        start_date: date, 
        end_date: date,
        campaign_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get ROI campaign analytics."""
        query = """
            SELECT 
                campaign_id, analysis_date, campaign_name,
                investment_amount, return_amount, roi_percentage,
                cost_per_acquisition, cost_per_click, click_through_rate,
                conversion_rate, revenue_per_visitor
            FROM roi_campaign_analytics 
            WHERE analysis_date BETWEEN %(start_date)s AND %(end_date)s
        """
        params = {"start_date": start_date, "end_date": end_date}
        
        if campaign_id:
            query += " AND campaign_id = %(campaign_id)s"
            params["campaign_id"] = campaign_id
        
        query += " ORDER BY roi_percentage DESC"
        
        return await self.execute_query(query, params)
    
    async def get_financial_performance(
        self, 
        start_date: date, 
        end_date: date
    ) -> List[Dict[str, Any]]:
        """Get financial performance data."""
        query = """
            SELECT 
                analysis_date, total_revenue, gross_profit, net_profit,
                operating_expenses, marketing_spend, operational_costs,
                ebitda, cash_flow, working_capital, debt_to_equity,
                return_on_investment, return_on_equity
            FROM financial_performance 
            WHERE analysis_date BETWEEN %(start_date)s AND %(end_date)s
            ORDER BY analysis_date DESC
        """
        return await self.execute_query(query, {"start_date": start_date, "end_date": end_date})
    
    async def get_customer_segmentation(
        self, 
        start_date: date, 
        end_date: date,
        segment: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get customer segmentation data."""
        query = """
            SELECT 
                customer_id, analysis_date, segment, segment_score,
                recency_score, frequency_score, monetary_score,
                predicted_lifetime_value, churn_probability,
                next_purchase_probability, recommended_products
            FROM customer_segmentation 
            WHERE analysis_date BETWEEN %(start_date)s AND %(end_date)s
        """
        params = {"start_date": start_date, "end_date": end_date}
        
        if segment:
            query += " AND segment = %(segment)s"
            params["segment"] = segment
        
        query += " ORDER BY segment_score DESC"
        
        return await self.execute_query(query, params)


class RedisManager:
    """Redis manager for caching and real-time data."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize Redis manager."""
        self.config = config
        self.redis: Optional[redis.Redis] = None
        self.logger = logging.getLogger(__name__)
    
    async def connect(self):
        """Connect to Redis."""
        try:
            self.redis = redis.Redis(
                host=self.config.redis_host,
                port=self.config.redis_port,
                password=self.config.redis_password,
                db=self.config.redis_db,
                decode_responses=True,
                max_connections=self.config.redis_pool_size
            )
            await self.redis.ping()
            self.logger.info("Connected to Redis")
        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
            self.logger.info("Disconnected from Redis")
    
    async def get(self, key: str) -> Optional[str]:
        """Get value from Redis."""
        try:
            if not self.redis:
                await self.connect()
            return await self.redis.get(key)
        except Exception as e:
            self.logger.error(f"Failed to get key {key}: {e}")
            return None
    
    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> bool:
        """Set value in Redis."""
        try:
            if not self.redis:
                await self.connect()
            await self.redis.set(key, value, ex=ttl)
            return True
        except Exception as e:
            self.logger.error(f"Failed to set key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from Redis."""
        try:
            if not self.redis:
                await self.connect()
            await self.redis.delete(key)
            return True
        except Exception as e:
            self.logger.error(f"Failed to delete key {key}: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis."""
        try:
            if not self.redis:
                await self.connect()
            return await self.redis.exists(key)
        except Exception as e:
            self.logger.error(f"Failed to check key {key}: {e}")
            return False


class DatabaseManager:
    """Unified database manager for all data sources."""
    
    def __init__(self, config: DatabaseConfig):
        """Initialize database manager."""
        self.config = config
        self.postgres = PostgreSQLManager(config)
        self.clickhouse = ClickHouseManager(config)
        self.redis = RedisManager(config)
        self.logger = logging.getLogger(__name__)
    
    async def connect_all(self):
        """Connect to all databases."""
        try:
            await asyncio.gather(
                self.postgres.connect(),
                self.clickhouse.connect(),
                self.redis.connect()
            )
            self.logger.info("Connected to all databases")
        except Exception as e:
            self.logger.error(f"Failed to connect to databases: {e}")
            raise
    
    async def disconnect_all(self):
        """Disconnect from all databases."""
        try:
            await asyncio.gather(
                self.postgres.disconnect(),
                self.clickhouse.disconnect(),
                self.redis.disconnect()
            )
            self.logger.info("Disconnected from all databases")
        except Exception as e:
            self.logger.error(f"Failed to disconnect from databases: {e}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of all database connections."""
        health = {
            "postgres": {"status": "unknown", "response_time_ms": None},
            "clickhouse": {"status": "unknown", "response_time_ms": None},
            "redis": {"status": "unknown", "response_time_ms": None}
        }
        
        # Check PostgreSQL
        try:
            start_time = datetime.utcnow()
            await self.postgres.execute_query("SELECT 1")
            health["postgres"]["status"] = "healthy"
            health["postgres"]["response_time_ms"] = (datetime.utcnow() - start_time).total_seconds() * 1000
        except Exception as e:
            health["postgres"]["status"] = "unhealthy"
            health["postgres"]["error"] = str(e)
        
        # Check ClickHouse
        try:
            start_time = datetime.utcnow()
            await self.clickhouse.execute_query("SELECT 1")
            health["clickhouse"]["status"] = "healthy"
            health["clickhouse"]["response_time_ms"] = (datetime.utcnow() - start_time).total_seconds() * 1000
        except Exception as e:
            health["clickhouse"]["status"] = "unhealthy"
            health["clickhouse"]["error"] = str(e)
        
        # Check Redis
        try:
            start_time = datetime.utcnow()
            await self.redis.get("health_check")
            health["redis"]["status"] = "healthy"
            health["redis"]["response_time_ms"] = (datetime.utcnow() - start_time).total_seconds() * 1000
        except Exception as e:
            health["redis"]["status"] = "unhealthy"
            health["redis"]["error"] = str(e)
        
        return health
