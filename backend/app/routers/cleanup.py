"""File cleanup endpoint (admin/maintenance)."""

from fastapi import APIRouter, HTTPException, Query
from ..utils.cleanup import cleanup_old_files
from ..config import settings
from ..utils.logger import logger

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/cleanup")
async def cleanup_files(
    age_hours: int = Query(
        None,
        ge=0,
        description="Age in hours. If not provided, uses FILE_CLEANUP_AGE_HOURS setting"
    )
):
    """
    Clean up old uploaded and output files.
    
    Note: In production, this should be protected with authentication.
    """
    try:
        result = cleanup_old_files(age_hours)
        return {
            "success": True,
            "message": "Cleanup completed",
            **result
        }
    except Exception as e:
        logger.error(f"Cleanup failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")

