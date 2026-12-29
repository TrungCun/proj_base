"""Xử lý lỗi chung: mọi lỗi trả về cùng một dạng JSON.

    {"error": {"code": "...", "message": "...", "request_id": "..."}}

Trong service hoặc module, báo lỗi nghiệp vụ bằng `raise AppError(...)`.
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.log import REQUEST_ID_HEADER, get_request_id


class AppError(Exception):
    """Lỗi có chủ đích, nội dung `message` được trả về cho hệ thống gọi."""

    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


def register_error_handlers(app: FastAPI) -> None:
    """Gắn các hàm xử lý lỗi vào app."""
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(HTTPException, _handle_http_error)
    app.add_exception_handler(RequestValidationError, _handle_invalid_request)
    app.add_exception_handler(Exception, _handle_unexpected_error)


def _error_response(status_code: int, code: str, message: str, headers=None) -> JSONResponse:
    content = {"error": {"code": code, "message": message, "request_id": get_request_id()}}
    return JSONResponse(content, status_code=status_code, headers=headers)


async def _handle_app_error(request: Request, error: AppError) -> JSONResponse:
    return _error_response(error.status_code, error.code, error.message)


async def _handle_http_error(request: Request, error: HTTPException) -> JSONResponse:
    return _error_response(error.status_code, "http_error", str(error.detail), error.headers)


async def _handle_invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    problems = []
    for detail in error.errors():
        field = ".".join(str(part) for part in detail["loc"])
        problems.append(f"{field}: {detail['msg']}")
    return _error_response(422, "invalid_request", "; ".join(problems))


async def _handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
    # NOTE: không trả nội dung lỗi ra ngoài; uvicorn đã ghi traceback vào log kèm request_id.
    # Response này đi ngoài RequestIdMiddleware nên phải tự gắn header.
    headers = {REQUEST_ID_HEADER: get_request_id()}
    return _error_response(500, "internal_error", "Lỗi hệ thống", headers)
