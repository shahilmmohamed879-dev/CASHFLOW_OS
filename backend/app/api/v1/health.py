"""
CASHFLOW OS - Health Check Route

Basic liveness endpoint. Does not check database or Redis
connectivity yet — that would require a DB-touching dependency,
which is out of scope for the API foundation phase.
"""

from fastapi import APIRouter, status
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str


@router.get(
    "",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness check",
)
async def health_check() -> HealthResponse:
    """
    Liveness probe.

    Returns 200 with basic service metadata if the application
    process is up and able to serve requests. Does not verify
    downstream dependencies (database, Redis).
    """
    return HealthResponse(
        status="ok",
        service=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
    )