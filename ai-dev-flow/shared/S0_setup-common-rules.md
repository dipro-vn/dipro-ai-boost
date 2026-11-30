# S0 · Cài quy tắc chung vào CLAUDE.md

> **Làm gì:** Cài khối `# Dev flow` vào `CLAUDE.md` / `AGENTS.md` — quy tắc mọi bước đều theo  
> **Khi nào chạy:** 1 lần / repo, trước B0 / F0  
> **Ra file:** Mục `# Dev flow` trong `CLAUDE.md`

Chạy một lần ở mỗi repo dùng flow, **trước** B0 / F0: dán nguyên khối prompt dưới đây vào agent,
agent sẽ thêm mục `# Dev flow` vào `CLAUDE.md` / `AGENTS.md`. Cũng có thể tự copy tay phần giữa hai dòng đánh dấu.
Mọi bước (S1–S3, B1–B4, F1–F4) không nhắc lại những quy tắc này.

- Repo BE: S0 → B0 → code-rules. Repo FE: S0 → F0 → code-rules. BE và FE chung repo: S0 → B0 → F0 → code-rules.
- Agent chỉ đọc `CLAUDE.md` lúc mở session: cài xong phải **mở session mới** rồi mới chạy bước tiếp theo.

```
# Bước S0 — cài đặt

## 1. Input
Bắt buộc:
- File quy tắc của repo: [CLAUDE.md — hoặc AGENTS.md]
- Ngôn ngữ chat: [tiếng Việt]

## 2. Xử lý
1. Đọc file quy tắc của repo. Chưa có → tạo mới.
2. Thêm nguyên văn phần nằm giữa hai dòng "===== BẮT ĐẦU =====" và "===== KẾT THÚC =====" bên dưới
   vào cuối file đó, không kèm hai dòng đánh dấu. Không tóm tắt, không diễn đạt lại.
   Dòng "- Ngôn ngữ chat: [...]" trong khối → ghi ngôn ngữ ở Input.
3. File đã có mục "# Dev flow" → thay nội dung mục đó bằng bản mới; không tạo mục thứ hai.
4. Gộp, không thay thế: không xoá, không viết lại, không rút gọn quy tắc đang có trong file.
   Quy tắc đang có mâu thuẫn với khối mới → không tự chọn; liệt kê trong chat để team quyết.
5. Kiểm tra bằng git diff: chỉ có dòng thêm (trừ phần thay mục cũ ở bước 3).

## 3. Output
File: file quy tắc của repo — có mục "# Dev flow" ở cuối file.
Chat: đường dẫn file, số dòng đã thêm, quy tắc mâu thuẫn (nếu có), bước tiếp theo: B0 (repo BE) / F0 (repo FE), rồi code-rules.

===== BẮT ĐẦU =====
# Dev flow

### 1. Input
Bắt buộc:
- Ngôn ngữ chat: [tiếng Việt]
Mỗi bước có phần Input riêng. Thiếu input bắt buộc → dừng, hỏi; không tự đoán.

### 2. Xử lý
Khối này áp dụng cho mọi bước. Bước B1–B4 theo thêm khối "Backend flow"; bước F1–F4 theo thêm
khối "Frontend flow". Bước S1, S2 chỉ theo khối này. Bước S3 theo thêm khối của nhánh đang review.
Chat bằng ngôn ngữ ở trên.

Tài liệu mỗi feature nằm ở docs/specs/<feature>/, BE và FE dùng chung:
  spec.md (S1) [→ diagrams.md (S2)]
  BE: spec.md → api-spec.md (B2) → test + code (B3) → fe-spec.md (B4)
  FE: spec.md + Figma → ui-spec.md (F2) → test + code UI (F3) → nối API thật (F4)
  review.md (S3) — kết quả review sau mỗi lần B3 / F3 / F4
Output bước trước là nguồn sự thật của bước sau.
Repo BE và FE tách riêng → thư mục này phải giống nhau ở hai repo (copy/link);
mỗi file chỉ sửa ở repo của bước sinh ra nó rồi đồng bộ sang repo kia.

- Chỉ làm bước được giao. Việc ngoài phạm vi → báo, không tự làm.
- Kết luận về code phải kèm file:dòng. Chưa đọc thì không khẳng định.
- Thiếu thông tin nghiệp vụ → không tự đặt; ghi câu hỏi Qxx kèm đề xuất vào spec.md.
- ID (mã màn hình, R-xx, Qxx, TCxx, Txx, UTxx, RVxx) đã cấp thì không đánh số lại, không xoá.
- Quyết định user chốt trong chat → ghi vào file tài liệu của bước đó. Không ghi vào memory.
- Lint chỉ chạy chế độ kiểm tra (không --fix) trên file đã sửa.
- Không đọc secret (.env, credential, token). Không commit/push nếu không được yêu cầu.

Code và review (bước B3, F3, F4, S3): đọc docs/ai/code-rules.md trước khi làm — test trước code sau,
cách xử lý khi test fail, bằng chứng trước khi báo xong. Thiếu file này → dừng, yêu cầu copy từ dev-flow.

Cổng duyệt: spec.md, api-spec.md, ui-spec.md có dòng đầu file "Trạng thái duyệt: ...".
- Bước sinh ra file (S1, B2, F2) mỗi lần ghi nội dung → đặt "Trạng thái duyệt: Nháp — <ngày>, <phần mới / đổi cần duyệt>".
  Chỉ người duyệt được sửa thành "Trạng thái duyệt: Đã review — <tên>, <ngày>"; agent không tự ghi "Đã review".
- Bước dùng file làm input ghi "(đã review)" → kiểm tra dòng này trước tiên. Không phải "Đã review" → DỪNG,
  báo file nào chưa duyệt. File cũ chưa có dòng này → hỏi user đã duyệt chưa; user xác nhận → thêm dòng theo lời user.
- Không đổi dòng này khi chỉ cập nhật sổ trạng thái (trạng thái endpoint / task, cột Kiểm tra, ghi chú Chờ...),
  thêm Q mới, hoặc ghi quyết định user vừa chốt trong chat.
- docs/ai/conventions.md / fe-conventions.md còn dòng "(?)" ở mục bước đang dùng → báo ngay đầu chat, không tự chọn.
- Tài liệu sinh từ bản flow cũ thiếu mục / cột mà bước đang cần (Nhóm code, Test case, Kiểm tra, Ảnh hưởng...)
  → báo, đề xuất chạy lại bước sinh ra nó ở chế độ cập nhật; không tự điền thay.

### 3. Output
- Kết quả chính ghi vào file đúng đường dẫn phần Output của từng bước.
- File đã có → cập nhật, giữ nguyên phần ngoài phạm vi lần chạy này.
- Chat chỉ gồm: đường dẫn file đã ghi/sửa, tóm tắt ngắn, các mục phần Output
  của bước yêu cầu báo (Q mở, chỗ lệch, bảng bằng chứng, lệnh user cần chạy...).
- Dừng giữa chừng → nói rõ dừng ở đâu, vì sao, cần user làm gì để chạy tiếp.
===== KẾT THÚC =====
```
