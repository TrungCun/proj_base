FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /service

# Cài thư viện trước để tận dụng cache khi chỉ sửa code
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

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
