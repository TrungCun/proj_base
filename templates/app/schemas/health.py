"""Kiểu dữ liệu của endpoint kiểm tra trạng thái."""
from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["ok"]
    name: str
