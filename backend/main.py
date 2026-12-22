from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.config.database import Base, engine, ensure_schema
from backend.config.settings import UPLOAD_DIR
from backend.routes import auth, comments, likes, posts, profile, purchases, uploads
from backend.services.errors import format_validation_errors, translate_http_detail

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI()


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": translate_http_detail(exc.detail)},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": format_validation_errors(exc)},
    )


ensure_schema()
Base.metadata.create_all(bind=engine)

for module in (uploads, auth, profile, posts, comments, likes, purchases):
    app.include_router(module.router)

# Раздаём загруженные файлы после API-роутов, иначе mount перехватит /uploads/image.
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
