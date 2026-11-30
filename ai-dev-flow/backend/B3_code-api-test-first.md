# B3 · Code API: migration → test trước → code

> **Làm gì:** Code từng nhóm endpoint theo api-spec, viết test trước; cũng dùng để sửa lỗi RV / bug  
> **Khi nào chạy:** Mỗi nhóm 1–3 endpoint, mỗi lần 1 PR  
> **Ra file:** Migration, test, code API; trạng thái endpoint trong `api-spec.md`

Mỗi lần một nhóm endpoint trong `api-spec.md` (1–3 endpoint, mỗi lần một PR). Test viết trước, code sau.
Cũng dùng để sửa lỗi: phát hiện từ review (S3) hoặc bug không làm đổi contract.

```
# Bước B3

## 1. Input
Bắt buộc:
- Feature: [tên]
- Endpoint: [METHOD /path, ... — hoặc "Nhóm N" — hoặc "mọi endpoint trạng thái Chưa code / Cần sửa,
  không có ghi chú Chờ Qxx"]
- docs/specs/[tên]/api-spec.md (đã review)
- docs/ai/conventions.md, docs/ai/code-rules.md
Tuỳ chọn:
- docs/specs/[tên]/spec.md (tra R-xx)
- Sửa lỗi: [RVxx trong docs/specs/[tên]/review.md — hoặc mô tả bug + cách tái hiện]
- Ghi chú: [giới hạn phạm vi — nếu có]

## 2. Xử lý
Lọc endpoint: chỉ làm endpoint trạng thái "Chưa code" / "Cần sửa" và không có ghi chú "Chờ Qxx".
Endpoint khác trong input (Chờ Qxx, Đã code, Dùng lại, Bỏ) → bỏ qua, báo trong chat.
Input phủ nhiều hơn một nhóm → chỉ làm nhóm có số nhỏ nhất chưa xong, báo các nhóm còn lại cho lần chạy sau.
Nhóm này dùng thứ của nhóm trước (mục "Nhóm code") mà nhóm trước chưa "Đã code" → dừng, báo.

Chế độ sửa lỗi (có input "Sửa lỗi"): làm trên endpoint của lỗi đó dù đang "Đã code". Bỏ bước A.
- Trước khi sửa, kiểm tra từng lỗi trên code thật (file:dòng). Phát hiện review sai hoặc sửa sẽ làm hỏng
  chỗ khác → không sửa; RVxx → "Phản biện" kèm lý do + file:dòng để S3 / leader chốt. Lỗi mô tả chưa rõ
  → hỏi lại trước khi làm bất cứ lỗi nào.
- Bước B: mỗi lỗi một test tái hiện, chạy thấy fail. Bước C: tìm nguyên nhân theo code-rules,
  sửa đúng nguyên nhân, không sửa gì khác. Bước D như thường, thêm: tạm bỏ phần vừa sửa → test tái hiện
  phải fail lại → khôi phục → pass.
- Bước E: không đổi trạng thái endpoint; RVxx trong review.md → "Đã sửa" kèm tên test và cột Kiểm tra.
  Sửa làm đổi thứ FE nhìn thấy (field, kiểu, status, error code) mà endpoint đã có trong fe-spec
  → cộng dồn ghi chú "Chờ cập nhật FE: <đổi gì>" để B4 cập nhật.
- api-spec đang "Nháp" (đang chờ duyệt một thay đổi khác) → không tự dừng; báo, hỏi user có sửa lỗi ngay không.
- Lỗi phải đổi contract hoặc nghiệp vụ mới sửa được → DỪNG, báo chạy lại B2 (contract) hoặc S1 (nghiệp vụ).

Bước A — Migration
1. Lấy các dòng "Chưa migrate" trong mục "Thay đổi DB" của api-spec mà endpoint lần này cần.
   Không có → ghi "không đổi DB", sang bước B.
2. Đối chiếu schema hiện tại. Cần đổi DB ngoài mục "Thay đổi DB", hoặc mục đó lệch schema hiện tại
   → DỪNG, báo bảng [Bảng | Cột/Index | Kiểu | Null | Mặc định | Lý do]. User duyệt → ghi dòng mới
   (kèm ngày) vào mục "Thay đổi DB" rồi làm tiếp.
3. Tạo migration bằng công cụ trong conventions, có rollback, không khoá bảng lớn.
   Cập nhật model/entity và file schema tổng (nếu repo có).
   Có DB AI (conventions) → reset DB AI, chạy migrate up, rollback, up lại; có seed thì
   chạy trên dữ liệu seed. Lỗi → sửa migration trước khi sang bước B.
   DB khác: chỉ chạy khi conventions cho phép; không thì đưa lệnh cho user.
   Xong → dòng tương ứng trong "Thay đổi DB" chuyển "Đã migrate" kèm tên file migration.

Bước B — Viết test trước
1. Đọc mục "Nhóm code" của nhóm này (file dự kiến, thứ dùng từ nhóm trước) và TCxx Hiệu lực của endpoint
   trong mục "Test case" của api-spec. So với bảng Lỗi và R của endpoint: thiếu case → thêm vào bảng
   trong chat (ghi "mới"). Kỳ vọng lấy từ api-spec, không từ code.
2. Viết test theo bảng, theo test mẫu trong conventions (tầng test, cách mock, fixture).
   Mỗi test kiểm tra response và dữ liệu ghi thật; chỉ mock dịch vụ ngoài.
   Cần khung để test biên dịch được → chỉ khai báo route, DTO, chữ ký hàm (xem code-rules).
3. Chạy các test vừa viết: phải fail ở assertion vì chức năng chưa có. Ghi vào chat tên test + dòng báo fail.
   - Fail vì lý do khác (import, cú pháp, fixture) → sửa cho tới khi fail đúng lý do.
   - Endpoint "Cần sửa": test của phần thay đổi fail, test cũ của endpoint vẫn pass.

Bước C — Code API
1. Đọc feature mẫu trong conventions, code theo đúng pattern (layer, DTO, validate,
   exception, transaction). api-spec lệch code hiện có → dừng, báo.
2. Code đúng contract api-spec: path, field, status, error code. Không thêm field/lỗi
   ngoài spec. Endpoint "Cần sửa" → chỉ sửa phần ghi trong cột Ghi chú. Chú ý:
   - Lấy user từ token, kiểm tra quyền và bản ghi thuộc user đó.
   - Trùng / sửa đồng thời → 409 theo api-spec, không để 500.
   - Nhiều bước ghi → một transaction. Mail, API ngoài → sau commit.
   - List → phân trang, không query trong vòng lặp (N+1).
3. Code buộc phải khác api-spec (ràng buộc kỹ thuật) → DỪNG, báo chỗ khác + lý do + đề xuất.
   User chốt sửa api-spec → cập nhật contract và TCxx liên quan theo đúng quyết định, ghi chú
   "đổi ở bước B3, ngày, lý do". User chốt giữ api-spec → code theo api-spec.

Bước D — Kiểm tra
1. Chạy test của endpoint lần này → phải pass hết. Fail → xử lý theo code-rules;
   sửa code, không sửa kỳ vọng.
2. Chạy build → lint → bộ test theo "Quy tắc team" trong conventions (toàn bộ / module; chưa ghi → toàn bộ),
   theo quyền trong conventions. Test khác fail → báo tên test, kể cả khi không do lần này gây ra;
   do lần này gây ra → sửa.
3. Đối chiếu từng dòng contract của endpoint (field, lỗi, R-xx) → file:dòng trong code + TCxx.
   Dòng nào chưa có code hoặc chưa có test → bổ sung (test trước).
4. File đã tạo / sửa khác "File dự kiến" của nhóm → ghi lý do vào chat; tên hàm / DTO nhóm sau sẽ dùng
   khác api-spec → cập nhật mục "Nhóm code".

Bước E — Cập nhật trạng thái
Bước D pass → trong bảng endpoint của api-spec, chuyển endpoint sang "Đã code", cột Kiểm tra ghi
"<lệnh test> → <số pass>/<tổng>, <ngày>".
Ghi "Chờ cập nhật FE: <thay đổi gì>" (để bước B4 cập nhật fe-spec) khi endpoint:
loại "Sửa", hoặc đi từ "Cần sửa", hoặc đổi contract ở bước C.3.
- Đã có "Chờ cập nhật FE" → cộng dồn: "Chờ cập nhật FE: <cũ>; <mới>", không ghi đè.
- Ghi chú "Cần sửa: ..." → thay bằng "Chờ cập nhật FE: ...".
Chỉ endpoint loại "Mới" code lần đầu → để trống ghi chú.
Test case "mới" ở bước B → thêm vào mục "Test case" của api-spec (TCxx đánh số tiếp).
Test chưa pass hoặc chưa chạy được → giữ nguyên trạng thái và ghi chú.

## 3. Output
File:
- Migration + model/entity + file schema tổng (chỉ khi đổi DB)
- Unit test
- Code API theo pattern trong conventions
- docs/specs/[tên]/api-spec.md — trạng thái endpoint, trạng thái dòng "Thay đổi DB", test case mới,
  phần contract user đã chốt đổi ở bước C.3 (nếu có)
- docs/specs/[tên]/review.md — trạng thái RVxx (chỉ chế độ sửa lỗi)

Chat:
- Thay đổi DB đã migrate, hoặc "không đổi DB"
- Danh sách file đã sửa
- Bảng test case; kết quả lần chạy đầu (tên test + dòng báo fail)
- Bảng bằng chứng [Khẳng định | Lệnh | Kết quả]: test của nhóm, build, lint, bộ test chung; test khác đang fail (nếu có)
- Lỗi đã gặp [Triệu chứng | Nguyên nhân gốc | Bằng chứng | Đã sửa gì] (nếu có)
- R chưa có test
- Chỗ api-spec đã đổi theo quyết định user (nếu có)
- Endpoint chuyển "Đã code" (ghi rõ endpoint nào có "Chờ cập nhật FE") → sẵn sàng cho S3, rồi B4
- Endpoint bị bỏ qua và lý do (Chờ Qxx, sai trạng thái)
- Kết quả migrate up/rollback trên DB AI (nếu có)
- Lệnh user cần chạy trên DB khác (migrate, test... không được phép tự chạy)
```

Sau khi chạy: chạy S3 (session mới) cho các endpoint vừa code. S3 đạt → tạo PR → chạy B4.
