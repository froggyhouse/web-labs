from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router
from app.config import settings
from app.database import Base, engine
from app.exceptions import AppError
from app.logger import setup_logging
from app.models import user as _user_model  # noqa: F401

logger = setup_logging()

app = FastAPI(title=settings.app_name, version="6.0.0")

@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    errors = [{"field": ".".join(str(p) for p in e["loc"] if p != "body") or "body", "message": e["msg"], "type": e["type"]} for e in exc.errors()]
    logger.warning("Validation | %s %s | %s", request.method, request.url.path, errors)
    return JSONResponse(status_code=422, content={"error": {"code": "validation_error", "message": "Ошибка валидации", "details": errors}})

@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    logger.warning("App error | %s %s | %s", request.method, request.url.path, exc.message)
    return JSONResponse(status_code=exc.status_code, content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}})

@app.exception_handler(StarletteHTTPException)
async def http_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": {"code": "http_error", "message": str(exc.detail), "details": {}}})

@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    logger.exception("Unhandled | %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"error": {"code": "internal_error", "message": "Внутренняя ошибка", "details": {}}})

app.include_router(auth_router)
app.include_router(users_router)   