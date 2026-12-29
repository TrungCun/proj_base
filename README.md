# proj-base

Plugin Claude Code: một lệnh tạo đủ base code cho microservice agentic (Python, FastAPI, Docker), chạy được ngay.

## Dùng

Cài một lần:

```bash
claude plugin marketplace add TrungCun/proj_base
claude plugin install proj-base@truncus-base
```

Mở lại Claude Code rồi chạy:

```text
/proj-base:start invoice-agent Trích xuất dữ liệu từ hóa đơn
```

Lệnh sẽ copy template, điền tên, tạo `.env`, chạy `git init`, dùng `uv` cài thư viện vào `.venv`, tạo `uv.lock` và chạy test mẫu. File đã có không bị ghi đè.

Cần [uv](https://docs.astral.sh/uv/) và git; uv tự tải Python 3.13 nếu máy chưa có. Docker chỉ cần khi chạy container.

## Sửa base code

- `templates/`: nội dung dự án mới. File ẩn được lưu bằng tên khác, xem `RENAMED_FILES` trong script.
- `scripts/create_project.py`: script tạo dự án, khai báo cả các folder rỗng.
- `skills/start/SKILL.md`: hướng dẫn cho Claude.

Sửa xong thì tăng `version` trong `.claude-plugin/plugin.json` rồi push. Máy khác cập nhật bằng:

```bash
claude plugin marketplace update truncus-base
claude plugin update proj-base@truncus-base
```
