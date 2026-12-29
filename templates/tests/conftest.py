"""Thiết lập chung cho test."""
import os
import tempfile

import pytest
from fastapi.testclient import TestClient

# NOTE: phải đặt trước khi import app, để test không ghi vào storage/ thật.
_temp_storage = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["STORAGE_DIR"] = _temp_storage.name
os.environ["LOG_FILE_ENABLED"] = "false"

from app.main import app


@pytest.fixture
def client():
    """Client gọi app như khi chạy thật, gồm cả bước khởi động."""
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
