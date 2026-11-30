# F3 · Code UI: test trước → code (mock API nếu BE chưa xong)

> **Làm gì:** Code từng màn hình theo ui-spec, viết test trước; API chưa có thì dùng mock; cũng dùng để sửa lỗi  
> **Khi nào chạy:** Mỗi màn hình, mỗi lần 1 PR  
> **Ra file:** Test, code UI; trạng thái task trong `ui-spec.md`

Mỗi lần một nhóm task nhỏ trong `ui-spec.md` (khuyến nghị: 1 màn hình / lần, mỗi lần một PR). Test viết trước, code sau.
Cũng dùng để sửa lỗi FE: phát hiện từ review (S3) hoặc bug không làm đổi ui-spec.

```
# Bước F3

## 1. Input
Bắt buộc:
- Feature: [tên]
- Task: [T01, T02, ... — hoặc "mọi task trạng thái Chưa code / Cần sửa, không có ghi chú Chờ Qxx"]
- docs/specs/[tên]/ui-spec.md (đã review)
- docs/ai/fe-conventions.md, docs/ai/code-rules.md
- Figma: [link node các màn hình của task — hoặc đường dẫn ảnh chụp]
Tuỳ chọn:
- docs/specs/[tên]/fe-spec.md (bắt buộc khi có task gọi API không ghi chú "Chờ API" — gọi API thật luôn)
- docs/specs/[tên]/api-spec.md (bắt buộc khi có task "Chờ API" — lấy contract + JSON mẫu làm mock)
- docs/specs/[tên]/spec.md (tra R-xx, message)
- Sửa lỗi: [RVxx trong docs/specs/[tên]/review.md — hoặc mô tả bug + cách tái hiện]
- Ghi chú: [giới hạn phạm vi — nếu có]

## 2. Xử lý
Lọc task: chỉ làm task "Chưa code" / "Cần sửa", không có ghi chú "Chờ Qxx",
task phụ thuộc đã "Đã code". Task khác trong input → bỏ qua, báo trong chat.
Thiếu file contract mà task cần (fe-spec / api-spec ở trên) → bỏ qua task đó, báo.
Input phủ nhiều hơn một màn hình → chỉ làm màn hình đầu tiên chưa xong theo thứ tự task, báo phần còn lại cho lần chạy sau.
api-spec dùng làm mock đang "Nháp" → vẫn làm, báo trong chat "mock theo contract chưa duyệt".
Task có ghi chú "Chờ API" vẫn làm, nhưng gọi API qua mock (C.1); bước F4 nối API thật sau.

Chế độ sửa lỗi (có input "Sửa lỗi"): làm trên task của lỗi đó dù đang "Đã code".
- Trước khi sửa, kiểm tra từng lỗi trên code thật (file:dòng). Phát hiện review sai hoặc sửa sẽ làm hỏng
  chỗ khác → không sửa; RVxx → "Phản biện" kèm lý do + file:dòng để S3 / leader chốt. Lỗi mô tả chưa rõ
  → hỏi lại trước khi làm bất cứ lỗi nào.
- Bước B: mỗi lỗi một test tái hiện, chạy thấy fail. Bước C: tìm nguyên nhân theo code-rules,
  sửa đúng nguyên nhân, không sửa gì khác. Bước D, E như thường, thêm ở D: tạm bỏ phần vừa sửa → test
  tái hiện phải fail lại → khôi phục → pass.
- Bước F: không đổi trạng thái task; RVxx trong review.md → "Đã sửa" kèm tên test và cột Kiểm tra.
- Lỗi phải đổi ui-spec mới sửa được → DỪNG, báo chạy lại F2; lỗi do API → báo BE, không xử lý vòng ở FE.
- ui-spec đang "Nháp" (đang chờ duyệt một thay đổi khác) → không tự dừng; báo, hỏi user có sửa lỗi ngay không.

Bước A — Chuẩn bị
1. Đọc màn hình mẫu trong fe-conventions, code theo đúng pattern (thư mục, state,
   gọi API, form, style). ui-spec lệch code hiện có (component "Có sẵn" không như mô tả,
   route đã tồn tại...) → dừng, báo.
2. Task "Cần sửa" → chỉ sửa phần ghi trong cột Ghi chú.
3. Đọc Figma node của từng màn hình / trạng thái UI ghi trong ui-spec (MCP Figma
   get_design_context, get_screenshot nếu có, không thì đọc ảnh) để lấy chi tiết bố cục,
   khoảng cách, kiểu chữ, icon. Figma khác ui-spec (thêm/bớt field, thao tác, trạng thái)
   → không tự theo Figma; dừng task đó, báo, đề xuất chạy lại F2.

Bước B — Viết test trước
1. Đọc dòng task trong mục 5 ui-spec (file dự kiến, thứ dùng từ task trước). Lập bảng test vào chat:
   lấy UTxx của task trong mục 6 ui-spec, thêm case thiếu (ghi "mới"). Kỳ vọng lấy từ ui-spec, không từ code.
   Mỗi dòng trong bảng "Trạng thái UI" của màn hình (đang tải, rỗng, lỗi, không quyền...) phải có một test
   dựng đúng trạng thái đó và kiểm tra thứ người dùng thấy.
2. Viết test theo test mẫu trong fe-conventions; mock API bằng JSON mẫu trong fe-spec
   (task "Chờ API": JSON mẫu trong api-spec). Test kiểm tra thứ hiển thị và thao tác của người dùng
   (text, trạng thái nút, điều hướng, request gửi đi), không kiểm tra state nội bộ hay chi tiết cài đặt.
   Cần khung để test chạy được → chỉ khai báo type, chữ ký hàm gọi API, component rỗng (xem code-rules).
3. Chạy các test vừa viết: phải fail ở assertion vì chức năng chưa có. Ghi vào chat tên test + dòng báo fail.
   - Fail vì lý do khác (import, cú pháp, cấu hình) → sửa cho tới khi fail đúng lý do.
   - Task "Cần sửa": test của phần thay đổi fail, test cũ của task vẫn pass.

Bước C — Code UI
1. Type request/response và hàm gọi API: đúng tên field, kiểu, error code trong fe-spec.
   Không thêm field ngoài fe-spec. Đã có type/hàm cho endpoint "có sẵn" → dùng lại.
   Task "Chờ API": type + hàm gọi API theo contract trong api-spec, hàm trả dữ liệu mock
   lấy từ JSON mẫu của api-spec, dùng cách mock trong fe-conventions.
   - Mock chỉ nằm ở lớp gọi API; component, state không biết đang dùng mock.
   - Endpoint chưa có contract trong api-spec (Chờ Qxx, chưa chạy B2) → bỏ qua task, báo.
   - Repo chưa có cách mock → dừng, hỏi user; không tự thêm thư viện.
2. Component: dùng component ở mục 2 ui-spec; "Mới" → đặt theo fe-conventions;
   "Sửa" → giữ tương thích nơi đang dùng.
3. Màn hình: dựng đúng cây component, state, form, bảng Gọi API, trạng thái UI của ui-spec.
   Chú ý:
   - Đủ trạng thái: đang tải, rỗng, lỗi, không quyền — không chỉ happy path.
   - Đang gọi API → disable nút / chống bấm hai lần; ghi xong → invalidate / gọi lại theo ui-spec.
   - Lỗi server theo error code → hiển thị đúng field/toast/redirect trong ui-spec.
   - Màu, spacing, font, breakpoint lấy từ design token; không hardcode giá trị Figma.
   - Text hiển thị qua i18n (nếu repo dùng). Semantic HTML, label, điều hướng bàn phím.
4. Code buộc phải khác ui-spec / fe-spec → DỪNG, báo chỗ khác + lý do + đề xuất.
   - Khác ui-spec: user chốt sửa → cập nhật ui-spec và UTxx liên quan, ghi "đổi ở bước F3, ngày, lý do".
   - Khác fe-spec (API trả khác, thiếu field): không tự xử lý vòng ở FE; báo để BE chạy lại B2/B3/B4.

Bước D — Kiểm tra
1. Chạy test của task lần này → phải pass hết. Fail → xử lý theo code-rules;
   sửa code, không sửa kỳ vọng.
2. Chạy typecheck → lint → bộ test theo "Quy tắc team" trong fe-conventions (toàn bộ / module;
   chưa ghi → toàn bộ), theo quyền trong fe-conventions. Test khác fail → báo tên test,
   kể cả khi không do lần này gây ra; do lần này gây ra → sửa.
3. Đối chiếu từng dòng của task trong ui-spec (state, form, bảng Gọi API, trạng thái UI)
   → file:dòng trong code + UTxx. Dòng nào chưa có code hoặc chưa có test → bổ sung (test trước).
4. File đã tạo / sửa khác "File dự kiến" của task → ghi lý do vào chat; tên component / hook / type
   task sau sẽ dùng khác ui-spec → cập nhật dòng task.

Bước E — So với Figma (khi fe-conventions cho phép chạy dev server)
Mở màn hình, chụp từng trạng thái UI trong bảng "Trạng thái UI" của ui-spec, so với Figma node tương ứng.
Ghi bảng vào chat: [Màn hình | Trạng thái | Figma node | Ảnh chụp | Khớp / Lệch (lệch gì)].
Lệch → sửa, chụp lại; không sửa được (thiếu token, component hạn chế) → ghi vào danh sách báo.
Không được phép chạy → ghi "chưa so Figma", đưa lệnh + danh sách trạng thái cần user tự kiểm tra.

Bước F — Cập nhật trạng thái
Bước D pass → trong bảng task của ui-spec, chuyển task sang "Đã code", xoá ghi chú "Cần sửa",
cột Kiểm tra ghi "<lệnh test> → <số pass>/<tổng>, <ngày>; Figma: đã so / chưa so".
Task "Chờ API" → vẫn chuyển "Đã code", giữ ghi chú "Chờ API: <endpoint>" (F4 gỡ).
Test case "mới" ở bước B → thêm vào mục 6 ui-spec (UTxx đánh số tiếp).
Test chưa pass hoặc chưa chạy được → giữ nguyên trạng thái và ghi chú.

## 3. Output
File:
- Test
- Code UI (type, hàm gọi API, component, màn hình, route) theo pattern trong fe-conventions
- docs/specs/[tên]/ui-spec.md — trạng thái task, test case mới, phần user đã chốt đổi ở C.4
- docs/specs/[tên]/review.md — trạng thái RVxx (chỉ chế độ sửa lỗi)

Chat:
- Danh sách file đã sửa
- Bảng test; kết quả lần chạy đầu (tên test + dòng báo fail)
- Bảng bằng chứng [Khẳng định | Lệnh | Kết quả]: test của task, typecheck, lint, bộ test chung; test khác đang fail (nếu có)
- Bảng so Figma theo từng trạng thái UI (hoặc "chưa so Figma")
- Lỗi đã gặp [Triệu chứng | Nguyên nhân gốc | Bằng chứng | Đã sửa gì] (nếu có)
- R chưa có test
- Task chuyển "Đã code" (ghi rõ task còn "Chờ API" → đang dùng mock, chờ F4); task bị bỏ qua và lý do (Chờ Qxx, phụ thuộc chưa xong, thiếu fe-spec / api-spec)
- Chỗ lệch Figma chưa sửa được
- Chỗ fe-spec khác API thật → cần BE xử lý
- Lệnh user cần chạy (dev server, test... không được phép tự chạy)
```

Sau khi chạy: chạy S3 (session mới) cho các task vừa code. S3 đạt → tạo PR, reviewer so màn hình với Figma.
Task còn "Chờ API" → khi BE xong B3 + B4 cho endpoint đó, chạy F4 để nối API thật.
