"""FastAPI application factory."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aej.api import health
from aej.config import get_settings
from aej.logging_config import configure_logging
from aej.middleware.error_handler import ErrorHandlerMiddleware
from aej.middleware.request_id import RequestIdMiddleware
from aej.modules.student_model.api.routers import router as student_model_router
from aej.modules.users.api.routers import router as auth_router

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    yield


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
        lifespan=lifespan,
    )

    app.add_middleware(RequestIdMiddleware)
    app.add_middleware(ErrorHandlerMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(student_model_router, prefix="/api/v1")

    return app


app = create_app()
