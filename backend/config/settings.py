import os
import secrets
from pathlib import Path

ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

SECRET_FILE = Path(__file__).resolve().parent.parent / ".secret_key"


def load_secret_key() -> str:
    """Берёт ключ из окружения, иначе из локального файла (не попадает в git)."""
    env_key = os.getenv("SECRET_KEY")
    if env_key:
        return env_key

    if SECRET_FILE.exists():
        saved_key = SECRET_FILE.read_text(encoding="utf-8").strip()
        if len(saved_key.encode()) >= 32:
            return saved_key

    key = secrets.token_urlsafe(48)
    SECRET_FILE.write_text(key, encoding="utf-8")
    return key


SECRET_KEY = load_secret_key()

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "static" / "uploads"
ALLOWED_IMAGE_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
}
MAX_UPLOAD_SIZE = 5 * 1024 * 1024
