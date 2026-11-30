# B1 · Đọc source BE, ghi lại conventions

> **Làm gì:** Đọc code BE hiện có → ghi stack, cấu trúc, format API, DB, test, lệnh  
> **Khi nào chạy:** 1 lần / repo BE (chạy lại khi đổi framework)  
> **Ra file:** `docs/ai/conventions.md`

Chạy **một lần** mỗi repo. Chỉ chạy lại khi đổi framework, format lỗi, công cụ migration/test.

```
# Bước B1

## 1. Input
Bắt buộc:
- Source base (repo đã có S0 + B0 trong CLAUDE.md)
Tuỳ chọn:
- Phạm vi: [toàn repo / module ...]
- docs/ai/conventions.md cũ (nếu có → chế độ cập nhật)

## 2. Xử lý
1. Chọn 2–3 endpoint CRUD điển hình, đọc trọn từ route → controller → service →
   repository/ORM → migration → unit test.
2. Ghi lại convention theo các mục ở phần Output. Mỗi dòng kèm file:dòng;
   không thấy → "không tìm thấy". Chỉ ghi điều thấy trong code, không ghi kiến thức chung.
3. File đã có → chỉ sửa dòng lệch với code, không sửa mục "Quy tắc team".
4. Mục "Quy tắc team": tạo sẵn các dòng, điền đề xuất, gắn (?) để team xác nhận.

## 3. Output
File: docs/ai/conventions.md (dưới 120 dòng), cấu trúc:
## Stack
ngôn ngữ + version, framework, DB, ORM, migration tool, test framework, mock lib
## Cấu trúc thư mục
module/layer nằm ở đâu, đặt tên file/class/hàm, feature mẫu nên bắt chước
## API
prefix + versioning, đặt tên path, format response thành công, mọi dạng body lỗi,
bảng error code, phân trang/sort/filter, auth + phân quyền, upload file
## Code
validate request ở đâu, exception → response lỗi, transaction, logging,
DTO/mapper, xử lý thời gian/timezone
## DB
đặt tên bảng/cột/index, khoá chính, created/updated_at, soft delete,
optimistic lock (version), cách viết migration + rollback, file schema tổng (nếu có)
## DB AI
DB riêng cho agent (docker-compose, SQLite...), file env riêng (vd .env.ai, giữ nguyên tên
biến, chỉ chứa thông tin local, tên DB có hậu tố _ai), lệnh dựng/reset/migrate kèm file env đó,
seed dữ liệu mẫu. Không tìm thấy → ghi "(?)" để team quyết.
## Unit test
tầng test (gọi qua HTTP/controller hay gọi thẳng service), vị trí + đặt tên file test, cách mock DB/service ngoài, fixture/factory, test mẫu nên bắt chước
## Lệnh
build, lint (không --fix), unit test (chạy 1 file / 1 module / toàn bộ), tạo migration, chạy migration
## Không nhất quán
chỗ các module làm khác nhau → code mới theo module đang sửa
## Quy tắc team
- Agent được tự chạy: (lệnh ghi DB chỉ trên DB AI, nếu có)
- Agent không tự chạy (đưa lệnh cho user): (mặc định: mọi lệnh ghi DB ngoài DB AI)
- Trước khi ghi "Đã code" chạy test: [toàn bộ / module đang sửa] (?)
- Ngôn ngữ message lỗi:
- Bẫy đã gặp:

Chat: liệt kê các dòng (?) và "không tìm thấy" cần team trả lời.
```

Sau khi chạy: team xác nhận các dòng `(?)`, xoá dấu `(?)`. Gặp lỗi đặc thù dự án về sau → thêm vào "Bẫy đã gặp", không sửa prompt.
