from PIL import Image
from uuid import uuid4
from pathlib import Path
from typing import BinaryIO
import imghdr
from .paths import UPLOADS, OUTPUTS
from ..config import settings
from ..exceptions import InvalidFileTypeException, InvalidImageException, ImageTooLargeException

ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
ALLOWED_MIME_TYPES = {
    "image/png", "image/jpeg", "image/jpg", "image/webp", "image/bmp",
    "image/x-png", "image/pjpeg"
}

# Magic bytes for image formats
IMAGE_SIGNATURES = {
    b"\x89\x50\x4E\x47": "PNG",
    b"\xFF\xD8\xFF": "JPEG",
    b"RIFF": "WEBP",  # WEBP starts with RIFF
    b"BM": "BMP",
}


def save_upload_to_disk(data: bytes, original_name: str) -> tuple[str, Path]:
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXT:
        ext = ".png"
    uid = uuid4().hex
    filename = f"{uid}{ext}"
    path = UPLOADS / filename
    with open(path, "wb") as f:
        f.write(data)
    return uid, path


def validate_file_type(file_path: Path) -> None:
    """Validate file type by checking magic bytes."""
    with open(file_path, "rb") as f:
        header = f.read(12)
    
    # Check magic bytes
    is_valid = False
    for signature, format_name in IMAGE_SIGNATURES.items():
        if header.startswith(signature):
            is_valid = True
            break
    
    # Also check with imghdr as fallback
    if not is_valid:
        detected = imghdr.what(str(file_path))
        if detected:
            is_valid = True
    
    if not is_valid:
        raise InvalidFileTypeException("File does not appear to be a valid image")


def save_upload_stream_to_disk(stream: BinaryIO, original_name: str, max_size: int | None = None) -> tuple[str, Path]:
    """Save uploaded file stream to disk with size validation."""
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise InvalidFileTypeException(ext)
    
    uid = uuid4().hex
    filename = f"{uid}{ext}"
    path = UPLOADS / filename
    
    total_size = 0
    with open(path, "wb") as f:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            total_size += len(chunk)
            if max_size and total_size > max_size:
                path.unlink(missing_ok=True)  # Clean up partial file
                from ..exceptions import FileTooLargeException
                raise FileTooLargeException(max_size, total_size)
            f.write(chunk)
    
    # Validate file type
    validate_file_type(path)
    
    return uid, path


def load_image(path: Path) -> Image.Image:
    """Load and validate image with dimension checks."""
    try:
        img = Image.open(path)
    except Exception as e:
        raise InvalidImageException(f"Failed to open image: {str(e)}")
    
    # Check dimensions
    width, height = img.size
    max_dim = settings.MAX_IMAGE_DIMENSION
    if width > max_dim or height > max_dim:
        raise ImageTooLargeException(max_dim, width, height)
    
    # Convert image modes
    if img.mode in ("P", "LA"):
        img = img.convert("RGBA")
    elif img.mode != "RGB" and img.mode != "RGBA":
        img = img.convert("RGB")
    
    return img


def save_output_image(uid: str, image: Image.Image) -> Path:
    out = OUTPUTS / f"{uid}_x.png"
    image.save(out, format="PNG")
    return out