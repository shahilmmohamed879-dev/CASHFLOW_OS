"""
CASHFLOW OS - Database Session Management

Provides a sessionmaker and a FastAPI dependency (get_db) for
per-request SQLAlchemy sessions. Tables are never created here —
schema changes go exclusively through Alembic migrations (rule 10).
"""

from typing import Iterator

from sqlalchemy.orm import Session, sessionmaker

from app.database.connection import engine

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Iterator[Session]:
    """
    FastAPI dependency that yields a database session and guarantees
    it is closed after the request completes, even on error.

    Usage in a route:
        def endpoint(db: Session = Depends(get_db)): ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()