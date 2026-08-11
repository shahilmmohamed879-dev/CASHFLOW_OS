"""
CASHFLOW OS - Database Engine

Creates the SQLAlchemy engine used across the application. A single
engine instance is created at import time and reused; sessions are
created per-request in app/database/session.py.
"""

from sqlalchemy import Engine, create_engine

from app.core.config import settings
from app.database.base import Base  # noqa: F401  (ensures model metadata is discoverable)

engine: Engine = create_engine(
    str(settings.DATABASE_URL),
    echo=settings.DATABASE_ECHO,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
)