---
name: flow-file
description: Tạo file HTML sơ đồ luồng (swimlane) gồm luồng chính + các trường hợp bất thường và cách xử lý, từ một file JSON mô tả luồng. Dùng được cho BẤT KỲ dự án nào (không phụ thuộc repo). Dùng khi người dùng nói "tạo file flow", "vẽ flow", "sơ đồ luồng", "swimlane", "luồng bình thường và bất thường", "flow diagram", "フロー図を作って".
---

# flow-file — tạo file sơ đồ luồng cho dự án bất kỳ

Skill tự chứa: chỉ cần Python 3 (không thư viện ngoài, không mạng). Kết quả là 1 file HTML/luồng: tab "luồng chính" (swimlane có số bước, nút ⚠ ở bước có sự cố) và tab "bất thường" (mỗi sự cố: nơi xảy ra → sự cố → xử lý → kết cục), bảng tổng hợp, chuyển ngôn ngữ, dark mode.

## Thông tin cần có (nếu thiếu thì HỎI người dùng, không đoán)
1. **Luồng nào** (tên/mục tiêu) và **tài liệu nguồn** (spec, ticket, code, ghi chú) để đọc.
2. **Các bên tham gia** (mỗi bên 1 lane: người dùng, vận hành, hệ thống, dịch vụ ngoài…).
3. **Ngôn ngữ**: 1 ngôn ngữ hay 2 (mỗi câu là mảng `["ngôn ngữ 1","ngôn ngữ 2"]`; nếu chỉ 1 ngôn ngữ thì viết chuỗi thường). Mặc định theo ngôn ngữ người dùng đang dùng.
4. **Nơi xuất file** (mặc định `flow-diagrams/` ở gốc dự án).

## Nguyên tắc
- **Không tự suy đoán.** Điều gì tài liệu không nói rõ thì hỏi người dùng, không tự điền. Hỏi gọn, mỗi lần một nhóm câu, kèm lựa chọn gợi ý (dùng AskUserQuestion nếu có).
- Mỗi nội dung trong flow phải có nguồn: tài liệu (`ref`) hoặc "xác nhận bởi <người dùng> <ngày>".

## Các bước
1. **Đọc tài liệu nguồn**, rồi **hỏi lại về luồng chính (happy case) trước khi vẽ**: trình bày bản hiểu của bạn (các bên, các bước theo thứ tự, trạng thái dữ liệu đổi ở đâu, điểm bắt đầu/kết thúc) và các chỗ chưa rõ (thứ tự, ai làm, điều kiện bắt đầu, kết quả cuối). Chờ người dùng xác nhận hoặc sửa. Luồng chính rút còn 5–9 bước, mỗi bước = "ai làm gì" 1 dòng.
2. **Tìm sự cố (unhappy case)** cho từng bước, rà theo các loại: `error` lỗi nhập, `external` lỗi dịch vụ ngoài, `cancel` hủy, `timeout` quá hạn, `permission` thiếu quyền/điều kiện, `data` dữ liệu sai/lệch, `duplicate` thao tác trùng; thêm góc nhìn tester: biên (hạn chót, ngưỡng), trạng thái (thao tác lặp, đã ở trạng thái cuối, kẹt giữa chừng), đồng thời, lỗi từng phần/không rõ kết quả, ảnh hưởng đến báo cáo và hệ thống phía sau, phạm vi (trường hợp giống nhưng ngoài luồng này), thông báo/ghi log/audit.
3. **Hỏi cách xử lý chung (common) cho sự cố, một lần cho cả luồng**, trước khi hỏi chi tiết từng case. Ví dụ các điểm chung cần chốt: sự cố hiển thị cho ai và hiển thị thế nào; có cho thử lại không và ai được thử lại; có ghi log/lịch sử không; thông báo cho ai (kênh nào); quy tắc khi không rõ kết quả; trạng thái dữ liệu có bị đổi khi lỗi không; khi nào dừng hẳn và chuyển cho người xử lý thủ công. Tài liệu đã nói thì chỉ xác nhận lại; chưa nói thì hỏi.
4. **Hỏi chi tiết xử lý từng case** (chỉ những case khác với quy tắc chung hoặc quy tắc chung chưa bao phủ): ai phát hiện → ai làm gì theo thứ tự → kết thúc thế nào (`return:<id bước>` quay lại luồng chính, hoặc `end`) → dữ liệu/trạng thái sau cùng. Chia case thành hai nhóm khi trình bày:
   - **Nhóm A, tài liệu nguồn đã nói**: đề xuất thêm vào flow kèm `ref`, người dùng chỉ cần duyệt.
   - **Nhóm B, nguồn chưa nói**: KHÔNG tự vẽ. Hỏi người dùng; trả lời xong mới thêm (nguồn: "xác nhận bởi người dùng"); chưa trả lời được thì để trong `tbd`.
5. Viết `flows/<id>.json` từ các nội dung đã xác nhận (xem `examples/order_example.json`; định dạng ở dưới). Có thể cho người dùng xem bản nháp trước khi render nếu thay đổi lớn.
6. Render:
   ```bash
   python3 <thư mục skill>/scripts/render.py <flow.json> --out flow-diagrams
   python3 <thư mục skill>/scripts/index.py <thư mục JSON> flow-diagrams   # tùy chọn: trang mục lục nhiều flow
   ```
7. Kiểm tra bằng ảnh chụp (Chrome headless: `chrome --headless --no-sandbox --screenshot=out.png --window-size=1300,900 file://…/<id>.html`); chữ bị cắt/mũi tên chồng thì rút ngắn câu.
8. Báo cáo ngắn: đường dẫn file / số bước / số sự cố (bao nhiêu case thêm từ bước phân tích) / các điểm còn `tbd`.

## Định dạng JSON
```json
{"id":"…","title":["JA","VI"],"goal":["…","…"],"source":"nguồn",
 "actors":[{"id":"a","name":["…","…"]}],
 "main":{"steps":[{"id":"s1","actor":"a","text":["…","…"],"data":["trạng thái: A→B","…"]}]},
 "exceptions":[{"id":"e1","at":"s1","kind":"error|external|cancel|timeout|permission|data|duplicate",
   "trigger":["sự cố","…"],"trigger_actor":"a","steps":[{"actor":"a","text":["xử lý","…"]}],
   "result":"return:s1 | end","result_text":["kết cục","…"],"ref":"nguồn","tbd":["điểm chưa rõ","…"]}]}
```
Mỗi câu nên ngắn (≈24 ký tự CJK / 48 ký tự Latin); dài thì tách bước.

## Ghi chú
- Nhãn giao diện cố định trong `render.py` là JA/VI; muốn ngôn ngữ khác thì sửa các chuỗi nhãn trong `render.py` (tìm `l-ja`/`l-vi`).
- Tuân theo quy ước riêng của dự án (CLAUDE.md…) khi chọn nơi lưu file và có commit hay không.
- Cài đặt: giải nén rồi copy thư mục `flow-file/` vào `~/.claude/skills/` (dùng cho mọi dự án) hoặc `<dự án>/.claude/skills/` (chỉ dự án đó). Cần Python 3; không cần cài thêm gì khác.
- Thử nhanh: `python3 scripts/render.py examples/order_example.json --out /tmp/out` rồi mở `/tmp/out/order_example.html`.
