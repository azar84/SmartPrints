"""
Database management for SmartPrints services.

Provides database connection management, connection pooling,
and basic database operations for all services.
"""

import asyncio
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager

import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import text

from .config import get_settings
from .logging import get_logger

logger = get_logger(__name__)

Base = declarative_base()


class DatabaseManager:
    """Database connection manager with async support."""
    
    def __init__(self, database_url: str):
        """Initialize database manager."""
        self.database_url = database_url
        self.engine = None
        self.session_factory = None
        self._connected = False
        
    async def connect(self) -> None:
        """Connect to the database."""
        try:
            # Create async engine
            self.engine = create_async_engine(
                self.database_url,
                echo=False,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True
            )
            
            # Create session factory
            self.session_factory = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Test connection
            async with self.engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
            
            self._connected = True
            logger.info("Database connected successfully")
            
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Disconnect from the database."""
        if self.engine:
            await self.engine.dispose()
            self._connected = False
            logger.info("Database disconnected")
    
    @asynccontextmanager
    async def get_session(self):
        """Get database session context manager."""
        if not self._connected:
            raise RuntimeError("Database not connected")
        
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def execute(self, query: str, params: Optional[Dict[str, Any]] = None) -> None:
        """Execute a raw SQL query."""
        async with self.get_session() as session:
            await session.execute(text(query), params or {})
    
    async def fetch_one(self, query: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Fetch one row from a query."""
        async with self.get_session() as session:
            result = await session.execute(text(query), params or {})
            row = result.fetchone()
            if row:
                return dict(row._mapping)
            return None
    
    async def fetch_all(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Fetch all rows from a query."""
        async with self.get_session() as session:
            result = await session.execute(text(query), params or {})
            rows = result.fetchall()
            return [dict(row._mapping) for row in rows]
    
    async def health_check(self) -> bool:
        """Check database health."""
        try:
            result = await self.fetch_one("SELECT 1 as health")
            return result is not None and result.get("health") == 1
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


async def get_database() -> DatabaseManager:
    """Get database manager instance."""
    global _db_manager
    
    if not _db_manager:
        settings = get_settings()
        _db_manager = DatabaseManager(settings.database.url)
        await _db_manager.connect()
    
    return _db_manager


async def init_database() -> None:
    """Initialize database connection."""
    global _db_manager
    
    if not _db_manager:
        settings = get_settings()
        _db_manager = DatabaseManager(settings.database.url)
        await _db_manager.connect()


async def close_database() -> None:
    """Close database connection."""
    global _db_manager
    
    if _db_manager:
        await _db_manager.disconnect()
        _db_manager = None
