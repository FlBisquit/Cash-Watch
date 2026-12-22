from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.config.database import Base, engine, ensure_schema
from backend.config.settings import UPLOAD_DIR
from backend.routes import auth, comments, likes, posts, profile, purchases, uploads

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI()

ensure_schema()
Base.metadata.create_all(bind=engine)

for module in (uploads, auth, profile, posts, comments, likes, purchases):
    app.include_router(module.router)

# Раздаём загруженные файлы после API-роутов, иначе mount перехватит /uploads/image.
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
