from pathlib import Path

SECRET_KEY = "change-this-secret-key"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "static" / "uploads"
ALLOWED_IMAGE_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
}
MAX_UPLOAD_SIZE = 5 * 1024 * 1024
