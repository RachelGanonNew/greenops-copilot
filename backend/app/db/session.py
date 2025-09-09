"""
Database session management for GreenOps Copilot.

This module provides utilities for managing database sessions in both synchronous
and asynchronous contexts.
"""
from contextlib import contextmanager, asynccontextmanager
from typing import Generator, AsyncGenerator, Optional

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, Session as SyncSession, scoped_session

from ..config import settings

# Synchronous database engine and session factory
sync_engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,  # Recycle connections after 1 hour
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

# Create a scoped session factory for thread-local sessions
SessionLocal = scoped_session(
    sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=sync_engine,
        expire_on_commit=False
    )
)

# Asynchronous database engine and session factory
async_engine = None
AsyncSessionLocal = None

if settings.ASYNC_DATABASE_URL:
    async_engine = create_async_engine(
        settings.ASYNC_DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=3600,  # Recycle connections after 1 hour
        echo=settings.DEBUG
    )
    
    AsyncSessionLocal = sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False
    )

@contextmanager
def get_db() -> Generator[SyncSession, None, None]:
    """
    Context manager for synchronous database sessions.
    
    Example:
        with get_db() as db:
            user = db.query(User).first()
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
        SessionLocal.remove()

@asynccontextmanager
async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Async context manager for database sessions.
    
    Example:
        async with get_async_db() as db:
            result = await db.execute(select(User))
            user = result.scalars().first()
    """
    if not AsyncSessionLocal:
        raise RuntimeError("Async database URL not configured")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# Dependency for FastAPI
def get_db_dependency() -> Generator[SyncSession, None, None]:
    """Dependency for FastAPI endpoints that need a database session."""
    with get_db() as db:
        yield db

# Async dependency for FastAPI
async def get_async_db_dependency() -> AsyncGenerator[AsyncSession, None]:
    """Async dependency for FastAPI endpoints that need an async database session."""
    if not AsyncSessionLocal:
        raise RuntimeError("Async database URL not configured")
    
    async with get_async_db() as db:
        yield db

def get_db_connection_string() -> str:
    """Get the database connection string with sensitive information redacted."""
    from urllib.parse import urlparse, urlunparse
    
    url = urlparse(settings.DATABASE_URL)
    
    # Redact password if present
    if url.password:
        netloc = f"{url.username}:*****@{url.hostname}"
        if url.port:
            netloc += f":{url.port}"
        
        return urlunparse((
            url.scheme,
            netloc,
            url.path,
            url.params,
            url.query,
            url.fragment
        ))
    
    return settings.DATABASE_URL

def init_db() -> None:
    ""
    Initialize the database by creating all tables.
    
    This should only be used for development and testing.
    For production, use migrations instead.
    ""
    from ..models import Base
    
    print("Creating database tables...")
    Base.metadata.create_all(bind=sync_engine)
    print("Database tables created successfully!")

async def async_init_db() -> None:
    ""
    Initialize the database asynchronously by creating all tables.
    
    This should only be used for development and testing.
    For production, use migrations instead.
    ""
    from ..models import Base
    
    if not async_engine:
        raise RuntimeError("Async database URL not configured")
    
    print("Creating database tables asynchronously...")
    
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("Database tables created successfully!")
