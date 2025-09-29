"""
Market Intelligence Database Components

Database models and access layer for market intelligence data storage
using PostgreSQL for relational data and ClickHouse for analytics.
"""

import asyncio
import logging
from datetime import datetime, date
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import asyncpg
import clickhouse_connect
import structlog
from sqlalchemy import (
    Column, String, DateTime, Date, Numeric, Integer, Text, JSON,
    create_engine, select, insert, update, delete, func
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import text

from .models import MarketTrend, Competitor, MarketNiche, MarketSentiment

logger = structlog.get_logger(__name__)

# SQLAlchemy setup
Base = declarative_base()


class MarketTrendModel(Base):
    """PostgreSQL model for market trends."""
    
    __tablename__ = "market_trends"
    
    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=UUID)
    trend_name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    trend_type = Column(String(50), nullable=False)
    confidence_score = Column(Numeric(3, 2))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    trend_metadata = Column(JSON)


class CompetitorModel(Base):
    """PostgreSQL model for competitors."""
    
    __tablename__ = "competitors"
    
    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=UUID)
    name = Column(String(255), nullable=False)
    domain = Column(String(255))
    industry = Column(String(100))
    market_share = Column(Numeric(5, 2))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    tracking_config = Column(JSON)


class MarketNicheModel(Base):
    """PostgreSQL model for market niches."""
    
    __tablename__ = "market_niches"
    
    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=UUID)
    niche_name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    market_size = Column(Numeric(15, 2))
    growth_rate = Column(Numeric(5, 2))
    competition_level = Column(String(20))
    opportunity_score = Column(Numeric(3, 2))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    niche_data = Column(JSON)


class MarketSentimentModel(Base):
    """PostgreSQL model for market sentiment."""
    
    __tablename__ = "market_sentiment"
    
    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=UUID)
    category = Column(String(100), nullable=False)
    sentiment_score = Column(Numeric(3, 2), nullable=False)
    sentiment_label = Column(String(20), nullable=False)
    mention_count = Column(Integer, nullable=False)
    positive_mentions = Column(Integer, nullable=False)
    negative_mentions = Column(Integer, nullable=False)
    neutral_mentions = Column(Integer, nullable=False)
    country = Column(String(10))
    date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class DatabaseConfig:
    """Database configuration."""
    
    def __init__(
        self,
        postgres_url: str = "postgresql://user:password@localhost:5432/market_intelligence",
        clickhouse_url: str = "clickhouse://localhost:9000",
        redis_url: str = "redis://localhost:6379",
        max_connections: int = 20,
        pool_timeout: int = 30
    ):
        self.postgres_url = postgres_url
        self.clickhouse_url = clickhouse_url
        self.redis_url = redis_url
        self.max_connections = max_connections
        self.pool_timeout = pool_timeout


class DatabaseManager:
    """Database manager for market intelligence data."""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.logger = logger.bind(component="database_manager")
        self.postgres_engine = None
        self.clickhouse_client = None
        self.session_factory = None
        
    async def initialize(self):
        """Initialize database connections."""
        try:
            # Initialize PostgreSQL
            self.postgres_engine = create_engine(
                self.config.postgres_url,
                pool_size=self.config.max_connections,
                max_overflow=0,
                pool_timeout=self.config.pool_timeout,
                echo=False
            )
            
            self.session_factory = sessionmaker(
                bind=self.postgres_engine,
                autocommit=False,
                autoflush=False
            )
            
            # Initialize ClickHouse
            self.clickhouse_client = clickhouse_connect.get_client(
                host='localhost',
                port=9000,
                database='market_intelligence'
            )
            
            # Create tables
            await self.create_tables()
            
            self.logger.info("Database connections initialized successfully")
            
        except Exception as e:
            self.logger.error("Failed to initialize database connections", error=str(e))
            raise
    
    async def create_tables(self):
        """Create database tables."""
        try:
            # Create PostgreSQL tables
            Base.metadata.create_all(bind=self.postgres_engine)
            
            # Create ClickHouse tables
            await self.create_clickhouse_tables()
            
            self.logger.info("Database tables created successfully")
            
        except Exception as e:
            self.logger.error("Failed to create database tables", error=str(e))
            raise
    
    async def create_clickhouse_tables(self):
        """Create ClickHouse analytics tables."""
        try:
            # Market trend analytics table
            self.clickhouse_client.command("""
                CREATE TABLE IF NOT EXISTS market_trend_analytics (
                    event_date Date,
                    event_time DateTime,
                    trend_id String,
                    trend_name String,
                    category String,
                    trend_strength Float32,
                    market_volume Decimal(15,2),
                    competitor_count UInt32,
                    country String,
                    region String
                ) ENGINE = MergeTree()
                PARTITION BY toYYYYMM(event_date)
                ORDER BY (event_date, event_time, trend_id)
            """)
            
            # Competitor tracking events table
            self.clickhouse_client.command("""
                CREATE TABLE IF NOT EXISTS competitor_tracking_events (
                    event_date Date,
                    event_time DateTime,
                    competitor_id String,
                    competitor_name String,
                    event_type String,
                    price_change Decimal(10,2),
                    product_count UInt32,
                    market_share Float32,
                    country String
                ) ENGINE = MergeTree()
                PARTITION BY toYYYYMM(event_date)
                ORDER BY (event_date, event_time, competitor_id)
            """)
            
            # Market sentiment analysis table
            self.clickhouse_client.command("""
                CREATE TABLE IF NOT EXISTS market_sentiment_analysis (
                    date Date,
                    category String,
                    sentiment_score Float32,
                    sentiment_label String,
                    mention_count UInt32,
                    positive_mentions UInt32,
                    negative_mentions UInt32,
                    neutral_mentions UInt32,
                    country String
                ) ENGINE = MergeTree()
                PARTITION BY toYYYYMM(date)
                ORDER BY (date, category, country)
            """)
            
            self.logger.info("ClickHouse tables created successfully")
            
        except Exception as e:
            self.logger.error("Failed to create ClickHouse tables", error=str(e))
            raise
    
    async def close(self):
        """Close database connections."""
        try:
            if self.postgres_engine:
                self.postgres_engine.dispose()
            if self.clickhouse_client:
                self.clickhouse_client.close()
            self.logger.info("Database connections closed")
        except Exception as e:
            self.logger.error("Failed to close database connections", error=str(e))


class MarketTrendDataAccess:
    """Data access layer for market trends."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="trend_data_access")
    
    async def create_trend(self, trend: MarketTrend) -> MarketTrend:
        """Create a new market trend."""
        try:
            with self.db_manager.session_factory() as session:
                trend_model = MarketTrendModel(
                    id=trend.id,
                    trend_name=trend.trend_name,
                    category=trend.category,
                    trend_type=trend.trend_type,
                    confidence_score=trend.confidence_score,
                    start_date=trend.start_date,
                    end_date=trend.end_date,
                    metadata=trend.metadata
                )
                session.add(trend_model)
                session.commit()
                session.refresh(trend_model)
                
                return MarketTrend.model_validate(trend_model)
                
        except Exception as e:
            self.logger.error("Failed to create trend", trend_id=str(trend.id), error=str(e))
            raise
    
    async def get_trends_by_category(self, category: str, limit: int = 100) -> List[MarketTrend]:
        """Get trends by category."""
        try:
            with self.db_manager.session_factory() as session:
                query = select(MarketTrendModel).where(
                    MarketTrendModel.category == category
                ).limit(limit)
                
                results = session.execute(query).scalars().all()
                return [MarketTrend.model_validate(trend) for trend in results]
                
        except Exception as e:
            self.logger.error("Failed to get trends by category", category=category, error=str(e))
            raise
    
    async def get_active_trends(self, limit: int = 100) -> List[MarketTrend]:
        """Get active trends (no end date)."""
        try:
            with self.db_manager.session_factory() as session:
                query = select(MarketTrendModel).where(
                    MarketTrendModel.end_date.is_(None)
                ).limit(limit)
                
                results = session.execute(query).scalars().all()
                return [MarketTrend.model_validate(trend) for trend in results]
                
        except Exception as e:
            self.logger.error("Failed to get active trends", error=str(e))
            raise


class CompetitorDataAccess:
    """Data access layer for competitors."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="competitor_data_access")
    
    async def create_competitor(self, competitor: Competitor) -> Competitor:
        """Create a new competitor."""
        try:
            with self.db_manager.session_factory() as session:
                competitor_model = CompetitorModel(
                    id=competitor.id,
                    name=competitor.name,
                    domain=competitor.domain,
                    industry=competitor.industry,
                    market_share=competitor.market_share,
                    tracking_config=competitor.tracking_config
                )
                session.add(competitor_model)
                session.commit()
                session.refresh(competitor_model)
                
                return Competitor.model_validate(competitor_model)
                
        except Exception as e:
            self.logger.error("Failed to create competitor", competitor_id=str(competitor.id), error=str(e))
            raise
    
    async def get_competitors_by_industry(self, industry: str, limit: int = 100) -> List[Competitor]:
        """Get competitors by industry."""
        try:
            with self.db_manager.session_factory() as session:
                query = select(CompetitorModel).where(
                    CompetitorModel.industry == industry
                ).limit(limit)
                
                results = session.execute(query).scalars().all()
                return [Competitor.model_validate(competitor) for competitor in results]
                
        except Exception as e:
            self.logger.error("Failed to get competitors by industry", industry=industry, error=str(e))
            raise


class MarketNicheDataAccess:
    """Data access layer for market niches."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="niche_data_access")
    
    async def create_niche(self, niche: MarketNiche) -> MarketNiche:
        """Create a new market niche."""
        try:
            with self.db_manager.session_factory() as session:
                niche_model = MarketNicheModel(
                    id=niche.id,
                    niche_name=niche.niche_name,
                    category=niche.category,
                    market_size=niche.market_size,
                    growth_rate=niche.growth_rate,
                    competition_level=niche.competition_level,
                    opportunity_score=niche.opportunity_score,
                    niche_data=niche.niche_data
                )
                session.add(niche_model)
                session.commit()
                session.refresh(niche_model)
                
                return MarketNiche.model_validate(niche_model)
                
        except Exception as e:
            self.logger.error("Failed to create niche", niche_id=str(niche.id), error=str(e))
            raise
    
    async def get_high_opportunity_niches(self, min_score: float = 0.7, limit: int = 100) -> List[MarketNiche]:
        """Get high opportunity niches."""
        try:
            with self.db_manager.session_factory() as session:
                query = select(MarketNicheModel).where(
                    MarketNicheModel.opportunity_score >= min_score
                ).order_by(MarketNicheModel.opportunity_score.desc()).limit(limit)
                
                results = session.execute(query).scalars().all()
                return [MarketNiche.model_validate(niche) for niche in results]
                
        except Exception as e:
            self.logger.error("Failed to get high opportunity niches", error=str(e))
            raise


class AnalyticsDataAccess:
    """Data access layer for ClickHouse analytics."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logger.bind(component="analytics_data_access")
    
    async def insert_trend_analytics(self, data: List[Dict[str, Any]]):
        """Insert trend analytics data into ClickHouse."""
        try:
            if not self.db_manager.clickhouse_client:
                raise Exception("ClickHouse client not initialized")
            
            self.db_manager.clickhouse_client.insert(
                'market_trend_analytics',
                data
            )
            
            self.logger.info("Trend analytics data inserted", record_count=len(data))
            
        except Exception as e:
            self.logger.error("Failed to insert trend analytics data", error=str(e))
            raise
    
    async def get_trend_analytics(
        self, 
        start_date: date, 
        end_date: date, 
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get trend analytics data from ClickHouse."""
        try:
            if not self.db_manager.clickhouse_client:
                raise Exception("ClickHouse client not initialized")
            
            query = """
                SELECT 
                    event_date,
                    trend_name,
                    category,
                    AVG(trend_strength) as avg_trend_strength,
                    SUM(market_volume) as total_market_volume,
                    COUNT(DISTINCT competitor_id) as competitor_count
                FROM market_trend_analytics
                WHERE event_date >= %(start_date)s AND event_date <= %(end_date)s
            """
            
            params = {"start_date": start_date, "end_date": end_date}
            
            if category:
                query += " AND category = %(category)s"
                params["category"] = category
            
            query += " GROUP BY event_date, trend_name, category ORDER BY event_date"
            
            result = self.db_manager.clickhouse_client.query(query, parameters=params)
            return result.result_rows
            
        except Exception as e:
            self.logger.error("Failed to get trend analytics", error=str(e))
            raise
