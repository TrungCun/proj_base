FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv

# Dùng Python có sẵn của image, không cho uv tải bản khác
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy
WORKDIR /service

# Cài thư viện trước để tận dụng cache khi chỉ sửa code
# --locked: báo lỗi nếu uv.lock không khớp pyproject.toml
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache
ENV PATH="/service/.venv/bin:$PATH"

# Không chạy bằng root; UID 1000 thường trùng user đầu tiên trên máy Linux nên ghi được vào volume
RUN useradd --uid 1000 --create-home service \
    && mkdir -p storage/runtime \
    && chown -R service:service storage
COPY app/ app/
USER service

EXPOSE 8000
HEALTHCHECK --interval=60s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]

# Giữ 1 worker vì file log không hỗ trợ nhiều tiến trình cùng ghi; cần tải cao thì tăng số container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
