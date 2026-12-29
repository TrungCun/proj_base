"""Khởi động service: nạp cấu hình, bật log, gắn router."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from app.config.config import get_settings
from app.core.errors import register_error_handlers
from app.core.log import RequestIdMiddleware, setup_logging
from app.routers import health

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Chuẩn bị trước khi nhận request; phần sau `yield` chạy khi tắt service."""
    settings.storage.create_runtime_dirs()
    setup_logging(
        level=settings.log.level,
        log_dir=settings.storage.logs_dir,
        retention_days=settings.log.retention_days,
        file_enabled=settings.log.file_enabled,
    )
    logger.info(f"{settings.app.name} đã sẵn sàng, môi trường {settings.app.env}")
    yield


app = FastAPI(title=settings.app.name, lifespan=lifespan)
app.add_middleware(RequestIdMiddleware)
register_error_handlers(app)

app.include_router(health.router)
