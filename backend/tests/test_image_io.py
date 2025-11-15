"""Tests for image I/O utilities."""

import pytest
from pathlib import Path
from PIL import Image
import io
from app.utils.image_io import (
    save_upload_stream_to_disk,
    load_image,
    save_output_image,
    validate_file_type,
)
from app.exceptions import InvalidFileTypeException, ImageTooLargeException
from app.config import settings
from app.utils.paths import UPLOADS, OUTPUTS


def create_test_image(width: int = 100, height: int = 100, format: str = "PNG") -> bytes:
    """Create a test image in memory."""
    img = Image.new("RGB", (width, height), color="red")
    buffer = io.BytesIO()
    img.save(buffer, format=format)
    return buffer.getvalue()


def test_save_upload_stream_to_disk(tmp_path, monkeypatch):
    """Test saving upload stream to disk."""
    # Mock UPLOADS directory
    monkeypatch.setattr("app.utils.image_io.UPLOADS", tmp_path)
    
    image_data = create_test_image()
    stream = io.BytesIO(image_data)
    
    uid, path = save_upload_stream_to_disk(stream, "test.png")
    
    assert path.exists()
    assert uid in path.name
    assert path.suffix == ".png"


def test_save_upload_stream_to_disk_invalid_extension(tmp_path, monkeypatch):
    """Test that invalid extensions raise exception."""
    monkeypatch.setattr("app.utils.image_io.UPLOADS", tmp_path)
    
    image_data = create_test_image()
    stream = io.BytesIO(image_data)
    
    with pytest.raises(InvalidFileTypeException):
        save_upload_stream_to_disk(stream, "test.txt")


def test_save_upload_stream_to_disk_size_limit(tmp_path, monkeypatch):
    """Test file size validation."""
    monkeypatch.setattr("app.utils.image_io.UPLOADS", tmp_path)
    
    # Create a large file
    large_data = b"x" * (settings.MAX_UPLOAD_SIZE + 1)
    stream = io.BytesIO(large_data)
    
    from app.exceptions import FileTooLargeException
    with pytest.raises(FileTooLargeException):
        save_upload_stream_to_disk(stream, "large.png", max_size=settings.MAX_UPLOAD_SIZE)


def test_load_image(tmp_path, monkeypatch):
    """Test loading an image."""
    monkeypatch.setattr("app.utils.image_io.UPLOADS", tmp_path)
    
    # Create a test image file
    test_image = create_test_image()
    test_path = tmp_path / "test.png"
    test_path.write_bytes(test_image)
    
    img = load_image(test_path)
    
    assert isinstance(img, Image.Image)
    assert img.size == (100, 100)


def test_load_image_too_large(tmp_path, monkeypatch):
    """Test that images exceeding dimension limits raise exception."""
    monkeypatch.setattr("app.utils.image_io.UPLOADS", tmp_path)
    
    # Create a large image
    large_image = create_test_image(
        width=settings.MAX_IMAGE_DIMENSION + 1,
        height=settings.MAX_IMAGE_DIMENSION + 1
    )
    test_path = tmp_path / "large.png"
    test_path.write_bytes(large_image)
    
    with pytest.raises(ImageTooLargeException):
        load_image(test_path)


def test_save_output_image(tmp_path, monkeypatch):
    """Test saving output image."""
    monkeypatch.setattr("app.utils.image_io.OUTPUTS", tmp_path)
    
    img = Image.new("RGB", (100, 100), color="blue")
    uid = "test123"
    
    path = save_output_image(uid, img)
    
    assert path.exists()
    assert uid in path.name
    assert path.suffix == ".png"

