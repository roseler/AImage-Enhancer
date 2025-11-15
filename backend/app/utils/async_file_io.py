"""Async file I/O utilities using aiofiles."""

import aiofiles
from pathlib import Path
from typing import BinaryIO
from uuid import uuid4
from .paths import UPLOADS, OUTPUTS
from ..config import settings
from ..exceptions import FileTooLargeException, InvalidFileTypeException
from .image_io import validate_file_type, ALLOWED_EXT


async def save_upload_stream_async(stream: BinaryIO, original_name: str, max_size: int | None = None) -> tuple[str, Path]:
    """
    Asynchronously save uploaded file stream to disk with size validation.
    
    This is an async version of save_upload_stream_to_disk for better performance
    with concurrent requests.
    """
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise InvalidFileTypeException(ext)
    
    uid = uuid4().hex
    filename = f"{uid}{ext}"
    path = UPLOADS / filename
    
    total_size = 0
    async with aiofiles.open(path, "wb") as f:
        while True:
            chunk = await stream.read(1024 * 1024) if hasattr(stream, 'read') else stream.read(1024 * 1024)
            if not chunk:
                break
            total_size += len(chunk)
            if max_size and total_size > max_size:
                # Clean up partial file
                if path.exists():
                    path.unlink()
                raise FileTooLargeException(max_size, total_size)
            await f.write(chunk)
    
    # Validate file type (synchronous operation, but fast)
    validate_file_type(path)
    
    return uid, path

