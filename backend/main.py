from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy.exc import SQLAlchemyError

from app.api.api_v1.api import api_router
from app.core.config import settings
from app.core.logger import log, log_error

# Initialize Rate Limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Apply Rate Limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Parse CORS origins from environment setting
origins = [origin.strip() for origin in settings.BACKEND_CORS_ORIGINS.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

# Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    # Basic CSP - restrict inline scripts but allow styles and React
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; connect-src 'self' http://localhost:8000 http://127.0.0.1:8000 ws://localhost:5173 ws://127.0.0.1:5173 http://localhost:5173 http://127.0.0.1:5173"
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    log_error("VALIDATION_ERROR", str(exc.errors()), exc_info=False)
    return JSONResponse(
        status_code=400,
        content={"status": "error", "message": "Invalid input data provided.", "details": exc.errors()},
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    log_error("DATABASE_ERROR", str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "A database error occurred. The transaction has been rolled back."},
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log_error("UNEXPECTED_SERVER_ERROR", str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "An internal error occurred. Our team has been notified."},
    )

@app.on_event("startup")
async def startup_event():
    log.info("Application starting up...", extra={"event_type": "STARTUP"})
    if settings.SCHEDULER_AUTO_START:
        from app.agent.scheduler import default_scheduler
        default_scheduler.start_background_worker(poll_interval_seconds=settings.SCHEDULER_POLL_INTERVAL_SECONDS)
        log.info("24/7 Background Scheduler worker started.", extra={"event_type": "SCHEDULER_START"})

@app.on_event("shutdown")
async def shutdown_event():
    log.info("Application shutting down...", extra={"event_type": "SHUTDOWN"})
    try:
        from app.agent.scheduler import default_scheduler
        default_scheduler.stop_background_worker()
    except Exception as e:
        log.warning(f"Error stopping background scheduler worker: {e}")

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
@limiter.limit("5/minute")
def root(request: Request):
    return {"message": "Welcome to the GovSchemes API"}
