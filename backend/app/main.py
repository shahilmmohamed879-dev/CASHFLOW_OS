"""
CASHFLOW OS - Application Entrypoint

Initializes the FastAPI application, wires up configuration,
logging, middleware, exception handlers, and the versioned API router.
"""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.exceptions import register_exception_handlers
from app.core.middleware import register_middleware
from app.api.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan handler.

    Runs startup logic before the app begins serving requests,
    and shutdown/cleanup logic after the app stops serving requests.

    No database tables are created here — schema management is
    handled exclusively through Alembic migrations.
    """
    setup_logging()
    yield


def create_application() -> FastAPI:
    """
    Application factory for CASHFLOW OS.
    """
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="CASHFLOW OS - Intelligent SME Cash-Flow Operating System",
        openapi_url=(
            f"{settings.API_V1_PREFIX}/openapi.json"
            if settings.ENABLE_DOCS
            else None
        ),
        docs_url=(
            f"{settings.API_V1_PREFIX}/docs"
            if settings.ENABLE_DOCS
            else None
        ),
        redoc_url=(
            f"{settings.API_V1_PREFIX}/redoc"
            if settings.ENABLE_DOCS
            else None
        ),
        lifespan=lifespan,
    )

    register_middleware(app)
    register_exception_handlers(app)

    app.include_router(
        api_router,
        prefix=settings.API_V1_PREFIX,
    )

    return app


app = create_application()