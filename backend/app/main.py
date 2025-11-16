from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status # type: ignore
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles # type: ignore
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from .config import settings
from .utils.paths import ROOT, UPLOADS, OUTPUTS  # ensure storage dirs exist on import
from .routers.enhance import router as enhance_router
from .routers.billing import router as billing_router
from .routers.cleanup import router as cleanup_router
from .routers.metrics import router as metrics_router
from .models.realesrgan_model import load_model
from .exceptions import ImageEnhancerException
from .utils.logger import logger
from .middleware.rate_limit import setup_rate_limiting

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting application", extra={"extra_fields": {"environment": settings.ENVIRONMENT}})
    
    # Warm up default model (x4)
    try:
        logger.info("Loading default model (scale=4)")
        load_model(scale=4)
        logger.info("Model loaded successfully")
    except Exception as e:
        logger.warning(f"Model preload failed: {e}", exc_info=True)
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")

app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan,
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
)

# Setup rate limiting
setup_rate_limiting(app)

# CORS middleware with environment-based configuration
cors_origins = settings.CORS_ORIGINS
if settings.ENVIRONMENT == "production" and "*" in cors_origins:
    logger.warning("CORS is set to allow all origins in production! This is a security risk.")
    cors_origins = []  # Force explicit configuration in production

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Exception handlers
@app.exception_handler(ImageEnhancerException)
async def image_enhancer_exception_handler(request: Request, exc: ImageEnhancerException):
    """Handle custom image enhancer exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "error_code": exc.error_code,
            "status_code": exc.status_code,
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation error",
            "error_code": "VALIDATION_ERROR",
            "details": exc.errors(),
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "error_code": "INTERNAL_ERROR",
        }
    )

# API routers
app.include_router(enhance_router)
app.include_router(billing_router)
app.include_router(cleanup_router)
app.include_router(metrics_router)

# Static file serving for uploaded / output images
app.mount("/files", StaticFiles(directory=settings.STORAGE_ROOT), name="files")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "ok": True,
        "name": settings.APP_NAME,
        "api": settings.API_PREFIX,
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for load balancers."""
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint - verifies service is ready to accept traffic."""
    try:
        # Check if model is loaded
        from .models.realesrgan_model import get_model
        get_model(scale=4)
        return {
            "status": "ready",
            "service": settings.APP_NAME,
            "checks": {
                "model": "loaded",
                "storage": "available",
            }
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "service": settings.APP_NAME,
                "error": str(e),
            }
        )