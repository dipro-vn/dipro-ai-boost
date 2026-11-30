# S2 · Vẽ sơ đồ luồng nghiệp vụ (tuỳ chọn)

> **Làm gì:** Vẽ mỗi luồng trong spec thành một flowchart (Mermaid / archify)  
> **Khi nào chạy:** Sau S1, khi cần sơ đồ — không bắt buộc  
> **Ra file:** `docs/specs/<feature>/diagrams.md`

Mỗi feature, sau khi chạy S1. Chạy lại khi S1 báo luồng thay đổi. Không bắt buộc để sang B2 / F2.

```
# Bước S2

## 1. Input
Bắt buộc:
- Feature: [tên]
- docs/specs/[tên]/spec.md
Tuỳ chọn:
- Công cụ: [archify / Mermaid] (mặc định Mermaid)
- Phạm vi: [cả feature / luồng số ...]
- Danh sách luồng / R thay đổi: [dán từ chat bước S1 — khi chạy lại sau CR / câu trả lời PM]
- docs/specs/[tên]/diagrams.md cũ (nếu có → chế độ cập nhật)

## 2. Xử lý
1. Đọc spec mục 3 (luồng), đối chiếu mục 2 (màn hình, thao tác) và mục 4 (R-xx Hiệu lực).
2. Mỗi luồng một sơ đồ flowchart: điểm bắt đầu (actor, màn hình) → các bước
   người dùng → hệ thống → kết thúc. Điểm rẽ nhánh ghi mã R-xx; nhánh lỗi kết thúc
   bằng message trong R. Chỉ vẽ nghiệp vụ, không vẽ API hay bảng DB.
3. Chỉ vẽ những gì có trong spec. Chỗ spec thiếu (luồng thiếu nhánh lỗi, bước không rõ
   kết quả, R không gắn vào bước nào) → không tự thêm, không sửa spec.md,
   ghi vào danh sách báo trong chat.
4. Công cụ = archify → dùng skill archify. Skill chưa cài → báo trong chat, vẽ bằng Mermaid.
5. Chế độ cập nhật: chỉ vẽ lại luồng thay đổi; luồng bị bỏ khỏi spec → giữ mục,
   ghi "Đã huỷ" kèm nguồn, không xoá.

## 3. Output
File: docs/specs/[tên]/diagrams.md, mỗi luồng một mục:
## Luồng [số]: [tên] — nguồn: spec mục 3.[số] · R liên quan: [R-xx, ...]
   - Mermaid: khối ```mermaid``` ngay trong mục
   - archify: link tới file trong docs/specs/[tên]/diagrams/

Chat:
- Danh sách luồng đã vẽ / vẽ lại / đánh dấu "Đã huỷ"
- Chỗ spec thiếu → đề xuất Q để chạy lại S1
- Công cụ thực tế đã dùng (nếu chọn archify mà phải chuyển sang Mermaid)
```

Sau khi chạy: chỗ spec thiếu → thêm Q, chạy lại S1 → chạy lại S2 cho luồng thay đổi.
