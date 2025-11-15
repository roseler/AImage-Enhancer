"""Metrics and monitoring endpoints."""

from fastapi import APIRouter
from pathlib import Path
from ..config import settings
from ..utils.paths import UPLOADS, OUTPUTS
from ..utils.logger import logger

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("/stats")
async def get_stats():
    """
    Get basic statistics about the service.
    
    Note: In production, this should be protected with authentication
    or only exposed to monitoring systems.
    """
    try:
        # Count files in storage
        upload_count = len(list(UPLOADS.glob("*"))) if UPLOADS.exists() else 0
        output_count = len(list(OUTPUTS.glob("*"))) if OUTPUTS.exists() else 0
        
        # Calculate storage sizes
        upload_size = sum(f.stat().st_size for f in UPLOADS.glob("*") if f.is_file()) if UPLOADS.exists() else 0
        output_size = sum(f.stat().st_size for f in OUTPUTS.glob("*") if f.is_file()) if OUTPUTS.exists() else 0
        
        return {
            "storage": {
                "uploads": {
                    "count": upload_count,
                    "size_bytes": upload_size,
                    "size_mb": round(upload_size / (1024 * 1024), 2),
                },
                "outputs": {
                    "count": output_count,
                    "size_bytes": output_size,
                    "size_mb": round(output_size / (1024 * 1024), 2),
                },
                "total_size_mb": round((upload_size + output_size) / (1024 * 1024), 2),
            },
            "settings": {
                "max_upload_size_mb": round(settings.MAX_UPLOAD_SIZE / (1024 * 1024), 2),
                "max_image_dimension": settings.MAX_IMAGE_DIMENSION,
                "rate_limit_enabled": settings.RATE_LIMIT_ENABLED,
                "rate_limit_per_minute": settings.RATE_LIMIT_PER_MINUTE,
                "file_cleanup_age_hours": settings.FILE_CLEANUP_AGE_HOURS,
            },
            "environment": settings.ENVIRONMENT,
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}", exc_info=True)
        return {
            "error": "Failed to retrieve statistics",
            "detail": str(e),
        }


@router.get("/health/detailed")
async def detailed_health():
    """Detailed health check with component status."""
    health_status = {
        "status": "healthy",
        "service": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "checks": {},
    }
    
    # Check storage directories
    try:
        storage_ok = UPLOADS.exists() and OUTPUTS.exists()
        health_status["checks"]["storage"] = "ok" if storage_ok else "error"
    except Exception as e:
        health_status["checks"]["storage"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check model (basic check)
    try:
        from ..models.realesrgan_model import get_model
        get_model(scale=4)
        health_status["checks"]["model"] = "loaded"
    except Exception as e:
        health_status["checks"]["model"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    return health_status

