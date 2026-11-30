# S3 · Review code ở session mới

> **Làm gì:** Agent khác review diff: đúng tài liệu? chất lượng? test có thật?  
> **Khi nào chạy:** Sau mỗi lần B3 / F3 / F4, và 1 lần cho cả feature trước khi merge  
> **Ra file:** `docs/specs/<feature>/review.md`

Hai lúc chạy, đều ở **session mới** (người review chỉ đọc diff và tài liệu, không đọc hội thoại của bước code):

- **Review nhóm**: sau mỗi lần B3 / F3 / F4 báo test pass, trước khi tạo PR.
- **Review cả feature**: khi mọi endpoint / task của feature đã xong, trước khi merge. Tìm lỗi nằm giữa các nhóm
  mà review từng nhóm không thấy.

Chạy lại sau khi sửa lỗi để xác nhận.

```
# Bước S3

## 1. Input
Bắt buộc:
- Feature: [tên]
- Loại review: [B3 / F3 / F4 — hoặc "Cả feature BE" / "Cả feature FE"]
- Phạm vi: [endpoint METHOD /path, ... — hoặc task T01, ... — review cả feature: "toàn bộ"]
- Diff: [nhánh hoặc khoảng commit, vd main...HEAD — hoặc "chưa commit" (thay đổi trong working tree)
  — hoặc danh sách file đã sửa]
- Tài liệu:
  - B3 / Cả feature BE: docs/specs/[tên]/api-spec.md, docs/ai/conventions.md
  - F3: docs/specs/[tên]/ui-spec.md, docs/ai/fe-conventions.md, fe-spec.md (task "Chờ API": api-spec.md)
  - F4 / Cả feature FE: docs/specs/[tên]/ui-spec.md, fe-spec.md, docs/ai/fe-conventions.md
- docs/ai/code-rules.md (tiêu chuẩn về test, xử lý lỗi, bằng chứng)
Tuỳ chọn:
- docs/specs/[tên]/spec.md (tra R-xx; bắt buộc khi review cả feature)
- docs/specs/[tên]/review.md cũ (nếu có → chế độ cập nhật)

## 2. Xử lý
Không sửa code. Không sửa tài liệu nào ngoài review.md.
Không tin báo cáo của bước code: mọi kết luận lấy từ diff, file và lệnh tự chạy.

Kiểm tra trước khi review — không đạt thì DỪNG, báo lý do, không ghi gì vào review.md:
- Bước code đã chạy xong cho phạm vi: B3 → endpoint "Đã code" trong api-spec và cột Kiểm tra đã ghi;
  F3 → task "Đã code" trong ui-spec và cột Kiểm tra đã ghi; F4 → task đã gỡ "Chờ API" của endpoint đó.
  Một phần phạm vi chưa xong → chỉ review phần đã xong, liệt kê phần bị bỏ qua.
  Lần chạy này là để xác nhận sửa lỗi (review.md có RV "Đã sửa" / "Phản biện" trong phạm vi) → không cần điều kiện trên.
- Diff không rỗng và có file thuộc phạm vi. Diff rỗng / không liên quan → kiểm tra thay đổi chưa commit
  (git status); vẫn không có → hỏi lại khoảng commit.
- Cả feature: còn endpoint / task chưa xong → báo danh sách, hỏi user có review phần đã xong không.

1. Đọc diff và các file liên quan đủ để hiểu. Chỉ review phần nằm trong diff.
2. Kết luận 1 — Đúng tài liệu. Từng dòng contract của endpoint / task trong phạm vi → code file:dòng
   → Đủ / Thiếu / Khác / Thừa (code làm thêm ngoài tài liệu).
   - B3: path, field, kiểu, status, error code, auth + quyền trên bản ghi, transaction,
     đồng thời / gọi lặp, tác dụng phụ; migration khớp mục "Thay đổi DB".
   - F3: cây component, state, rule form, bảng Gọi API, trạng thái UI; mock chỉ ở lớp gọi API.
   - F4: type khớp fe-spec, không còn mock trong code chạy thật, map error code → UI.
3. Kết luận 2 — Chất lượng.
   - Test: mỗi TCxx (B3) / UTxx (F3, F4) Hiệu lực trong phạm vi có test mang mã đó; kỳ vọng của test khớp tài liệu;
     không còn test của TC / UT "Đã huỷ";
     test kiểm tra hành vi thật, không chỉ kiểm tra mock; bỏ đoạn code được test thì test có fail không
     (đọc assertion để trả lời); R chưa có test.
   - Code theo conventions của nhánh và code-rules: sai pattern, N+1, thiếu kiểm tra quyền, nuốt lỗi, che lỗi
     (retry / timeout / bắt-rồi-bỏ-qua), hardcode, code thừa, trùng lặp.
   - Chỉ nêu vấn đề có file:dòng và hậu quả cụ thể; không nêu sở thích style mà conventions không quy định.
4. Chạy test của phạm vi một lần (theo quyền trong conventions) để xác nhận kết quả bước code đã báo;
   so với cột "Kiểm tra" trong tài liệu. Không được phép chạy → ghi "chưa xác nhận test", đưa lệnh cho user.
5. Review cả feature — làm thêm:
   - Ma trận R (api-spec / ui-spec): mọi R Hiệu lực có code + test; R Đã huỷ không còn code.
   - Nhất quán giữa các nhóm: cùng một khái niệm dùng cùng tên field, kiểu, error code, format lỗi,
     cách phân trang; hàm / component trùng chức năng do các nhóm viết riêng.
   - Luồng trong spec mục 3 đi qua nhiều endpoint / màn hình: đi từng bước, đầu ra bước trước có đủ
     cho đầu vào bước sau không.
   - Sổ trạng thái: không còn endpoint / task "Chưa code", "Cần sửa", "Chờ Qxx", "Chờ API",
     "Chờ cập nhật FE"; dòng "Thay đổi DB" đều "Đã migrate"; RV cũ không còn "Mở" / "Đã sửa" chưa xác nhận.
   - Đồ thừa: mock trong code chạy thật, log debug, TODO, code bị comment, file không dùng.
   - Chạy toàn bộ bộ test (theo quyền trong conventions).
6. Xếp mức độ theo hậu quả khi lên production, không theo việc tài liệu có nhắc tới hay không:
   - Nghiêm trọng: sai contract / nghiệp vụ, mất hoặc hỏng dữ liệu, lỗ hổng quyền
   - Quan trọng: thiếu trường hợp, thiếu test, sai conventions sẽ gây lỗi về sau
   - Nhỏ: còn lại
7. Vấn đề do tài liệu sai (api-spec / ui-spec thiếu hoặc mâu thuẫn), không phải do code
   → vẫn ghi RV, cột Vấn đề ghi "tài liệu", đề xuất chạy lại B2 / F2.
8. Điều không xét được từ diff (hành vi phụ thuộc môi trường, dữ liệu thật, hiển thị thực tế, hiệu năng)
   → không đoán; ghi vào mục "Chưa xét được" kèm cách kiểm tra.
9. Chế độ cập nhật:
   - RV "Đã sửa" trong phạm vi → kiểm tra lại đúng chỗ đó và test tái hiện → "Đã xác nhận", hoặc mở lại kèm lý do.
   - RV "Phản biện" (bước code cho rằng phát hiện sai) → đọc lý do, kiểm tra lại code: đúng → "Rút lại";
     vẫn thấy lỗi → "Mở" kèm bằng chứng bổ sung, báo để leader chốt.
   - Phần diff mới review như bước 2–6. RV mới đánh số tiếp.

## 3. Output
File: docs/specs/[tên]/review.md, cấu trúc:
## Lần review — [Ngày | Loại | Phạm vi | Diff | Đúng tài liệu: Đạt / Chưa | Chất lượng: Đạt / Chưa
   | Test: lệnh → pass / fail / chưa xác nhận | Kết luận: Đạt / Cần sửa]
   Đạt = cả hai kết luận Đạt và mọi RV Nghiêm trọng / Quan trọng trong phạm vi đã đóng
   (Đã xác nhận / Rút lại / Không sửa). RV còn Mở, Đã sửa chưa xác nhận, Phản biện chưa chốt → Cần sửa.
## Phát hiện — [RVxx | Loại | Endpoint / Task | Mức độ | file:dòng | Vấn đề | Tài liệu (mục api-spec / ui-spec, R-xx)
   | Trạng thái: Mở / Đã sửa / Đã xác nhận / Phản biện / Rút lại / Không sửa (lý do, ai chốt) | Kiểm tra]
## Chưa xét được — [Lần review | Điều chưa xét | Cách kiểm tra]

Chat: hai kết luận, bảng RV mới và RV vừa đổi trạng thái, mục "Chưa xét được", chỗ tài liệu sai cần
chạy lại B2 / F2, bảng bằng chứng (lệnh test đã chạy + kết quả).
```

Sau khi chạy: còn RV Nghiêm trọng / Quan trọng đang Mở → chạy B3 (BE) hoặc F3 (FE) với input `Sửa lỗi: RVxx`
→ chạy lại S3. Kết luận Đạt → tạo PR (review nhóm) hoặc merge (review cả feature). RV Nhỏ: team quyết sửa hay ghi "Không sửa".
Mục "Chưa xét được" → người review PR kiểm tra tay.
