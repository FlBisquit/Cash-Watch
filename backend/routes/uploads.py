import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from backend.config.settings import ALLOWED_IMAGE_TYPES, MAX_UPLOAD_SIZE, UPLOAD_DIR
from backend.models import User
from backend.services.auth import get_user

router = APIRouter()


def detect_image_type(content: bytes) -> str | None:
    """Определяет формат изображения по сигнатуре байтов, а не по заголовку запроса."""
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if content.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "image/webp"
    return None


@router.post("/uploads/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_user),
):
    declared_type = file.content_type
    if declared_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Поддерживаются только PNG, JPEG, GIF и WebP",
        )

    content = await file.read(MAX_UPLOAD_SIZE + 1)
    if not content:
        raise HTTPException(status_code=400, detail="Файл пуст")
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="Файл слишком большой (максимум 5 МБ)")

    detected_type = detect_image_type(content)
    if detected_type != declared_type:
        raise HTTPException(
            status_code=400,
            detail="Содержимое файла не соответствует формату изображения",
        )

    filename = f"{uuid.uuid4().hex}{ALLOWED_IMAGE_TYPES[detected_type]}"
    (UPLOAD_DIR / filename).write_bytes(content)
    return {"filename": filename}
