"""Endpoint cho Docker và hệ thống khác kiểm tra service còn sống."""
from fastapi import APIRouter

from app.config.config import get_settings
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health")
async def check_health() -> HealthResponse:
    """Trả về trạng thái và tên service."""
    return HealthResponse(status="ok", name=get_settings().app.name)
