"""Cấu hình log chung cho service, dùng loguru.

- `main.py` gọi `setup_logging()` một lần lúc khởi động và gắn `RequestIdMiddleware`.
- Nơi khác chỉ cần: `from loguru import logger`.
- Log ra console và hai file: `app.log` (toàn bộ), `error.log` (từ WARNING trở lên).
"""
import logging
import re
import sys
from contextvars import ContextVar
from pathlib import Path
from uuid import uuid4

from loguru import logger

LOG_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | req={extra[request_id]} | "
    "{name}:{function}:{line} - {message}"
)
ROTATE_AT = "00:00"
NO_REQUEST_ID = "-"
REQUEST_ID_HEADER = "X-Request-ID"
MAX_REQUEST_ID_LENGTH = 64
UNSAFE_REQUEST_ID_CHARS = re.compile(r"[^A-Za-z0-9._-]")
UVICORN_LOGGERS = ("uvicorn", "uvicorn.error", "uvicorn.access")

_request_id: ContextVar[str] = ContextVar("request_id", default=NO_REQUEST_ID)


def setup_logging(level: str, log_dir: Path, retention_days: int, file_enabled: bool = True) -> None:
    """Cấu hình log console, log file và gom log của thư viện ngoài.

    Input: mức log của app, thư mục chứa file log, số ngày giữ log cũ, có ghi file hay không.
    """
    logger.remove()
    logger.configure(patcher=_add_request_id)
    # NOTE: diagnose=True in cả giá trị biến trong traceback, có thể lộ key hoặc dữ liệu người dùng.
    logger.add(sys.stderr, level=level, format=LOG_FORMAT, diagnose=False)
    if file_enabled:
        _add_file(log_dir / "app.log", level, retention_days)
        _add_file(log_dir / "error.log", "WARNING", retention_days)
    _capture_library_logs()


def _add_file(path: Path, level: str, retention_days: int) -> None:
    """Thêm một file log: sang ngày mới thì nén file cũ và xóa file quá hạn."""
    # NOTE: chỉ chạy 1 worker mỗi container; nhiều tiến trình cùng xoay một file sẽ làm hỏng log.
    logger.add(
        path,
        level=level,
        format=LOG_FORMAT,
        rotation=ROTATE_AT,
        retention=f"{retention_days} days",
        compression="zip",
        encoding="utf-8",
        diagnose=False,
    )


def get_request_id() -> str:
    """Trả về request_id của request đang xử lý, hoặc "-" nếu ở ngoài request."""
    return _request_id.get()


def _add_request_id(record) -> None:
    """Gắn request_id hiện tại vào mỗi dòng log."""
    record["extra"].setdefault("request_id", get_request_id())


class _LibraryLogHandler(logging.Handler):
    """Chuyển log của thư viện dùng `logging` chuẩn sang loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        def keep_origin(loguru_record) -> None:
            loguru_record.update(name=record.name, function=record.funcName, line=record.lineno)

        patched_logger = logger.patch(keep_origin)
        patched_logger.opt(exception=record.exc_info).log(level, record.getMessage())


def _capture_library_logs() -> None:
    """Gom log thư viện ngoài về loguru."""
    # NOTE: chỉ lấy từ WARNING, vì log DEBUG của thư viện LLM/HTTP có thể chứa nguyên nội dung prompt.
    logging.basicConfig(handlers=[_LibraryLogHandler()], level=logging.WARNING, force=True)
    # NOTE: uvicorn gắn handler riêng, phải gỡ ra thì log request mới vào file.
    for name in UVICORN_LOGGERS:
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True
        uvicorn_logger.setLevel(logging.INFO)


class RequestIdMiddleware:
    """Gắn request_id cho mỗi request và trả lại trong header `X-Request-ID`.

    Dùng id do hệ thống gọi gửi lên; không có thì tự sinh.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = _read_request_id(scope["headers"])
        # NOTE: không reset sau request, để log lỗi uvicorn ghi ở cuối vẫn có request_id.
        # Mỗi request chạy trong một task riêng nên không lẫn sang request khác.
        _request_id.set(request_id)

        async def send_with_request_id(message):
            if message["type"] == "http.response.start":
                header = (REQUEST_ID_HEADER.lower().encode(), request_id.encode())
                message["headers"] = [*message.get("headers", []), header]
            await send(message)

        await self.app(scope, receive, send_with_request_id)


def _read_request_id(headers) -> str:
    """Lấy request_id từ header và làm sạch vì là dữ liệu bên ngoài; không có thì sinh mới."""
    raw_value = dict(headers).get(REQUEST_ID_HEADER.lower().encode(), b"")
    clean_value = UNSAFE_REQUEST_ID_CHARS.sub("_", raw_value.decode("latin-1"))
    return clean_value[:MAX_REQUEST_ID_LENGTH] or uuid4().hex
