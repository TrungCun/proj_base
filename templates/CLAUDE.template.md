# {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}. Microservice agentic, chạy trong container, hệ thống khác gọi qua endpoint.

## Lệnh

- Chạy local: `uv run python -m uvicorn app.main:app --reload`
- Chạy container: `docker compose up --build`
- Test: `uv run python -m pytest`
- Thêm thư viện: `uv add <tên>`, chỉ dùng khi phát triển thì `uv add --dev <tên>`. Không dùng `pip install`, không sửa tay `uv.lock`.

## Kiến trúc

Luồng gọi một chiều: `routers → services → modules → tools → core / utils`

- `routers/` chỉ nhận request và trả response, không chứa nghiệp vụ, không gọi thẳng module.
- `services/` điều phối nghiệp vụ. Module không gọi module khác.
- `tools/` là tool cho LLM gọi; hàm tiện ích đặt ở `utils/`.
- Chỉ `core/` được tạo LLM client.
- `storage/assets/` chỉ đọc; dữ liệu sinh ra khi chạy ghi vào `storage/runtime/`.

## Trước khi sửa

Với thay đổi ảnh hưởng tới hành vi, nêu ngắn gọn trước khi sửa:

1. **WHAT:** thành phần cần sửa.
2. **PROBLEM:** hiện trạng và vấn đề.
3. **TARGET:** hành vi mong muốn.
4. **SCOPE:** phạm vi, và những gì không được ảnh hưởng.

Chỉ sửa trong SCOPE. Thấy vấn đề khác thì báo, không tự sửa.

## Code dễ đọc

Viết để dev đọc một lượt là hiểu. Giữa ngắn và rõ, chọn rõ.

- Mỗi dòng làm một việc; tách biểu thức phức tạp thành biến trung gian có tên rõ nghĩa.
- Tránh lồng nhau: comprehension, toán tử ba ngôi, nhiều tầng `if` (dùng `return` sớm).
- Không xé hàm quá nhỏ, không thêm lớp trừu tượng cho nhu cầu chưa có.

## Cấu hình và tính tổng quát

- Secret, URL, tên model, đường dẫn và ngưỡng nghiệp vụ lấy từ `app/config/`. Giá trị cố định khác đặt thành hằng số có tên.
- Giải quyết ở mức tổng quát. Không thêm nhánh xử lý riêng cho một input, khách hàng hay test case cụ thể.
- Thêm biến môi trường thì cập nhật `.env.example`.

## Prompt

- Đặt trong `app/prompts/`, không viết lẫn trong code.
- Chỉ gồm vai trò, nguyên tắc, hướng dẫn và định dạng output.
- Không đưa ví dụ cụ thể vào prompt. Nếu thấy thật cần, nêu lý do và hỏi trước.

## Test

- Bao phủ luồng chính, luồng lỗi và trường hợp biên mang tính đại diện.
- Mock LLM, API ngoài, database, thời gian và ngẫu nhiên. Test gọi LLM thật đánh dấu `@pytest.mark.llm`, mặc định không chạy.
- Mỗi test chạy độc lập và tự dọn dữ liệu.
- Không viết code chỉ để qua test, không sửa test chỉ để test pass.

## Comment

- Viết bằng tiếng Việt, giải thích vì sao hoặc ràng buộc, không diễn lại code.
- Module và hàm công khai có docstring: làm gì, input, output.
- Dùng tag, kèm đủ ngữ cảnh và điều kiện gỡ bỏ nếu có: `TODO` việc làm sau, `FIXME` lỗi đã biết, `HACK` giải pháp tạm, `NOTE` ngữ cảnh khó thấy.
- Không để lại code bị comment hay `print` debug.

## File

- Không xóa hẳn file của dự án; chuyển vào `trash/`.
