from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List

ROOT_DIR = Path(__file__).resolve().parents[1]
STORAGE_DIR = ROOT_DIR / "app" / "storage"

class Settings(BaseSettings):
    APP_NAME: str = "AI Image Enhancer"
    API_PREFIX: str = "/api"
    ENVIRONMENT: str = "development"  # development, production

    # CORS
    CORS_ORIGINS: List[str] = ["*"]  # tighten in production

    # Storage
    STORAGE_ROOT: str = str(STORAGE_DIR)
    UPLOADS_DIR: str = str(STORAGE_DIR / "uploads")
    OUTPUTS_DIR: str = str(STORAGE_DIR / "outputs")
    
    # File upload limits (in bytes)
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB default
    MAX_IMAGE_DIMENSION: int = 10000  # Max width/height in pixels
    
    # File cleanup (in hours, 0 = disabled)
    FILE_CLEANUP_AGE_HOURS: int = 24  # Delete files older than 24 hours

    # Rate limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 10

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json or text

    # Stripe (future)
    STRIPE_SECRET_KEY: str | None = None
    STRIPE_WEBHOOK_SECRET: str | None = None

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()