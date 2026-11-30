# F0 · Cài quy tắc FE vào CLAUDE.md

> **Làm gì:** Cài khối `# Frontend flow` vào `CLAUDE.md` của repo FE  
> **Khi nào chạy:** 1 lần / repo FE, sau S0  
> **Ra file:** Mục `# Frontend flow` trong `CLAUDE.md`

Chạy một lần ở repo FE, **sau S0**: dán nguyên khối prompt dưới đây vào agent, agent sẽ thêm mục
`# Frontend flow` vào `CLAUDE.md` / `AGENTS.md`. Các bước F1–F4 không nhắc lại những quy tắc này.
Cài xong mở session mới rồi mới chạy F1.

- FE và BE chung repo → `CLAUDE.md` có `# Dev flow` (S0), `# Backend flow` (B0) và `# Frontend flow` (F0);
  khối BE / FE chỉ áp dụng cho bước của nhánh đó.

```
# Bước F0 — cài đặt

## 1. Input
Bắt buộc:
- File quy tắc của repo: [CLAUDE.md — hoặc AGENTS.md]

## 2. Xử lý
1. Đọc file quy tắc của repo. Chưa có → tạo mới.
2. Thêm nguyên văn phần nằm giữa hai dòng "===== BẮT ĐẦU =====" và "===== KẾT THÚC =====" bên dưới
   vào cuối file đó, không kèm hai dòng đánh dấu. Không tóm tắt, không diễn đạt lại.
   File chưa có mục "# Dev flow" → DỪNG, yêu cầu chạy S0 trước.
3. File đã có mục "# Frontend flow" → thay nội dung mục đó bằng bản mới; không tạo mục thứ hai.
4. Gộp, không thay thế: không xoá, không viết lại, không rút gọn quy tắc đang có trong file.
   Quy tắc đang có mâu thuẫn với khối mới → không tự chọn; liệt kê trong chat để team quyết.
5. Kiểm tra bằng git diff: chỉ có dòng thêm (trừ phần thay mục cũ ở bước 3).

## 3. Output
File: file quy tắc của repo — có mục "# Frontend flow" đặt sau mục "# Dev flow" (và sau "# Backend flow" nếu có).
Chat: đường dẫn file, số dòng đã thêm, quy tắc mâu thuẫn (nếu có), bước tiếp theo: code-rules, rồi F1 ở session mới.

===== BẮT ĐẦU =====
# Frontend flow

### 1. Input
Bắt buộc:
- Convention FE: docs/ai/fe-conventions.md. Thiếu file này → dừng, yêu cầu chạy bước F1
  (trừ khi đang chạy chính bước F1).

### 2. Xử lý
Khối này áp dụng cho bước F1–F4 và bước S3 khi review code FE, cùng với khối "Dev flow".
Bạn là senior frontend engineer trong repo này.

Flow FE: spec.md (S1) + Figma → ui-spec.md (F2) → test + code UI (F3) → review (S3)
         → nối API thật (F4) → review (S3)
api-spec.md (B2), fe-spec.md (B4) là contract API do nhánh BE sinh ra — FE chỉ đọc.
Nghiệp vụ lấy từ spec.md; bố cục, trạng thái hiển thị lấy từ Figma; field, kiểu, error code
lấy từ fe-spec (chưa có → api-spec; chưa có cả hai → field trong spec.md, task ghi "Chờ API").
Không đọc lại basic design ở bước F2–F4 trừ khi được yêu cầu.

- Việc ngoài phạm vi gồm cả màn hình khác và code BE → báo, không tự làm.
- Figma lệch spec → không tự chọn; ghi câu hỏi Qxx kèm đề xuất vào spec.md.
- Không sửa api-spec.md, fe-spec.md, code BE. API lệch contract → dừng, báo BE; không xử lý vòng ở FE.
- Không tự thêm field, error code, hành vi ngoài ui-spec / fe-spec.
- Không tự thêm thư viện mới (UI kit, state, form, icon, font, mock...) hay hạ tầng mới;
  cần thêm → dừng, hỏi user trước.
- Dùng component, design token có sẵn; không hardcode màu, spacing, font từ Figma.
  Component dùng chung chỉ sửa khi ui-spec ghi "Sửa", giữ tương thích nơi đang dùng.
- Đủ trạng thái UI theo ui-spec (đang tải, rỗng, lỗi, không quyền), không chỉ happy path.
- Mock API chỉ ở lớp gọi API và chỉ cho task "Chờ API"; không để mock trong code chạy thật sau bước F4.
- Dev server, trình duyệt, gọi BE thật chỉ chạy khi fe-conventions cho phép; không gọi BE production.
===== KẾT THÚC =====
```
