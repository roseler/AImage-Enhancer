"""Custom exception classes for better error handling."""

from fastapi import HTTPException, status


class ImageEnhancerException(HTTPException):
    """Base exception for image enhancer errors."""
    def __init__(self, status_code: int, detail: str, error_code: str | None = None):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code


class FileTooLargeException(ImageEnhancerException):
    """Raised when uploaded file exceeds size limit."""
    def __init__(self, max_size: int, actual_size: int):
        detail = f"File too large. Maximum size: {max_size / (1024*1024):.1f}MB, got: {actual_size / (1024*1024):.1f}MB"
        super().__init__(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=detail,
            error_code="FILE_TOO_LARGE"
        )


class InvalidFileTypeException(ImageEnhancerException):
    """Raised when file type is not supported."""
    def __init__(self, file_type: str | None = None):
        detail = f"Invalid file type. Supported formats: PNG, JPG, JPEG, WEBP, BMP"
        if file_type:
            detail = f"File type '{file_type}' is not supported. Supported formats: PNG, JPG, JPEG, WEBP, BMP"
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="INVALID_FILE_TYPE"
        )


class InvalidImageException(ImageEnhancerException):
    """Raised when image cannot be processed."""
    def __init__(self, reason: str = "Invalid or corrupted image"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=reason,
            error_code="INVALID_IMAGE"
        )


class ImageTooLargeException(ImageEnhancerException):
    """Raised when image dimensions exceed limits."""
    def __init__(self, max_dimension: int, actual_width: int, actual_height: int):
        detail = f"Image dimensions too large. Maximum: {max_dimension}x{max_dimension}, got: {actual_width}x{actual_height}"
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="IMAGE_TOO_LARGE"
        )


class ModelLoadException(ImageEnhancerException):
    """Raised when model fails to load."""
    def __init__(self, reason: str = "Failed to load enhancement model"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=reason,
            error_code="MODEL_LOAD_ERROR"
        )


class ProcessingException(ImageEnhancerException):
    """Raised when image processing fails."""
    def __init__(self, reason: str = "Failed to process image"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=reason,
            error_code="PROCESSING_ERROR"
        )

