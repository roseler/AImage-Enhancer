from fastapi import APIRouter, UploadFile, File, Query, Request
from fastapi.responses import JSONResponse
from ..schemas import EnhanceResponse
from ..utils.image_io import save_upload_stream_to_disk, load_image, save_output_image
from ..models.realesrgan_model import enhance as enhance_fn
from ..config import settings
from ..exceptions import (
    ImageEnhancerException,
    FileTooLargeException,
    InvalidFileTypeException,
    InvalidImageException,
    ImageTooLargeException,
    ProcessingException,
    ModelLoadException,
)
from ..utils.logger import logger
from ..middleware.rate_limit import rate_limit

router = APIRouter(prefix="/api/enhance", tags=["enhance"])


@router.post("/", response_model=EnhanceResponse)
@rate_limit()
async def enhance_image(
    request: Request,
    file: UploadFile = File(...),
    scale: int = Query(4, ge=2, le=4, description="Upscale factor (2 or 4)"),
):
    """Enhance an uploaded image using Real-ESRGAN."""
    uid = None
    src_path = None
    
    try:
        # Validate file type from content type
        if file.content_type and file.content_type not in {
            "image/png", "image/jpeg", "image/jpg", "image/webp", "image/bmp",
            "image/x-png", "image/pjpeg"
        }:
            raise InvalidFileTypeException(file.content_type)
        
        # Check file size from content-length header if available
        if hasattr(request, "headers") and "content-length" in request.headers:
            content_length = int(request.headers.get("content-length", 0))
            if content_length > settings.MAX_UPLOAD_SIZE:
                raise FileTooLargeException(settings.MAX_UPLOAD_SIZE, content_length)
        
        logger.info(
            f"Processing image upload",
            extra={"extra_fields": {
                "filename": file.filename,
                "content_type": file.content_type,
                "scale": scale,
                "client_ip": request.client.host if request.client else None,
            }}
        )
        
        # Save uploaded file with size validation
        uid, src_path = save_upload_stream_to_disk(
            file.file, 
            file.filename or "image",
            max_size=settings.MAX_UPLOAD_SIZE
        )
        
        # Load and validate image
        img = load_image(src_path)
        
        # Enhance image
        logger.info(f"Enhancing image {uid} with scale {scale}")
        out_img = enhance_fn(img, scale=scale)
        
        # Save output
        out_path = save_output_image(uid, out_img)
        
        logger.info(f"Successfully enhanced image {uid}")
        
        base = "/files"
        return EnhanceResponse(
            id=uid,
            input_url=f"{base}/uploads/{src_path.name}",
            output_url=f"{base}/outputs/{out_path.name}",
            scale=scale,
        )
    
    except ImageEnhancerException:
        # Re-raise our custom exceptions
        raise
    
    except Exception as e:
        logger.error(
            f"Error processing image",
            extra={"extra_fields": {
                "error": str(e),
                "error_type": type(e).__name__,
                "uid": uid,
            }},
            exc_info=True
        )
        raise ProcessingException(f"Failed to process image: {str(e)}")
    
    finally:
        # Cleanup on error (optional - you might want to keep files for debugging)
        # if uid and src_path and src_path.exists():
        #     src_path.unlink()
        pass