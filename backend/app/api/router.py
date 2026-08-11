"""
CASHFLOW OS - API Router Aggregator

Combines all versioned (v1) route modules into a single APIRouter.
main.py imports api_router and mounts it under settings.API_V1_PREFIX
("/api/v1"), so this file does NOT add that prefix itself — only
the sub-prefixes for each resource (e.g. "/health").
"""

from fastapi import APIRouter

from app.api.v1 import health

api_router = APIRouter()

# ----------------------------------------------------------------------
# v1 route registration
# ----------------------------------------------------------------------
api_router.include_router(health.router, prefix="/health", tags=["health"])