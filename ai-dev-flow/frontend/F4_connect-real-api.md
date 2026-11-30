# F4 · Thay mock bằng API thật

> **Làm gì:** Bỏ mock, nối API thật theo fe-spec, cập nhật test  
> **Khi nào chạy:** Khi UI đã code ở F3 và BE đã xong B3 + B4 cho endpoint đó  
> **Ra file:** Code gọi API thật; gỡ `Chờ API` trong `ui-spec.md`

Chạy khi cả hai phía đã xong: UI đã code ở F3 (task "Đã code" còn ghi chú `Chờ API`, đang dùng mock)
và endpoint đã code ở B3, đã có trong `fe-spec.md` ở B4.
Mỗi lần một nhóm endpoint / màn hình nhỏ, mỗi lần một PR. Test cập nhật trước, code sau.

```
# Bước F4

## 1. Input
Bắt buộc:
- Feature: [tên]
- Endpoint / task: [METHOD /path, T01, ... — hoặc "mặc định": task "Đã code" còn "Chờ API"
  mà endpoint đã có trong fe-spec]
- docs/specs/[tên]/ui-spec.md
- docs/specs/[tên]/fe-spec.md (contract API viết từ code BE thật)
- docs/specs/[tên]/api-spec.md (trạng thái + ghi chú endpoint)
- docs/ai/fe-conventions.md, docs/ai/code-rules.md
Tuỳ chọn:
- docs/specs/[tên]/spec.md (tra R-xx, message)
- BE để gọi thật: [URL BE local / môi trường AI — theo Quy tắc team trong fe-conventions]

## 2. Xử lý
Lọc endpoint: chỉ làm endpoint có trong fe-spec (không ghi "Đã bỏ"), trạng thái
"Đã code" / "Dùng lại" trong api-spec, không có ghi chú "Chờ cập nhật FE" (B4 chưa cập nhật).
Task tương ứng phải "Đã code" ở F3. Khác → bỏ qua, báo trong chat.

Bước A — Đối chiếu mock với fe-spec
1. Tìm mock F3 đã dùng (lớp gọi API, file mock) và type request/response hiện có.
2. Lập bảng vào chat: [Endpoint | Mục (field, kiểu, nullable, enum, error code, phân trang)
   | Mock / type hiện tại | fe-spec | Cần sửa UI?]
3. Khác nhỏ, chỉ sửa ở lớp gọi API / type (đổi tên field, kiểu, format ngày) → sửa ở bước C.
   Khác làm đổi hiển thị / form / luồng (thêm-bỏ field hiển thị, error code mới cần
   trạng thái UI mới, đổi phân trang) → DỪNG, báo; đề xuất chạy lại F2 (task → "Cần sửa") rồi F3.

Bước B — Cập nhật test trước
1. Lập bảng test vào chat: UTxx có gọi API của task trong mục 6 ui-spec, thêm case cho
   mỗi error code trong fe-spec chưa có test (ghi "mới"). Kỳ vọng lấy từ ui-spec + fe-spec.
2. Cập nhật mock trong test bằng JSON mẫu của fe-spec (không còn dùng api-spec); viết case mới.
3. Chạy các test đó: case mới và case có dữ liệu khác ở bảng bước A phải fail ở assertion.
   Ghi vào chat tên test + dòng báo fail.
   Bảng bước A không có chỗ khác và không có case mới → ghi "mock khớp fe-spec, test không đổi".

Bước C — Nối API thật
1. Type request/response: đúng tên field, kiểu trong fe-spec. Không thêm field ngoài fe-spec.
2. Thay mock bằng API client theo fe-conventions (base URL, token, body lỗi chung).
   Xoá mock khỏi code chạy thật; dữ liệu mẫu chỉ còn trong test.
3. Đối chiếu bảng "Gọi API" trong ui-spec: loading / disable nút, invalidate / gọi lại sau khi ghi,
   map error code → field / toast / redirect. Thiếu thì bổ sung đúng theo ui-spec, không tự thêm hành vi.
4. Component, state chỉ sửa khi type đổi buộc phải sửa; không đổi bố cục.

Bước D — Kiểm tra
1. Chạy test của task lần này → phải pass hết. Fail → xử lý theo code-rules;
   sửa code, không sửa kỳ vọng.
2. Chạy typecheck → lint → bộ test theo "Quy tắc team" trong fe-conventions (toàn bộ / module;
   chưa ghi → toàn bộ), theo quyền trong fe-conventions. Test khác fail → báo tên test.
3. Tìm trong code chạy thật: không còn mock của endpoint đã nối (grep tên file / hàm mock).

Bước E — Gọi BE thật (khi fe-conventions cho phép và có BE)
Chạy luồng chính từng màn hình (xem, tạo, sửa, xoá, một lỗi validate, một lỗi nghiệp vụ),
so response thật với fe-spec. Ghi bảng vào chat: [Màn hình | Luồng | Request | Response thật | Khớp fe-spec?].
Khác → không xử lý vòng ở FE, ghi vào danh sách báo BE
(BE chạy lại B4, hoặc B2/B3 nếu code sai api-spec).
Không được phép / không có BE → ghi "chưa gọi BE thật", đưa lệnh + danh sách luồng cần user tự kiểm tra.

Bước F — Cập nhật trạng thái
Bước D pass → trong bảng task của ui-spec, gỡ "Chờ API: <endpoint>" của endpoint đã nối
(task chờ nhiều endpoint → chỉ gỡ endpoint đã nối). Test case mới → thêm vào mục 6 ui-spec
(UTxx đánh số tiếp). Ghi mục 7 ui-spec: [Ngày | Nguồn: F4 | Nối API <endpoint> | Task].
Cột Kiểm tra của task ghi thêm "F4: <lệnh test> → <số pass>/<tổng>, <ngày>; BE thật: đã gọi / chưa gọi".
Test chưa pass hoặc bước A dừng → giữ nguyên ghi chú.

## 3. Output
File:
- Test
- Type, hàm gọi API (bỏ mock), phần UI buộc phải sửa theo type
- docs/specs/[tên]/ui-spec.md — ghi chú "Chờ API" đã gỡ, test case mới, lịch sử

Chat:
- Bảng đối chiếu mock ↔ fe-spec; chỗ cần chạy lại F2 (nếu dừng ở A)
- Danh sách file đã sửa
- Bảng test; kết quả lần chạy đầu (tên test + dòng báo fail, hoặc "mock khớp fe-spec, test không đổi")
- Bảng bằng chứng [Khẳng định | Lệnh | Kết quả]: test của task, typecheck, lint, bộ test chung, grep mock
- Bảng gọi BE thật theo từng luồng (hoặc "chưa gọi BE thật")
- Lỗi đã gặp [Triệu chứng | Nguyên nhân gốc | Bằng chứng | Đã sửa gì] (nếu có)
- Endpoint đã nối; task hết "Chờ API"; endpoint / task bị bỏ qua và lý do
  (chưa có trong fe-spec, Chờ cập nhật FE, task chưa code)
- Chỗ response BE thật khác fe-spec → cần BE xử lý
- Lệnh user cần chạy (dev server, gọi BE... không được phép tự chạy)
```

Sau khi chạy: chạy S3 (session mới) cho các task vừa nối; lỗi S3 báo → sửa bằng F3 chế độ sửa lỗi. S3 đạt → tạo PR.
Response thật khác fe-spec → gửi BE, sửa xong chạy lại F4 cho endpoint đó.
