# Cài quy tắc code + review (docs/ai/code-rules.md)

> **Làm gì:** Tạo `docs/ai/code-rules.md`: test trước code sau, xử lý khi test fail, bằng chứng trước khi báo xong  
> **Khi nào chạy:** 1 lần / repo, sau B0 / F0  
> **Ra file:** `docs/ai/code-rules.md` (B3, F3, F4, S3 đọc)

Không phải một bước của flow. Chạy một lần ở mỗi repo có B3 / F3 / F4 / S3: dán nguyên khối prompt dưới đây
vào agent, agent sẽ tạo file `docs/ai/code-rules.md`. Để thành file riêng (không gộp vào `CLAUDE.md`)
nên chỉ các bước code và review mới đọc. Các bước B3, F3, F4, S3 không nhắc lại những quy tắc này.

```
# Cài đặt code-rules

## 1. Input
Không có.

## 2. Xử lý
1. Tạo file docs/ai/code-rules.md (tạo thư mục nếu chưa có) với nguyên văn phần nằm giữa hai dòng
   "===== BẮT ĐẦU =====" và "===== KẾT THÚC =====" bên dưới, không kèm hai dòng đánh dấu.
   Không tóm tắt, không diễn đạt lại.
2. File đã có → thay toàn bộ bằng bản mới.

## 3. Output
File: docs/ai/code-rules.md
Chat: đường dẫn file, số dòng.

===== BẮT ĐẦU =====
# Quy tắc code và review (dev flow)

Áp dụng cho bước B3, F3, F4 (code) và S3 (review dùng làm tiêu chuẩn để xét).

## Test trước, code sau
- Viết test từ tài liệu (api-spec / ui-spec / fe-spec), chạy, thấy fail vì chức năng chưa có, rồi mới code.
  Test pass ngay khi chưa code → test sai, sửa test.
- Trước khi viết mỗi test: nêu được thay đổi nào trong code sẽ làm test đó fail. Không nêu được → test vô dụng.
- Test kiểm tra hành vi thật (response, dữ liệu ghi, thứ hiển thị), không kiểm tra mock được gọi mấy lần.
- "Khung" để test chạy được = chỉ khai báo (route, type, chữ ký hàm, component rỗng) trả "chưa làm".
  Khung không có validate, điều kiện, truy vấn. Test phải fail ở assertion, không fail vì lỗi biên dịch.
- Lỡ viết logic trước test → xoá phần logic đó, viết test, thấy fail, rồi viết lại. Không giữ lại "để tham khảo".
- Test đã pass → mới dọn code (đổi tên, gộp trùng lặp); dọn xong chạy lại, vẫn pass. Không thêm hành vi khi dọn.
- Không skip test, không sửa assertion / cập nhật snapshot cho khớp code sai.
- Tên hoặc mô tả mỗi test chứa mã test case của nó (TCxx / UTxx) để tra ngược từ tài liệu ra test.
- Tài liệu đổi kỳ vọng của một TC / UT, hoặc ghi "Đã huỷ" → sửa / xoá test tương ứng theo tài liệu mới.
  Đây là đổi theo tài liệu, không phải nới assertion; ghi rõ trong chat test nào đổi vì TC / UT nào.

## Khi test fail hoặc gặp lỗi
Làm đủ 4 bước theo thứ tự, không sửa thử:
1. Đọc hết thông báo lỗi và stack trace. Tái hiện bằng một lệnh chạy lại được. Không tái hiện được
   → thu thêm dữ liệu (log), không đoán.
2. Khoanh vùng: xem thay đổi gần nhất (git diff); tìm đoạn code tương tự đang chạy đúng, liệt kê mọi chỗ khác.
   Lỗi đi qua nhiều tầng (route → service → DB, component → store → API) → ghi log giá trị vào/ra ở ranh giới
   từng tầng, chạy một lần để biết hỏng ở tầng nào. Lần ngược từ chỗ lỗi về nơi giá trị sai được tạo ra.
3. Một giả thuyết mỗi lần: "X là nguyên nhân vì Y". Kiểm tra bằng thay đổi nhỏ nhất, một biến mỗi lần.
   Sai → hoàn tác thay đổi thử, lập giả thuyết mới; không chồng thêm sửa lên sửa.
4. Có nguyên nhân gốc (file:dòng) → viết test tái hiện, thấy fail → sửa ở nơi gây ra, không vá ở nơi lộ ra
   → test pass. Gỡ log đã thêm ở bước 2.
- Không che lỗi: không tăng timeout, thêm retry, bắt-rồi-bỏ-qua exception, nới assertion để test xanh.
- Cùng lỗi sửa 3 lần vẫn fail → dừng. Đây thường là thiết kế hoặc tài liệu sai, không phải thiếu một lần sửa nữa:
  báo 3 giả thuyết đã thử, bằng chứng của từng cái, và điều còn chưa hiểu.
- Chat ghi mỗi lỗi một dòng: [Triệu chứng | Nguyên nhân gốc (file:dòng) | Bằng chứng | Đã sửa gì].

## Bằng chứng trước khi báo xong
- Mỗi khẳng định "pass", "xong", "đã sửa", "không ảnh hưởng" phải có lệnh vừa chạy trong lần chạy này
  và kết quả đã đọc. Chat ghi bảng [Khẳng định | Lệnh | Kết quả (số pass / fail, exit code)].
- Kết quả lần chạy trước, chạy một phần, lint pass, "code nhìn đúng" không phải bằng chứng cho "test pass".
- Không viết "chắc là", "có lẽ", "sẽ chạy được". Chưa chạy được → ghi "chưa kiểm tra" + lệnh user cần chạy.
- Test ngoài phạm vi lần này fail → chạy lại đúng test đó trên code chưa có thay đổi của mình (không làm mất
  thay đổi đang có). Vẫn fail → lỗi có sẵn: báo tên test, vẫn được đổi trạng thái, cột Kiểm tra ghi thêm
  "test có sẵn đang fail: <tên>". Hết fail → do mình gây ra → sửa trước khi đổi trạng thái.
- Chỉ đổi trạng thái sang "Đã code" / "Đã sửa" khi có bằng chứng; ghi lệnh + kết quả + ngày vào cột
  "Kiểm tra" của dòng đó trong tài liệu.
===== KẾT THÚC =====
```
