"""
CASHFLOW OS - Exception Handling

Defines the application's custom exception hierarchy and registers
FastAPI exception handlers that translate them into clean, consistent
JSON error responses. Internal stack traces are never exposed to
API clients.
"""

import logging
from typing import Any, Dict, Optional

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


# ----------------------------------------------------------------------
# Custom exception hierarchy
# ----------------------------------------------------------------------
class CashflowOSError(Exception):
    """
    Base class for all application-raised errors.

    Service-layer code should raise subclasses of this rather than
    generic Exception, so the API layer can translate them into
    predictable HTTP responses.
    """

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(self, message: str, *, details: Optional[Dict[str, Any]] = None) -> None:
        self.message = message
        self.details = details or {}
        super().__init__(message)


class NotFoundError(CashflowOSError):
    """Raised when a requested resource does not exist."""

    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"


class ValidationError(CashflowOSError):
    """Raised when input fails domain-level validation (beyond schema validation)."""

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "validation_error"


class ConflictError(CashflowOSError):
    """Raised when an operation conflicts with existing state (e.g. duplicates)."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"


class UnauthorizedError(CashflowOSError):
    """Raised when authentication is missing or invalid."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"


class ForbiddenError(CashflowOSError):
    """Raised when an authenticated principal lacks permission for an action."""

    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"


class BadRequestError(CashflowOSError):
    """Raised for malformed or semantically invalid requests."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "bad_request"


class ServiceUnavailableError(CashflowOSError):
    """Raised when a required upstream/internal dependency is unavailable."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "service_unavailable"


# ----------------------------------------------------------------------
# Response builder
# ----------------------------------------------------------------------
def _error_response(
    *,
    status_code: int,
    error_code: str,
    message: str,
    details: Optional[Dict[str, Any]] = None,
) -> JSONResponse:
    payload: Dict[str, Any] = {
        "error": {
            "code": error_code,
            "message": message,
        }
    }
    if details:
        payload["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=payload)


# ----------------------------------------------------------------------
# Handlers
# ----------------------------------------------------------------------
async def cashflow_os_error_handler(request: Request, exc: CashflowOSError) -> JSONResponse:
    """Handle all application-raised CashflowOSError subclasses."""
    if exc.status_code >= 500:
        logger.error(
            "Unhandled application error on %s %s: %s",
            request.method,
            request.url.path,
            exc.message,
            exc_info=exc,
        )
    else:
        logger.warning(
            "%s on %s %s: %s",
            exc.error_code,
            request.method,
            request.url.path,
            exc.message,
        )
    return _error_response(
        status_code=exc.status_code,
        error_code=exc.error_code,
        message=exc.message,
        details=exc.details,
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Handle standard Starlette/FastAPI HTTPException instances."""
    return _error_response(
        status_code=exc.status_code,
        error_code="http_error",
        message=str(exc.detail),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic/FastAPI request validation errors (422)."""
    return _error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        error_code="request_validation_error",
        message="One or more fields failed validation.",
        details={"errors": exc.errors()},
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Catch-all handler for any exception not otherwise handled.

    Logs the full exception server-side but returns only a generic
    message to the client — internal details are never leaked.
    """
    logger.error(
        "Unhandled exception on %s %s",
        request.method,
        request.url.path,
        exc_info=exc,
    )
    return _error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code="internal_error",
        message="An unexpected error occurred.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers on the given FastAPI app instance.

    Called once during application startup (see app.main.create_application).
    """
    app.add_exception_handler(CashflowOSError, cashflow_os_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)