"""SQLAlchemy database engine, session management, and dependencies."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

Base = declarative_base()


def create_db_engine(db_uri: str | None = None):
    """Build a SQLAlchemy engine with safe connection pooling."""
    settings = get_settings()
    target_uri = db_uri or settings.sqlalchemy_database_uri

    if target_uri.startswith("sqlite"):
        return create_engine(
            target_uri,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

    # PostgreSQL configuration with conservative connection pool
    return create_engine(
        target_uri,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        pool_timeout=settings.DB_POOL_TIMEOUT,
        pool_recycle=settings.DB_POOL_RECYCLE,
        pool_pre_ping=True,  # Proactively test connection liveness
    )


# Primary application engine and session factory
engine = create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency to yield a database session with guaranteed closure."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
