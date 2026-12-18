---
name: usecase-flow
description: Quy tắc viết JSON flow use-case CHO NGƯỜI DÙNG (không phải cho code). Kit-specific extension của flow-file skill. Dùng khi sinh _internal/flows/*.json cho O4 BUSINESS_FLOW. Nếu nguồn là code → vẫn phải vẽ bước theo thao tác người dùng thấy, không vẽ theo từng API.
---

# usecase-flow — quy tắc viết flow use-case

Skill này **mở rộng `flow-file`** (HongDT). `flow-file` chỉ biết render JSON → HTML. Skill này quy định **cách viết JSON đúng**.

Dùng cùng với:
- `.claude/skills/flow-file/scripts/render.py` — render JSON → HTML
- `.claude/skills/system-analyst/scripts/extract-flows-from-code.py` — sinh JSON TỰ ĐỘNG từ code (áp dụng các quy tắc dưới)
- `.claude/skills/system-analyst/scripts/verify-flows.py` — gate kiểm quy tắc

## 手順 (quy trình)

1. Đọc nguồn: code (handler + route), spec, hoặc mô tả người dùng.
2. Xác định actor chính + 1-3 actor phụ.
3. Viết `_internal/flows/<uc-id>.json` theo schema `flow-file`.
4. **Áp dụng "Quy tắc vẽ theo góc nhìn người dùng" bên dưới** (§ bắt buộc, đọc trước khi viết step).
5. Chạy `verify-flows.py` — FAIL → sửa, không render.
6. Render bằng `flow-file/render.py`.

---

## Quy tắc vẽ theo góc nhìn người dùng (feedback 18/12/2026 — bắt buộc)

> **Vì sao cần:** sinh JSON tự động từ API dễ ra flow lặp (1 API → 1 cặp "gửi / xử lý", 2 API cùng verb → 2 bước trông giống nhau). Flow phải mô tả **cái người dùng thấy**, không phải **cái code làm**.

### 1. Bước = thao tác người dùng, không phải API

Mỗi bước của actor người dùng chỉ là **một thao tác họ thực sự thấy hoặc bấm**: mở màn hình, bấm nút, nhập form, xác nhận. **Không biến từng API thành một bước.**

- ❌ "Gửi yêu cầu `/api/bookings`" → "Hệ thống xử lý" → "Gửi yêu cầu `/api/tickets`" → "Hệ thống xử lý"
- ✅ "Xem chi tiết đơn đặt vé" (1 bước, dù phía sau gọi 3 API)

### 2. Gộp nhiều API phía sau 1 thao tác

Nếu một thao tác người dùng kéo theo nhiều lần gọi API liên tiếp phía sau (ví dụ lấy chi tiết `ticket` rồi lấy chi tiết `booking`), chỉ vẽ **MỘT bước người dùng**, rồi:

- **Có phụ thuộc hoặc lỗi riêng:** nếu lần gọi sau phụ thuộc kết quả lần trước, hoặc một trong hai có thể lỗi riêng → vẽ các bước hệ thống **nối tiếp** (s5 → s6 → s8).
- **Độc lập + chỉ dựng 1 màn:** gộp thành **một bước hệ thống** "Lấy chi tiết vé và đặt chỗ" (s5 → s6&8), ghi các bảng liên quan vào dòng `data`.

### 3. Gộp cặp "gửi yêu cầu" + "hệ thống xử lý"

Cặp "người dùng gửi yêu cầu" + "hệ thống xử lý" của **cùng một thao tác** phải **gộp thành một bước**, **trừ khi** có lỗi xảy ra ở giữa hai bước (ví dụ validate ở FE pass, BE validate fail — cần tách để nhánh lỗi gắn đúng chỗ).

- ❌ s2 "Nhập form đặt vé" + s3 "Hệ thống lưu đơn" (khi 2 bước này liền kề, không có lỗi ở giữa)
- ✅ s2 "Nhập form đặt vé và gửi" (data: `bookings.create`)

### 4. Tên đối tượng trong câu, không chỉ ở `data`

Tên đối tượng (ticket, booking, cơ sở, v.v.) phải nằm trong **câu của bước** (ví dụ "Xem chi tiết vé"), **không chỉ** nằm ở dòng `data`.

- ❌ text: "Lấy chi tiết" · data: "bảng `ticket`"
- ✅ text: "Xem chi tiết vé" · data: "trạng thái: `ticket` đọc chi tiết"

Vì hai bước cùng text "Lấy chi tiết" nhìn như bản sao dù khác nghĩa — người đọc không thấy khác nhau ở đâu.

### 5. Rà lại sau khi viết: không được lặp

Sau khi viết JSON, tự rà lại — hai bước có **cùng actor và cùng text**, hoặc bước người dùng lặp lại ngay sau bước hệ thống cùng loại → gộp lại hoặc đổi tên cho khác nhau.

**Nếu nguồn là code (số API lớn):** số bước chính vẫn giữ trong **5–9**, đừng để số API quyết định số bước. 21 API không có nghĩa là 21 bước — nếu người dùng chỉ thấy 4 màn hình (list → detail → form → confirm) thì flow chính 4-5 bước.

---

## Checklist tự rà (chạy trước khi `verify-flows.py`)

- [ ] Mỗi step của actor người dùng là **thao tác người dùng thấy/bấm** (không phải "API call")
- [ ] Không có 2 step liên tiếp cùng `(actor, text)`
- [ ] Mỗi bước có `ref` trỏ code hoặc nguồn
- [ ] Tên entity (vé, đơn, cơ sở…) xuất hiện trong `text`
- [ ] Tổng số step chính: **5–9**
- [ ] Bước hệ thống chỉ tồn tại khi: (a) có lỗi riêng cần gắn vào, hoặc (b) thao tác người dùng kéo theo xử lý dài (thanh toán, gửi mail, sync POS) mà người dùng cần biết

## Khi nào tách bước hệ thống

| Tình huống | Vẽ |
|---|---|
| Form submit → DB write + success | **1 bước người dùng** (data: state change) |
| Form submit → DB write + gửi email + sync POS | **1 bước người dùng → 2 bước hệ thống** (vì có flow bên ngoài có thể fail riêng) |
| Trang detail gọi 3 GET song song dựng UI | **1 bước người dùng → 1 bước hệ thống** gộp (data: liệt kê bảng) |
| Thanh toán → redirect GMO → callback | **1 bước người dùng → 1 bước external → 1 bước hệ thống** (3 chủ thể khác nhau) |

## Reference
- Format JSON: `flow-file/SKILL.md` §Định dạng JSON
- Script enforcement: `extract-flows-from-code.py` tự áp quy tắc 1-3-4 (dedup verb_group, gộp user+system step, entity từ API path)
- Quy tắc 2 và 5: agent tự làm tay khi edit flows[] hoặc viết flow spec
