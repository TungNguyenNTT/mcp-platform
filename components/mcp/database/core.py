import logging
from typing import Optional, Dict, Any
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from pydantic import BaseModel

logger = logging.getLogger(__name__)

DATABASE_URL = "sqlite:///./sql_app.db"
DATABASE_ARGS = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=DATABASE_ARGS)

Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class DatabaseConfig(BaseModel):
    """Database configuration model."""
    url: str = DATABASE_URL
    args: Dict[str, Any] = DATABASE_ARGS
    pool_size: int = 5
    max_overflow: int = 10
    pool_timeout: int = 30
    pool_recycle: int = 3600


class DatabaseManager:
    """Database manager for handling database operations."""
    
    def __init__(self, config: Optional[DatabaseConfig] = None):
        """Initialize database manager."""
        self.config = config or DatabaseConfig()
        self.engine = create_engine(
            self.config.url,
            connect_args=self.config.args,
            pool_size=self.config.pool_size,
            max_overflow=self.config.max_overflow,
            pool_timeout=self.config.pool_timeout,
            pool_recycle=self.config.pool_recycle
        )
        self.Session = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    async def get_session(self):
        """Get database session."""
        return self.Session()
    
    async def close(self):
        """Close database connections."""
        self.engine.dispose()


async def init_database():
    """Initialize database connection."""
    try:
        # Test database connection
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        logger.info("✅ Database connection initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        raise
