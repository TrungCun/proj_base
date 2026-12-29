# {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}.

## Chạy

Tạo `.env` từ `.env.example` nếu chưa có, rồi chọn một cách:

```bash
# Container
docker compose up --build

# Local
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

- Kiểm tra: http://localhost:8000/health
- Tài liệu API: http://localhost:8000/docs

## Test

```bash
pytest            # không gọi LLM thật
pytest -m llm     # chỉ các test gọi LLM thật
```

## Cấu hình

Giá trị mặc định ở `app/config/config.yaml`, ghi đè bằng `.env`. Key chỉ đặt trong `.env`.

## Model và dữ liệu

Ghi nguồn tải và phiên bản của model đặt trong `storage/assets/weights/` tại đây.
