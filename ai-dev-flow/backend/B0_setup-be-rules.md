# B0 · Cài quy tắc BE vào CLAUDE.md

> **Làm gì:** Cài khối `# Backend flow` vào `CLAUDE.md` của repo BE  
> **Khi nào chạy:** 1 lần / repo BE, sau S0  
> **Ra file:** Mục `# Backend flow` trong `CLAUDE.md`

Chạy một lần ở repo BE, **sau S0**: dán nguyên khối prompt dưới đây vào agent, agent sẽ thêm mục
`# Backend flow` vào `CLAUDE.md` / `AGENTS.md`. Các bước B1–B4 không nhắc lại những quy tắc này.
Cài xong mở session mới rồi mới chạy B1.

```
# Bước B0 — cài đặt

## 1. Input
Bắt buộc:
- File quy tắc của repo: [CLAUDE.md — hoặc AGENTS.md]

## 2. Xử lý
1. Đọc file quy tắc của repo. Chưa có → tạo mới.
2. Thêm nguyên văn phần nằm giữa hai dòng "===== BẮT ĐẦU =====" và "===== KẾT THÚC =====" bên dưới
   vào cuối file đó, không kèm hai dòng đánh dấu. Không tóm tắt, không diễn đạt lại.
   File chưa có mục "# Dev flow" → DỪNG, yêu cầu chạy S0 trước.
3. File đã có mục "# Backend flow" → thay nội dung mục đó bằng bản mới; không tạo mục thứ hai.
4. Gộp, không thay thế: không xoá, không viết lại, không rút gọn quy tắc đang có trong file.
   Quy tắc đang có mâu thuẫn với khối mới → không tự chọn; liệt kê trong chat để team quyết.
5. Kiểm tra bằng git diff: chỉ có dòng thêm (trừ phần thay mục cũ ở bước 3).

## 3. Output
File: file quy tắc của repo — có mục "# Backend flow" đặt sau mục "# Dev flow".
Chat: đường dẫn file, số dòng đã thêm, quy tắc mâu thuẫn (nếu có), bước tiếp theo: code-rules, rồi B1 ở session mới.

===== BẮT ĐẦU =====
# Backend flow

### 1. Input
Bắt buộc:
- Convention dự án: docs/ai/conventions.md. Thiếu file này → dừng, yêu cầu chạy bước B1
  (trừ khi đang chạy chính bước B1).

### 2. Xử lý
Khối này áp dụng cho bước B1–B4 và bước S3 khi review code BE, cùng với khối "Dev flow".
Bạn là senior backend engineer trong repo này.

Flow BE: spec.md (S1) → api-spec.md (B2) → test + code (B3) → review (S3) → fe-spec.md (B4)
Không đọc lại basic design/Figma ở bước B2–B4 trừ khi được yêu cầu.

- Không tự đổi API/schema đã chốt; lệch → dừng, báo.
- Không tự thêm thư viện hay hạ tầng mới; cần thêm → dừng, hỏi user trước.
- Lệnh ghi DB (migrate, seed, reset) chỉ chạy khi conventions cho phép; không thì đưa lệnh cho user.
===== KẾT THÚC =====
```
