"""FastAPI application entrypoint for GovSchemes AI Agent backend."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.agent import router as agent_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging

setup_logging()
logger = get_logger("govschemes.app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context for startup and shutdown lifecycle management."""
    settings = get_settings()
    logger.info(
        "Starting %s v%s in [%s] environment",
        settings.APP_NAME,
        settings.APP_VERSION,
        settings.ENVIRONMENT,
    )
    logger.info("Configured database target: %s", settings.safe_database_uri)
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


def create_application() -> FastAPI:
    """Build and configure the FastAPI application instance."""
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Autonomous backend agent service for GovSchemes government schemes "
            "and loans platform. Safe, read-only Phase 1 foundation."
        ),
        lifespan=lifespan,
    )

    # CORS Middleware configured safely
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.ENVIRONMENT == "development" else [],
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    # Register Routers
    # Direct routes /health and /health/database as specified in Phase 1
    app.include_router(health_router)
    # Also mount under /api/v1 prefix for standard API versioning
    app.include_router(health_router, prefix="/api/v1")
    # Agent discovery and dry-run processing routes (Phase 2A)
    app.include_router(agent_router, prefix="/api/v1")

    return app


app = create_application()
