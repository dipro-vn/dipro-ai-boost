# B4 · Viết hướng dẫn gọi API cho FE

> **Làm gì:** Đọc code BE thật → viết tài liệu gọi API (request, response, lỗi, type TS) cho FE  
> **Khi nào chạy:** Sau mỗi nhóm endpoint đã code + review S3 đạt  
> **Ra file:** `docs/specs/<feature>/fe-spec.md`

Sau mỗi lần bước B3 chuyển endpoint sang "Đã code" (test pass) và review S3 đạt.
Endpoint "Dùng lại" (API có sẵn) không qua bước B3 nhưng vẫn phải có trong fe-spec — sẵn sàng ngay từ lần chạy đầu.
Chạy lại nhiều lần theo từng nhóm endpoint — lần sau dùng chế độ cập nhật.

```
# Bước B4

## 1. Input
Bắt buộc:
- Feature: [tên]
- Endpoint: [METHOD /path, ... — hoặc "mặc định": endpoint Đã code / Dùng lại chưa có trong fe-spec
  + endpoint có ghi chú "Chờ cập nhật FE" + endpoint trạng thái Bỏ mà fe-spec chưa ghi "Đã bỏ"]
- Code của các endpoint đó (route, controller, DTO, validate, exception handler);
  endpoint "Dùng lại" → đọc tại file:dòng ghi ở cột Ghi chú của api-spec
- docs/ai/conventions.md
- docs/specs/[tên]/api-spec.md (trạng thái, ghi chú endpoint; đối chiếu contract)
Tuỳ chọn:
- docs/specs/[tên]/spec.md (lấy mã màn hình, R-xx, message lỗi)
- docs/specs/[tên]/fe-spec.md cũ (nếu có → chế độ cập nhật)
- docs/specs/[tên]/review.md (kiểm tra endpoint đã review đạt)

## 2. Xử lý
1. Xử lý endpoint trạng thái "Đã code" hoặc "Dùng lại" trong api-spec. Endpoint trong input
   ở trạng thái Chưa code / Cần sửa → bỏ qua, báo trong chat. Trạng thái Bỏ → xử lý theo bước 8.
   Endpoint "Đã code" chưa có lần review S3 kết luận Đạt trong review.md, hoặc còn RV Nghiêm trọng / Quan trọng
   chưa đóng → bỏ qua, báo (FE không nên nhận contract từ code chưa review). User yêu cầu vẫn viết
   → viết, ghi "chưa review" ở mục endpoint đó trong fe-spec.
   Mỗi màn hình đang viết: mọi endpoint "Dùng lại" mà màn hình đó gọi phải có trong fe-spec,
   kể cả khi không được liệt kê trong input — FE cần đủ danh sách API của màn hình.
2. Đọc code thật của từng endpoint: route, DTO, validate, exception handler.
   Viết từ code, không chép từ api-spec.
3. Đối chiếu với api-spec: code khác → ghi theo code, gom chỗ khác để báo.
   Endpoint "Dùng lại" không có mục chi tiết trong api-spec → viết hoàn toàn từ code hiện có,
   chỉ ghi phần màn hình này dùng (field, lỗi liên quan), không cần liệt kê hết.
4. Map endpoint về màn hình / thao tác theo spec.md.
5. Viết cho người FE: không nhắc tên bảng, service, class backend.
6. JSON mẫu phải khớp đúng tên field và kiểu trong DTO. Không bịa field.
7. Chế độ cập nhật: chỉ thêm/sửa endpoint trong input và các dòng màn hình liên quan;
   giữ nguyên phần còn lại. Endpoint có ghi chú "Chờ cập nhật FE" → viết lại từ code,
   mỗi thay đổi trong ghi chú (ngăn bằng ";") là một dòng "Lịch sử thay đổi" (Đổi contract),
   rồi xoá ghi chú đó trong api-spec.
8. Endpoint trạng thái "Bỏ" mà fe-spec chưa ghi "Đã bỏ": gỡ khỏi bảng "Theo màn hình",
   giữ mục endpoint nhưng ghi "Đã bỏ — feature này không gọi nữa", ghi vào "Lịch sử thay đổi" (Bỏ).
   Đã ghi "Đã bỏ" từ lần trước → bỏ qua, không ghi lịch sử lần nữa.

## 3. Output
File: docs/specs/[tên]/fe-spec.md, cấu trúc:
## 1. Chung — base URL/prefix, header auth, format response thành công,
   format body lỗi, cách phân trang (lấy từ conventions + code)
## 2. Theo màn hình — mỗi màn hình (mã theo spec):
   [Thao tác người dùng | Gọi endpoint | Mới / Có sẵn | Khi nào gọi | Thành công thì làm gì
    (cập nhật UI, gọi lại API nào, chuyển màn hình)]
   Có sẵn = endpoint "Dùng lại" — FE có thể đã tích hợp ở màn hình khác.
## 3. Endpoint — mỗi endpoint:
   ### [METHOD] /path  (ghi "— có sẵn" nếu là endpoint Dùng lại)
   - Request: param/query/body — [Field | Kiểu | Bắt buộc | Ràng buộc FE nên validate trước]
   - Request mẫu (JSON)
   - Response mẫu (JSON) + kiểu dữ liệu TypeScript
   - Lỗi: [Status | Error code | Khi nào | FE xử lý (message hiển thị, field nào báo đỏ, redirect)]
   - Lưu ý: chống bấm hai lần, giá trị null/rỗng, format ngày giờ + timezone, enum
## 4. Kiểu dùng chung — enum, type TypeScript dùng lại giữa các endpoint
## 5. Lịch sử thay đổi — [Ngày | Endpoint | Thêm mới / Đổi contract / Bỏ | Nội dung đổi | FE cần sửa gì]
File: docs/specs/[tên]/api-spec.md — chỉ xoá ghi chú "Chờ cập nhật FE" của endpoint đã cập nhật.

Chat: đường dẫn file, endpoint đã thêm/sửa/bỏ, endpoint "Dùng lại" đã thêm,
endpoint bị bỏ qua (Chưa code / Cần sửa), chỗ code khác api-spec.
```

Sau khi chạy: gửi `fe-spec.md` cho FE (lần cập nhật → chỉ rõ mục "Lịch sử thay đổi").
