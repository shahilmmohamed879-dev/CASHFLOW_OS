"""
CASHFLOW OS - Logging Configuration

Configures application-wide logging. Supports plain-text or JSON
formatted logs depending on settings. Never logs sensitive values
(passwords, tokens, API keys, financial credentials) — callers are
responsible for keeping those out of log messages.
"""

import logging
import logging.config
import sys
from typing import Any, Dict

from app.core.config import settings

# Fields that must never appear in log output. Used by the redaction
# filter below as a defense-in-depth measure, not a substitute for
# callers being careful about what they log.
_SENSITIVE_KEYS = {
    "password",
    "token",
    "access_token",
    "refresh_token",
    "jwt",
    "secret",
    "api_key",
    "authorization",
}


class RedactSensitiveDataFilter(logging.Filter):
    """
    Logging filter that redacts known-sensitive keys from log record
    extra attributes before they are emitted.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        for key in list(record.__dict__.keys()):
            if key.lower() in _SENSITIVE_KEYS:
                record.__dict__[key] = "***REDACTED***"
        return True


def _build_logging_config() -> Dict[str, Any]:
    """Construct the dictConfig-compatible logging configuration."""
    formatter = "json" if settings.LOG_JSON else "standard"

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "filters": {
            "redact_sensitive_data": {
                "()": RedactSensitiveDataFilter,
            },
        },
        "formatters": {
            "standard": {
                "format": "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                "datefmt": "%Y-%m-%dT%H:%M:%S%z",
            },
            "json": {
                "format": (
                    '{"timestamp": "%(asctime)s", "level": "%(levelname)s", '
                    '"logger": "%(name)s", "message": "%(message)s"}'
                ),
                "datefmt": "%Y-%m-%dT%H:%M:%S%z",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": sys.stdout,
                "formatter": formatter,
                "filters": ["redact_sensitive_data"],
            },
        },
        "root": {
            "level": settings.LOG_LEVEL,
            "handlers": ["console"],
        },
        "loggers": {
            "uvicorn": {
                "level": settings.LOG_LEVEL,
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn.error": {
                "level": settings.LOG_LEVEL,
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn.access": {
                "level": settings.LOG_LEVEL,
                "handlers": ["console"],
                "propagate": False,
            },
            "sqlalchemy.engine": {
                "level": "WARNING",
                "handlers": ["console"],
                "propagate": False,
            },
        },
    }


def setup_logging() -> None:
    """
    Apply the application's logging configuration.

    Called once during application startup (see app.main.lifespan).
    """
    logging.config.dictConfig(_build_logging_config())
    logger = logging.getLogger(__name__)
    logger.info(
        "Logging configured (level=%s, json=%s, environment=%s)",
        settings.LOG_LEVEL,
        settings.LOG_JSON,
        settings.ENVIRONMENT,
    )