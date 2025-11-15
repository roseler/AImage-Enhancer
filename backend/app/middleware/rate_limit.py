"""Rate limiting middleware using slowapi."""

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse
from ..config import settings
from ..utils.logger import logger

# Create limiter instance
limiter = Limiter(key_func=get_remote_address)

# Rate limit decorator
def rate_limit():
    """Rate limit decorator that respects settings."""
    if settings.RATE_LIMIT_ENABLED:
        return limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
    else:
        # No-op decorator when rate limiting is disabled
        def noop_decorator(func):
            return func
        return noop_decorator


def setup_rate_limiting(app):
    """Setup rate limiting middleware."""
    if settings.RATE_LIMIT_ENABLED:
        app.state.limiter = limiter
        app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
        logger.info(f"Rate limiting enabled: {settings.RATE_LIMIT_PER_MINUTE} requests per minute")
    else:
        logger.info("Rate limiting disabled")


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceeded errors."""
    logger.warning(
        f"Rate limit exceeded for {get_remote_address(request)}",
        extra={"extra_fields": {"client_ip": get_remote_address(request)}}
    )
    return JSONResponse(
        status_code=429,
        content={
            "error": "Rate limit exceeded",
            "error_code": "RATE_LIMIT_EXCEEDED",
            "detail": f"Maximum {settings.RATE_LIMIT_PER_MINUTE} requests per minute allowed",
        }
    )

