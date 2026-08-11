"""
CASHFLOW OS - SQLAlchemy Declarative Base

Defines the declarative base class that all ORM models
(app/models/*.py) inherit from. Kept separate from connection/session
setup so models can import Base without pulling in engine/session
machinery, avoiding circular imports.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Shared declarative base for all CASHFLOW OS ORM models.

    Uses SQLAlchemy 2.x's typed DeclarativeBase pattern. All models
    under app/models/ must inherit from this class so Alembic's
    autogenerate can discover them via Base.metadata.
    """
    pass