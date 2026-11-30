# F1 · Đọc source FE, ghi lại conventions

> **Làm gì:** Đọc code FE hiện có → ghi stack, component, gọi API, form, test, lệnh  
> **Khi nào chạy:** 1 lần / repo FE (chạy lại khi đổi framework / thư viện)  
> **Ra file:** `docs/ai/fe-conventions.md`

Chạy **một lần** mỗi repo FE, trước bước F2. Chỉ chạy lại khi đổi framework, thư viện UI, state, form, test.
FE và BE chung repo → vẫn ghi file riêng, không trộn vào `conventions.md` của BE.

```
# Bước F1

## 1. Input
Bắt buộc:
- Source FE (repo đã có S0 + F0 trong CLAUDE.md)
Tuỳ chọn:
- Phạm vi: [toàn repo / app / module ...]
- docs/ai/fe-conventions.md cũ (nếu có → chế độ cập nhật)

## 2. Xử lý
1. Chọn 2–3 màn hình điển hình (1 danh sách, 1 form tạo/sửa, 1 chi tiết), đọc trọn từ
   route → page → component → state/store → gọi API → validate form → test.
2. Ghi lại convention theo các mục ở phần Output. Mỗi dòng kèm file:dòng;
   không thấy → "không tìm thấy". Chỉ ghi điều thấy trong code, không ghi kiến thức chung.
3. File đã có → chỉ sửa dòng lệch với code, không sửa mục "Quy tắc team".
4. Mục "Quy tắc team": tạo sẵn các dòng, điền đề xuất, gắn (?) để team xác nhận.

## 3. Output
File: docs/ai/fe-conventions.md (dưới 120 dòng), cấu trúc:
## Stack
framework + version, ngôn ngữ, router, state, data fetching/cache, form + validate,
UI kit / design system, CSS (module, tailwind, styled...), i18n, test framework, mock API
## Cấu trúc thư mục
page / component / hook / service / type nằm ở đâu, đặt tên file/component/hook,
màn hình mẫu nên bắt chước
## Component
component dùng chung có sẵn (button, input, table, modal, toast, empty, skeleton...) + file,
quy tắc tách component, props/type, design token (màu, spacing, font, breakpoint) lấy ở đâu
## Gọi API
API client, base URL, gắn token, khai báo type request/response, xử lý body lỗi chung
(toast, redirect 401/403), loading, cache + invalidate sau khi ghi, phân trang
## Form
thư viện, khai báo rule, hiển thị lỗi theo field, map lỗi server vào field, chống submit hai lần
## Route + quyền
khai báo route, guard đăng nhập/role, ẩn/disable theo quyền
## UI chung
trạng thái loading/rỗng/lỗi, format ngày giờ/số/tiền, i18n key + file message, a11y đang làm
## Test
vị trí + đặt tên file test, component test, cách mock API, test mẫu nên bắt chước
## Lệnh
dev, build, typecheck, lint (không --fix), test (1 file / 1 module / toàn bộ)
## Không nhất quán
chỗ các module làm khác nhau → code mới theo module đang sửa
## Quy tắc team
- Agent được tự chạy dev server / mở trình duyệt để so Figma: (?)
- Cách mock API khi BE chưa xong (nếu repo chưa có): (?)
- Agent được gọi BE thật ở đâu (BE local / môi trường AI / dev) + URL: (?)
- Trước khi ghi "Đã code" chạy test: [toàn bộ / module đang sửa] (?)
- Ngôn ngữ message hiển thị:
- Bẫy đã gặp:

Chat: liệt kê các dòng (?) và "không tìm thấy" cần team trả lời.
```

Sau khi chạy: team xác nhận các dòng `(?)`, xoá dấu `(?)`. Bẫy mới → thêm vào "Bẫy đã gặp", không sửa prompt.
