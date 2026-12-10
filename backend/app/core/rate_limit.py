from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.core.config import get_settings


def _rate_limit_key(request: Request) -> str:
    """Rate limit by authenticated Authorization bearer prefix/IP fallback."""
    auth_header = request.headers.get("Authorization")
    if auth_header:
        return f"auth:{auth_header[-24:]}"
    return get_remote_address(request)


settings = get_settings()
limiter = Limiter(key_func=_rate_limit_key, default_limits=[])


def rate_limit_exceeded_handler(_request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Return consistent JSON on 429 rate-limit responses."""
    return JSONResponse(
        status_code=429,
        content={"detail": f"Rate limit exceeded: {exc.detail}. Please slow down and try again."},
    )
