# S1 · Viết spec nghiệp vụ của feature

> **Làm gì:** Đọc Basic design + Figma → viết spec nghiệp vụ, liệt kê câu hỏi Q gửi PM  
> **Khi nào chạy:** Mỗi feature (BE / FE dùng chung); chạy lại khi PM trả lời hoặc có CR  
> **Ra file:** `docs/specs/<feature>/spec.md`

Mỗi feature, một file `spec.md` cho cả BE và FE. Nhánh nào bắt đầu trước thì chạy; nhánh kia dùng lại.
Chạy lại khi PM trả lời câu hỏi hoặc có CR.

```
# Bước S1

## 1. Input
Bắt buộc:
- Feature: [tên]
- Basic design: [file, mã màn hình / mục]
- Figma: [link node — hoặc đường dẫn ảnh chụp]
Tuỳ chọn:
- CR: [nếu có]
- Câu trả lời PM: [dán nguyên văn — nếu có]
- docs/specs/[tên]/spec.md cũ (nếu có → chế độ cập nhật)
- Feature liên quan đã có: [tên thư mục trong docs/specs/, màn hình / module trong code — nếu có]

## 2. Xử lý
1. Đọc nguồn: basic design là nguồn chính cho nghiệp vụ; Figma là nguồn cho màn hình,
   field, trạng thái hiển thị. Figma dùng MCP Figma (get_design_context, get_screenshot)
   nếu có, không thì đọc ảnh.
2. Feature / CR đụng phần đã có → đọc docs/specs/*/spec.md của feature liên quan và hành vi
   hiện có trong code trước khi ghi Q. Điều tài liệu hoặc code đã trả lời → ghi vào spec là
   hiện trạng (nguồn: spec feature khác / file:dòng), không hỏi lại PM. Chỉ ghi Q khi BD / CR
   mâu thuẫn với hiện trạng hoặc không nói có giữ hiện trạng hay không.
3. Viết mục 1 trước: feature này để làm gì, cho ai, vì sao cần bây giờ, thế nào là thành công;
   phần không làm; và điều sẽ bị coi là thất bại dù chạy đúng spec (vd chậm hơn cách làm tay hiện tại).
   BD không nói lý do / tiêu chí thành công → ghi Q (Chặn = Không), không tự suy ra.
4. Hai nguồn lệch nhau hoặc thiếu → ghi Q, không tự chọn. Mỗi Q ghi:
   - Câu hỏi cụ thể theo tình huống của feature (vd "Đơn đã thanh toán một phần thì huỷ được không?"),
     không hỏi chung chung ("xử lý lỗi thế nào?").
   - Phương án: 2–3 cách xử lý, mỗi cách một dòng kèm hệ quả (đổi gì ở màn hình / API / dữ liệu / công sức),
     và phương án đề xuất + lý do. Chỉ có một cách hợp lý → ghi một đề xuất là đủ.
   - Chặn = Có nếu chưa trả lời thì không chốt được contract API, DB hoặc màn hình
     (field, luật validate, quyền, luồng, trạng thái hiển thị); còn lại Chặn = Không.
   - Ảnh hưởng: API/DB · UI · Cả hai — câu trả lời làm đổi phần nào.
5. Có câu trả lời PM → chép nguyên văn vào mục "Lịch sử thay đổi",
   chuyển Q đã trả lời thành R (nguồn: Qxx), Q đổi trạng thái "Đã trả lời".
6. Có CR → cập nhật màn hình/luồng/R liên quan, ghi nguồn là CR, ghi CR vào "Lịch sử thay đổi".
7. Quy tắc ID khi cập nhật: giữ nguyên số R-xx, Qxx đã có; R/Q mới đánh số tiếp;
   R bỏ đi → không xoá dòng, Trạng thái "Đã huỷ" kèm nguồn.
8. Rà các trường hợp dễ sót: bấm hai lần, hai người sửa cùng lúc, không đủ quyền,
   dữ liệu cũ tạo trước khi có feature, xoá bản ghi đang được tham chiếu,
   giới hạn số lượng/kích thước. Chưa rõ → ghi Q.
9. Chỉ viết nghiệp vụ, không viết API, bảng DB hay component (bước B2, F2 làm).
10. Tự rà trước khi ghi file, sửa ngay chỗ thiếu:
    - Mỗi màn hình / mục của BD trong phạm vi có trong mục 2; mỗi node Figma được đưa có màn hình tương ứng.
    - Mỗi thao tác có kết quả và R liên quan; mỗi nhánh lỗi trong luồng có message.
    - Mỗi R có nguồn; không có R nào do mình tự đặt.
    - Không còn chỗ ghi "TBD", "xử lý sau", "tương tự như trên".

## 3. Output
File: docs/specs/[tên]/spec.md, cấu trúc:
Dòng đầu: Trạng thái duyệt: Nháp — [ngày], [phần mới / đổi cần duyệt]
## 1. Tổng quan — mục tiêu và lý do, actor/role, tiêu chí thành công, phạm vi (làm / không làm),
   điều coi là thất bại, hiện trạng liên quan (nếu có)
## 2. Màn hình — mỗi màn hình (mã theo BD):
   - Field: [Tên | Kiểu | Bắt buộc | Ràng buộc (độ dài, format, min/max) | Mặc định | Nguồn]
   - Thao tác: [Nút/hành động | Điều kiện hiển thị/enable | Kết quả | R liên quan]
   - Trạng thái: rỗng, đang tải, lỗi, không có quyền
## 3. Luồng — mỗi luồng đánh số: các bước người dùng → hệ thống, nhánh lỗi
## 4. Luật nghiệp vụ — [R-xx | Nội dung | Khi vi phạm (message) | Nguồn: BD mục / Figma node / Qxx / CR
   / hiện trạng (file:dòng) | Trạng thái: Hiệu lực / Đã huỷ]
## 5. Dữ liệu — thực thể nghiệp vụ và thuộc tính cần lưu (tên nghiệp vụ, chưa phải bảng)
## 6. Câu hỏi — [Qxx | Câu hỏi | Phương án + hệ quả | Đề xuất | Chặn: Có/Không | Ảnh hưởng: API/DB / UI / Cả hai
   | Trạng thái: Mở/Đã trả lời]
## 7. Lịch sử thay đổi — [Ngày | Loại: Trả lời PM / CR | Nội dung nguyên văn | R/màn hình bị ảnh hưởng]

Chat:
- Cách hiểu: 5–8 dòng tóm tắt feature bằng lời của mình (ai dùng, để làm gì, luồng chính, điểm khác
  hiện trạng), kết thúc bằng "Chỗ nào hiểu sai?" — để user sửa trước khi leader review
- Q còn mở (ghi rõ Q nào Chặn = Có và ảnh hưởng API/DB hay UI)
- Chỗ BD và Figma lệch nhau; chỗ BD / CR mâu thuẫn hiện trạng
- Chế độ cập nhật: danh sách R / màn hình / luồng mới, sửa, huỷ so với bản trước
  (dán vào input bước S2, B2, F2)
```

Sau khi chạy: đọc mục "Cách hiểu" trong chat, sai → nói lại, chạy lại S1. Gửi Q cho PM → dán câu trả lời, chạy lại S1 → leader review spec, duyệt xong sửa dòng đầu thành `Trạng thái duyệt: Đã review — tên, ngày`.
BE: hết Q mở có `Chặn = Có` ảnh hưởng API/DB mới sang B2. FE: sang F2 được ngay, task phụ thuộc Q chặn được gắn `Chờ Qxx`.
