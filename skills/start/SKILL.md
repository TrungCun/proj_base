---
name: start
description: Tạo dự án mới hoàn chỉnh cho microservice agentic (Python, FastAPI, Docker) từ base code có sẵn, gồm folder, config, log, Docker, test và CLAUDE.md. Dùng khi người dùng muốn bắt đầu hoặc khởi tạo một dự án mới.
argument-hint: <tên-dự-án> [mô tả một câu]
---

# Tạo dự án mới

Yêu cầu của người dùng: `$ARGUMENTS`

Toàn bộ file do script tạo từ template cố định. Không tự viết thêm, sửa hay bỏ file nào của base code.

1. **Lấy thông tin.** Cần hai thứ, thiếu thì hỏi gộp trong một lượt:
   - **Tên:** chữ thường không dấu, số, dấu gạch nối, ví dụ `invoice-agent`. Người dùng đưa tên dạng khác thì tự đổi và báo lại.
   - **Mô tả:** một câu nói dự án làm gì.

2. **Chọn thư mục.** Mặc định tạo thư mục con `<tên>` trong thư mục hiện tại. Nếu thư mục hiện tại đang rỗng hoặc trùng tên dự án thì thêm `--dir .` để tạo ngay tại chỗ.

3. **Chạy script**, đặt thời gian chờ 10 phút vì có bước cài thư viện:

   ```bash
   uv run --no-project --python 3.13 "${CLAUDE_PLUGIN_ROOT}/scripts/create_project.py" <tên> --description "<mô tả>"
   ```

   Máy chưa có `uv` thì dừng lại, đưa người dùng lệnh cài và chờ, không thay bằng `pip`:
   - Windows: `winget install --id=astral-sh.uv -e`
   - Linux/macOS: `curl -LsSf https://astral.sh/uv/install.sh | sh`

4. **Báo kết quả** ngắn gọn, đúng theo output của script:
   - Vị trí dự án, test qua hay không, file nào được giữ nguyên vì đã có sẵn.
   - Script báo `LỖI` thì nêu nguyên văn lỗi và nguyên nhân, không báo là đã xong.
   - Việc tiếp theo: mở Claude Code trong thư mục dự án, điền `.env`, chạy `docker compose up --build`.

Không tự commit.
