# {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}.

## Chạy

Tạo `.env` từ `.env.example` nếu chưa có, rồi chọn một cách:

```bash
# Container
docker compose up --build

# Local
uv run python -m uvicorn app.main:app --reload
```

- Kiểm tra: http://localhost:8000/health
- Tài liệu API: http://localhost:8000/docs

Cần [uv](https://docs.astral.sh/uv/). Lệnh `uv run` tự tạo `.venv` và cài đúng thư viện trong `uv.lock`.

## Thư viện

```bash
uv add <tên>          # thư viện để chạy
uv add --dev <tên>    # chỉ dùng khi phát triển
```

Commit cả `pyproject.toml` và `uv.lock`.

## Test

```bash
uv run python -m pytest            # không gọi LLM thật
uv run python -m pytest -m llm     # chỉ các test gọi LLM thật
```

## Cấu hình

Giá trị mặc định ở `app/config/config.yaml`, ghi đè bằng `.env`. Key chỉ đặt trong `.env`.

## Model và dữ liệu

Ghi nguồn tải và phiên bản của model đặt trong `storage/assets/weights/` tại đây.
