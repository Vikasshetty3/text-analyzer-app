import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import engine
from app.core.rate_limit import limiter, rate_limit_exceeded_handler
from app.routers import auth, submissions

logger = logging.getLogger(__name__)
settings = get_settings()

OPENAPI_TAGS = [
    {
        "name": "Authentication",
        "description": "User signup, login, logout (token revocation), and session inspection.",
    },
    {
        "name": "Submissions",
        "description": "Submit 10 texts (150-250 words each) for Gemini analysis and browse paginated history.",
    },
    {
        "name": "System",
        "description": "API and database health checks.",
    },
]

app = FastAPI(
    title=settings.app_name,
    description=(
        "Full-stack Text Analyzer API powered by FastAPI, PostgreSQL, JWT authentication, "
        "and Google Gemini (`gemini-1.5-flash`)."
    ),
    version="1.0.0",
    openapi_tags=OPENAPI_TAGS,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    swagger_ui_parameters={"persistAuthorization": True},
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return consistent JSON on Pydantic/FastAPI validation errors."""
    errors = []
    for err in exc.errors():
        loc = " -> ".join(str(part) for part in err.get("loc", []))
        errors.append({"field": loc, "message": err.get("msg", "Invalid value")})
    return JSONResponse(
        status_code=422,
        content={"detail": "Validation failed", "errors": errors},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    """Catch unexpected server errors cleanly without leaking internal stack traces."""
    logger.exception("Unhandled server exception: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected internal error occurred."},
    )


@app.get("/health", tags=["System"], summary="Health check")
def health_check() -> dict[str, str]:
    """Verify API and database connectivity."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        return {"status": "degraded", "database": "disconnected"}


app.include_router(auth.router)
app.include_router(submissions.router)
