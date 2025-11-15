"""File cleanup utility for removing old uploads and outputs."""

import time
from pathlib import Path
from datetime import datetime, timedelta
from ..config import settings
from ..utils.paths import UPLOADS, OUTPUTS
from ..utils.logger import logger


def cleanup_old_files(age_hours: int | None = None) -> dict[str, int]:
    """
    Remove files older than specified age.
    
    Args:
        age_hours: Age in hours. If None, uses settings.FILE_CLEANUP_AGE_HOURS
    
    Returns:
        Dictionary with counts of deleted files
    """
    if age_hours is None:
        age_hours = settings.FILE_CLEANUP_AGE_HOURS
    
    if age_hours <= 0:
        return {"uploads_deleted": 0, "outputs_deleted": 0}
    
    cutoff_time = time.time() - (age_hours * 3600)
    deleted_uploads = 0
    deleted_outputs = 0
    
    # Clean up uploads
    if UPLOADS.exists():
        for file_path in UPLOADS.iterdir():
            if file_path.is_file():
                try:
                    file_mtime = file_path.stat().st_mtime
                    if file_mtime < cutoff_time:
                        file_path.unlink()
                        deleted_uploads += 1
                except Exception as e:
                    logger.warning(f"Failed to delete {file_path}: {e}")
    
    # Clean up outputs
    if OUTPUTS.exists():
        for file_path in OUTPUTS.iterdir():
            if file_path.is_file():
                try:
                    file_mtime = file_path.stat().st_mtime
                    if file_mtime < cutoff_time:
                        file_path.unlink()
                        deleted_outputs += 1
                except Exception as e:
                    logger.warning(f"Failed to delete {file_path}: {e}")
    
    if deleted_uploads > 0 or deleted_outputs > 0:
        logger.info(
            f"Cleaned up {deleted_uploads} upload files and {deleted_outputs} output files older than {age_hours} hours"
        )
    
    return {
        "uploads_deleted": deleted_uploads,
        "outputs_deleted": deleted_outputs,
        "age_hours": age_hours,
    }

