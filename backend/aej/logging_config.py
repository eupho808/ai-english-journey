"""Structured logging configuration."""

import logging
import sys
from typing import Any

import structlog
from starlette.requests import Request

from aej.config import settings


def configure_logging() -> None:
    """Configure structured logging for the application."""
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.ExtraAdder(),
    ]

    if settings.is_development or settings.is_testing:
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(),
        ]
    else:
        processors = shared_processors + [
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(),
        ]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level),
    )


def get_request_logger(request: Request) -> structlog.stdlib.BoundLogger:
    """Create logger bound with request context."""
    request_id = getattr(request.state, "request_id", "unknown")
    return structlog.get_logger().bind(request_id=request_id)


def bind_request_context(**kwargs: Any) -> None:
    """Bind context variables to the current structlog context."""
    structlog.contextvars.bind_contextvars(**kwargs)
