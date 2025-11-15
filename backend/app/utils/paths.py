from pathlib import Path
from ..config import settings

ROOT = Path(settings.STORAGE_ROOT)
UPLOADS = Path(settings.UPLOADS_DIR)
OUTPUTS = Path(settings.OUTPUTS_DIR)

for p in [ROOT, UPLOADS, OUTPUTS]:
    p.mkdir(parents=True, exist_ok=True)