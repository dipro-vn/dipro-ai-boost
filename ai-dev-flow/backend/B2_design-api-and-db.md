# B2 · Thiết kế API + DB + test case (plan BE)

> **Làm gì:** Từ spec → contract API, thay đổi DB, test case TCxx, chia nhóm code  
> **Khi nào chạy:** Mỗi feature, sau khi `spec.md` đã review  
> **Ra file:** `docs/specs/<feature>/api-spec.md`

Mỗi feature, sau khi `spec.md` đã review và không còn Q mở có `Chặn = Có` ảnh hưởng API/DB.
Đây là plan của nhánh BE: contract API, thay đổi DB, test case, thứ tự code. B3 chỉ thực thi theo file này.

```
# Bước B2

## 1. Input
Bắt buộc:
- Feature: [tên]
- docs/specs/[tên]/spec.md (đã review)
- docs/ai/conventions.md
Tuỳ chọn:
- Phạm vi: [cả feature / màn hình ... / luồng ...]
- docs/specs/[tên]/api-spec.md cũ (nếu có → chế độ cập nhật)
- Danh sách R / màn hình thay đổi: [dán từ chat bước S1 — khi chạy lại sau CR / câu trả lời PM]

## 2. Xử lý
Không viết code, không tạo migration.
1. Kiểm tra spec mục 6: còn Q trạng thái Mở, Chặn = Có, Ảnh hưởng có API/DB (Q chưa có cột
   Ảnh hưởng → coi như có) thuộc phạm vi → dừng, liệt kê Q đó.
   Ngoại lệ: Q đã có endpoint gắn ghi chú "Chờ Qxx" trong api-spec → không dừng,
   giữ nguyên các endpoint đó, xử lý tiếp phần còn lại.
2. Liệt kê mọi thao tác ở spec mục 2–3 cần gọi server.
3. Grep code tìm API đã có làm được việc đó → đánh dấu "Dùng lại" hoặc "Sửa"
   (kèm file:dòng), không tạo trùng.
   Endpoint "Sửa" (API dùng chung) → tìm nơi đang gọi: grep code BE, và
   docs/specs/*/api-spec.md, docs/specs/*/fe-spec.md của feature khác.
   Ghi ảnh hưởng vào mục "Ảnh hưởng" của endpoint. Đổi contract không tương thích ngược
   (bỏ/đổi tên field, đổi kiểu, thêm field bắt buộc, đổi status/error code) mà có nơi khác gọi
   → DỪNG, báo user quyết. Phía FE ở repo khác không grep được → ghi "chưa kiểm tra phía FE".
4. Thiết kế endpoint mới/sửa theo format API trong conventions (prefix, response,
   body lỗi, error code, phân trang, auth).
5. Đối chiếu từng R Hiệu lực trong spec → endpoint nào cover; R chỉ xử lý ở FE → ghi lý do.
   R Đã huỷ → bỏ khỏi endpoint và ma trận.
6. Quyết định thiết kế: chỗ có hơn một cách làm hợp lý (endpoint mới hay mở rộng endpoint có sẵn,
   xử lý đồng bộ hay hàng đợi, bảng mới hay thêm cột, khoá lạc quan hay bi quan, tính sẵn hay tính lúc đọc)
   → ghi 2–3 phương án, đánh đổi của từng cái, phương án chọn + lý do, bám vào cách repo đang làm.
   Chỉ có một cách hợp lý → không ghi.
7. Thiết kế DB cho cả feature: tổng hợp dữ liệu mỗi endpoint đọc/ghi (tên nghiệp vụ từ spec mục 5),
   đối chiếu schema hiện tại (model/entity, migration, file schema tổng).
   Đủ rồi → ghi "không đổi DB". Cần đổi → ghi mục "Thay đổi DB":
   - Theo quy tắc đặt tên, khoá chính, soft delete, timestamp trong conventions.
   - Index chỉ thêm cho query mà endpoint thực sự chạy.
   - Bảng đã có dữ liệu: cột mới phải nullable hoặc có default; ghi dữ liệu cũ xử lý thế nào.
8. Viết test case cho từng endpoint mới/sửa vào mục "Test case". Kỳ vọng lấy từ contract vừa viết.
   Mỗi endpoint tối thiểu: thành công, validate sai, không có quyền / không thuộc user,
   không tìm thấy, mỗi lỗi nghiệp vụ trong bảng Lỗi, trùng/đồng thời nếu contract có.
9. Điểm dễ sót: nêu 5 loại input / tình huống mà spec ngầm kéo theo nhưng chưa có TC nào chạm tới,
   dễ gặp nhất xếp trước (vd chuỗi rỗng / toàn dấu cách, giá trị biên, ký tự đặc biệt, danh sách rỗng,
   trang vượt quá, bản ghi đã xoá mềm, múi giờ, gọi lặp khi mạng chậm). Spec không nhắc không có nghĩa
   là được phép hỏng. Mỗi dòng → thêm TC vào endpoint tương ứng; chưa rõ kỳ vọng → Q.
10. Chia nhóm code: mỗi nhóm 1–3 endpoint, code + test xong trong một lần chạy B3 (một PR).
   Nhóm sau chỉ phụ thuộc nhóm trước (vd tạo trước, danh sách/sửa/xoá sau). Mỗi nhóm ghi vào mục "Nhóm code":
   file dự kiến tạo / sửa (đường dẫn theo cấu trúc thư mục trong conventions, file sửa kèm file:dòng),
   thứ dùng lại từ nhóm trước và thứ tạo ra cho nhóm sau (tên hàm / service / DTO, chữ ký).
   Người chạy B3 chỉ đọc nhóm của mình vẫn biết tên và kiểu mà nhóm khác dùng.
11. Chế độ cập nhật: chỉ sửa endpoint bị ảnh hưởng bởi danh sách thay đổi.
   - Endpoint "Đã code" mà contract đổi → chuyển "Cần sửa", ghi rõ đổi gì.
   - Endpoint "Dùng lại" phải đổi hành vi → loại "Sửa", trạng thái "Chưa code",
     viết mục chi tiết như endpoint sửa.
   - Endpoint không còn màn hình nào trong feature gọi → trạng thái "Bỏ", ghi lý do.
     Không yêu cầu xoá code (API có thể đang được nơi khác gọi).
   - Q đã trả lời → gỡ ghi chú "Chờ Qxx" ở endpoint liên quan, cập nhật contract.
   - Thay đổi DB: dòng "Đã migrate" không sửa, không xoá; cần đổi thêm → dòng mới "Chưa migrate".
   - Test case của endpoint bị đổi → sửa kỳ vọng / thêm TC mới (đánh số tiếp); TC không còn đúng → "Đã huỷ".
   - Cập nhật theo cho endpoint bị đổi: dòng của nó trong "Nhóm code" (file, thứ nhóm sau dùng),
     "Quyết định thiết kế" và "Điểm dễ sót" nếu thay đổi làm chúng không còn đúng.
12. Spec thiếu thông tin để chốt API → thêm Q (Chặn = Có, Ảnh hưởng: API/DB) vào spec.md, không tự quyết.
    Endpoint phụ thuộc Q đó → ghi chú "Chờ Qxx" (bước B3 bỏ qua cho tới khi gỡ).
13. Tự rà trước khi ghi file, sửa ngay chỗ thiếu:
    - Phủ spec: mỗi thao tác cần server ở spec mục 2–3 có endpoint; mỗi R Hiệu lực có trong ma trận.
    - Nhất quán: cùng một khái niệm dùng cùng tên field, kiểu, error code ở mọi endpoint; tên hàm / DTO
      trong "Nhóm code" của nhóm sau khớp với nhóm trước.
    - Mỗi dòng trong bảng Lỗi có ít nhất một TC; mỗi cột / bảng trong "Thay đổi DB" có endpoint dùng.
    - Không còn chỗ ghi "TBD", "xử lý lỗi phù hợp", "validate hợp lý", "tương tự endpoint trên".

## 3. Output
File: docs/specs/[tên]/api-spec.md, cấu trúc:
Dòng đầu: Trạng thái duyệt: Nháp — [ngày], [phần mới / đổi cần duyệt]
## Bảng endpoint (đầu file)
   [Method path | Mới / Sửa / Dùng lại | Màn hình | Nhóm | Trạng thái | Ghi chú | Kiểm tra]
   Kiểm tra: để trống; B3 ghi lệnh test + kết quả + ngày khi chuyển "Đã code".
   Trạng thái: Chưa code / Đã code / Cần sửa / Dùng lại / Bỏ. Endpoint mới/sửa → "Chưa code".
   Ghi chú:
   - "Cần sửa" → thay đổi gì · "Dùng lại" → file:dòng · "Bỏ" → lý do
   - "Chờ Qxx" → endpoint chưa chốt, B3 không code (B2 ghi / gỡ)
   - "Chờ cập nhật FE: <thay đổi 1>; <thay đổi 2>" → contract đã đổi, fe-spec chưa cập nhật
     (B3 cộng dồn, B4 gỡ)
## Endpoint — mỗi endpoint mới/sửa:
   ### [METHOD] /path — tên ngắn
   - Dùng ở: màn hình / thao tác (mã theo spec)
   - Auth/role: ai được gọi, kiểm tra bản ghi thuộc user nào
   - Request: path param, query, body — [Field | Kiểu | Bắt buộc | Validate | R-xx]
   - Response thành công: status + JSON mẫu đầy đủ
   - Lỗi: [Status | Error code | Khi nào | R-xx] — chỉ lỗi endpoint này thực sự trả
   - Xử lý: các bước nghiệp vụ theo thứ tự, phần nào trong transaction
   - Đồng thời / gọi lặp: chống trùng, sửa đồng thời (409), idempotent
   - Tác dụng phụ: gửi mail, gọi API ngoài, ghi log (sau commit)
   - Ảnh hưởng (chỉ endpoint Sửa): nơi khác đang gọi (file:dòng / feature), tương thích ngược hay không
## Ma trận R → endpoint — mọi R Hiệu lực trong spec phải có endpoint cover
   hoặc ghi "chỉ FE" kèm lý do
## Quyết định thiết kế — [Vấn đề | Phương án + đánh đổi | Chọn | Lý do] (không có → ghi "không có")
## Dữ liệu — mỗi endpoint đọc/ghi dữ liệu gì (tên nghiệp vụ → bảng/cột)
## Thay đổi DB — "không đổi DB", hoặc:
   [Bảng | Cột/Index | Kiểu | Null | Mặc định | Lý do (endpoint/R) | Dữ liệu cũ | Trạng thái]
   Trạng thái: Chưa migrate → (B3) Đã migrate (kèm tên file migration).
## Test case — [TCxx | Endpoint | Tình huống | Input | Kỳ vọng (status, error code, dữ liệu) | R-xx
   | Trạng thái: Hiệu lực / Đã huỷ]
## Điểm dễ sót — [# | Input / tình huống | Kỳ vọng hợp lý | TCxx đã thêm / Qxx]
## Nhóm code — [Nhóm | Endpoint | File dự kiến (tạo / sửa) | Dùng từ nhóm trước | Tạo ra cho nhóm sau]
File: docs/specs/[tên]/spec.md — chỉ thêm Q mới (nếu có).

Chat: bảng endpoint theo nhóm, quyết định thiết kế cần leader xem, endpoint chuyển "Cần sửa" / "Bỏ" / ghi chú "Chờ Qxx" (nếu có),
ảnh hưởng của endpoint Sửa tới nơi khác, thay đổi DB, R chưa cover, Q mới.
```

Sau khi chạy: leader review `api-spec.md` trước khi sang B3 — contract (đây là contract với FE), quyết định thiết kế, thay đổi DB, test case.
Duyệt xong → leader sửa dòng đầu thành `Trạng thái duyệt: Đã review — tên, ngày`; chưa có dòng này B3 sẽ dừng.
Duyệt file này là duyệt cả thay đổi DB; B3 không hỏi lại.
