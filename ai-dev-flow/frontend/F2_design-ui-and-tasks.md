# F2 · Thiết kế UI + task + test case (plan FE)

> **Làm gì:** Từ spec + Figma → component, state, form, gọi API, task Txx, test case UTxx  
> **Khi nào chạy:** Mỗi feature, sau khi `spec.md` đã review (không cần chờ BE)  
> **Ra file:** `docs/specs/<feature>/ui-spec.md`

Mỗi feature, sau khi `spec.md` đã review. Không cần chờ BE code xong: task phụ thuộc endpoint
chưa có trong `fe-spec.md` được đánh dấu `Chờ API` — F3 code UI với mock, F4 nối API thật sau.
Chạy lại khi spec đổi (CR / PM trả lời), Figma đổi, hoặc `fe-spec.md` có dòng "Lịch sử thay đổi" mới.

Khác `fe-spec.md` (B4): fe-spec mô tả API cho FE gọi; ui-spec mô tả FE sẽ dựng màn hình thế nào
(component, state, form, gọi API lúc nào, trạng thái UI, task, test case). Đây là plan của nhánh FE; F3 chỉ thực thi theo file này.

```
# Bước F2

## 1. Input
Bắt buộc:
- Feature: [tên]
- docs/specs/[tên]/spec.md (đã review)
- Figma: [link node — hoặc đường dẫn ảnh chụp]
- docs/ai/fe-conventions.md (thiếu → dừng, yêu cầu chạy F1)
- Source FE (để tìm component, route, API client có sẵn)
Tuỳ chọn:
- docs/specs/[tên]/fe-spec.md (chưa có → mọi task gọi API là "Chờ API")
- docs/specs/[tên]/api-spec.md (dùng khi endpoint chưa có trong fe-spec: lấy field, kiểu, error code)
- Phạm vi: [cả feature / màn hình ...]
- docs/specs/[tên]/ui-spec.md cũ (nếu có → chế độ cập nhật)
- Danh sách R / màn hình thay đổi: [dán từ chat bước S1]

## 2. Xử lý
Không viết code.
1. Kiểm tra spec mục 6: Q Mở, Chặn = Có, Ảnh hưởng có UI (Q chưa có cột Ảnh hưởng → coi như có)
   thuộc phạm vi → không dừng cả bước; task phụ thuộc Q đó ghi "Chờ Qxx".
2. Đọc spec mục 2–4 (màn hình, luồng, R-xx Hiệu lực) và Figma (MCP Figma get_design_context,
   get_screenshot nếu có, không thì đọc ảnh). Figma chỉ dùng cho bố cục, component, trạng thái
   hiển thị; nghiệp vụ lấy từ spec. Figma lệch spec / thiếu trạng thái (rỗng, lỗi, đang tải,
   không quyền) → thêm Q (Ảnh hưởng: UI) vào spec.md kèm đề xuất, không tự chọn.
3. Grep source FE: route, page, component dùng chung, hook, type đã có làm được việc cần
   → đánh dấu "Có sẵn" (file:dòng) hoặc "Sửa" (kèm nơi khác đang dùng), không tạo trùng.
   Component mới chỉ tách khi dùng ≥ 2 chỗ hoặc màn hình quá lớn.
4. Mỗi màn hình: dựng cây component, đặt state đúng cấp (local / form / store / server cache)
   theo fe-conventions, map mỗi thao tác trong spec → endpoint trong fe-spec.
   Field / lỗi / kiểu dữ liệu lấy đúng từ fe-spec, không bịa. Endpoint chưa có trong fe-spec
   hoặc fe-spec ghi "Đã bỏ" → task "Chờ API"; field / lỗi lấy từ api-spec, ghi nguồn "api-spec".
   Chưa có cả api-spec → lấy field từ spec mục 2, phần lỗi server ghi "chờ api-spec".
5. Quyết định thiết kế: chỗ có hơn một cách làm hợp lý (state đặt ở đâu, tách hay gộp component,
   sửa component dùng chung hay tạo mới, phân trang / lọc ở client hay server, trang riêng hay modal)
   → ghi 2–3 phương án, đánh đổi của từng cái, phương án chọn + lý do, bám vào cách repo đang làm.
   Chỉ có một cách hợp lý → không ghi.
6. Form: mỗi field → rule validate FE (từ spec R-xx + ràng buộc fe-spec), message,
   lỗi server (error code trong fe-spec) hiển thị ở đâu.
7. Đối chiếu từng R Hiệu lực → màn hình/component nào thể hiện; R chỉ ở BE → ghi "chỉ BE".
8. Chia task nhỏ, mỗi task code + test xong trong một lần chạy F3 (một màn hình hoặc
   một nhóm component). Mỗi task ghi file dự kiến tạo / sửa (đường dẫn theo cấu trúc trong fe-conventions,
   file sửa kèm file:dòng) và thứ task sau dùng lại (tên component, hook, type, props).
   Viết test case UI cho từng task; F3 viết test từ các case này trước khi code.
9. Điểm dễ sót: nêu 5 loại input / tình huống mà spec và Figma ngầm kéo theo nhưng chưa có UT nào chạm tới,
   dễ gặp nhất xếp trước (vd text rất dài, danh sách 0 / 1 / rất nhiều dòng, mạng chậm, mất mạng giữa chừng,
   bấm back / refresh khi đang nhập, mở hai tab, màn hình hẹp, session hết hạn). Mỗi dòng → thêm UT vào
   task tương ứng; chưa rõ kỳ vọng → Q.
10. Tự rà trước khi ghi file, sửa ngay chỗ thiếu:
   - Phủ spec: mỗi màn hình, thao tác, trạng thái ở spec mục 2–3 thuộc một task; mỗi R Hiệu lực có trong ma trận.
   - Nhất quán: tên component, props, type ở task sau khớp task trước và khớp mục 2.
   - Mỗi dòng trong bảng Gọi API và Trạng thái UI có ít nhất một UT.
   - Không còn chỗ ghi "TBD", "xử lý lỗi phù hợp", "tương tự màn hình trên".
11. Chế độ cập nhật: chỉ sửa phần bị ảnh hưởng bởi danh sách R/màn hình thay đổi,
   Figma đổi, hoặc dòng "Lịch sử thay đổi" trong fe-spec chưa có trong mục 7 của ui-spec.
   - Task "Đã code" bị ảnh hưởng → "Cần sửa", ghi rõ đổi gì. Test case của task đó → sửa kỳ vọng /
     thêm UT mới (đánh số tiếp); UT không còn đúng → "Đã huỷ". Cập nhật theo: file dự kiến, thứ task sau dùng,
     mục 8, 9 nếu thay đổi làm chúng không còn đúng.
   - Endpoint đã có trong fe-spec → task "Chưa code" gỡ "Chờ API" (F3 gọi API thật luôn);
     task "Đã code" còn "Chờ API" → giữ nguyên, bước F4 xử lý.
   - Q đã trả lời → gỡ "Chờ Qxx". Màn hình/component bị bỏ → task "Bỏ", không yêu cầu xoá code.
   - ID task (Txx), test case (UTxx) đã cấp không đánh số lại, không xoá.

## 3. Output
File: docs/specs/[tên]/ui-spec.md, cấu trúc:
Dòng đầu: Trạng thái duyệt: Nháp — [ngày], [phần mới / đổi cần duyệt]
## 1. Chung — route mới [Path | Màn hình | Guard/role], layout dùng, state/store dùng chung,
   design token Figma không có trong hệ thống (báo, không tự thêm)
## 2. Component — [Component | Có sẵn (file:dòng) / Sửa / Mới | Dùng ở màn hình | Props | Ảnh hưởng nếu Sửa]
## 3. Màn hình — mỗi màn hình (mã theo spec):
   - Route, quyền, điều kiện vào; Figma node
   - Cây component (thụt đầu dòng), ghi component ở mục 2
   - State: [State | Cấp | Nguồn (API / input / URL) | Giá trị đầu | Khi nào đổi]
   - Form: [Field | Component | Rule FE | Message | Lỗi server map vào | R-xx]
   - Gọi API: [Thao tác | Endpoint (fe-spec) | Khi nào gọi | Đang gọi (loading, disable) |
     Thành công (cập nhật UI, invalidate, chuyển màn hình) | Lỗi → hiển thị]
   - Trạng thái UI: [Trạng thái (rỗng, đang tải, lỗi, không quyền, ...) | Hiển thị | Figma node]
   - Lưu ý: responsive (breakpoint), a11y (focus, phím tắt, label), format ngày/số, i18n key
## 4. Ma trận R → UI — R Hiệu lực → màn hình/component/task, hoặc "chỉ BE"
## 5. Task — [Txx | Màn hình / component | Việc | File dự kiến (tạo / sửa) | Phụ thuộc (Txx, endpoint)
   | Tạo ra cho task sau | Trạng thái | Ghi chú | Kiểm tra]
   Kiểm tra: để trống; F3 / F4 ghi lệnh test + kết quả + ngày khi đổi trạng thái.
   Trạng thái: Chưa code / Đã code / Cần sửa / Bỏ.
   Ghi chú: "Chờ API: <endpoint>" · "Chờ Qxx" · "Cần sửa: <đổi gì>" 
   ("Chờ Qxx" → F3 không code; "Chờ API" → F3 code với mock, F4 nối API thật rồi gỡ)
## 6. Test case UI — [UTxx | Task | Tình huống | Thao tác | Kỳ vọng (hiển thị, API gọi, chuyển màn hình) | R-xx
   | Trạng thái: Hiệu lực / Đã huỷ]
   Mỗi màn hình tối thiểu: hiển thị dữ liệu, rỗng, đang tải, lỗi API, validate sai,
   mỗi error code trong bảng Gọi API, không quyền, bấm hai lần.
## 7. Lịch sử thay đổi — [Ngày | Nguồn (CR / Qxx / Figma / fe-spec dòng ...) | Nội dung | Task bị ảnh hưởng]
## 8. Quyết định thiết kế — [Vấn đề | Phương án + đánh đổi | Chọn | Lý do] (không có → ghi "không có")
## 9. Điểm dễ sót — [# | Input / tình huống | Kỳ vọng hợp lý | UTxx đã thêm / Qxx]
File: docs/specs/[tên]/spec.md — chỉ thêm Q mới (nếu có).

Chat: bảng task, quyết định thiết kế cần leader xem, task "Chờ API" / "Chờ Qxx" / chuyển "Cần sửa", component "Sửa" ảnh hưởng
nơi khác, chỗ Figma lệch spec, R chưa thể hiện trên UI, Q mới, design token thiếu.
```

Sau khi chạy: leader FE review `ui-spec.md` (component, quyết định thiết kế, task, test case) trước khi sang F3,
duyệt xong sửa dòng đầu thành `Trạng thái duyệt: Đã review — tên, ngày`. Q mới → gửi PM, chạy lại S1 → chạy lại F2.
