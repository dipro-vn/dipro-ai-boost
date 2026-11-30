# Dev flow · BE + FE

Hai flow cùng một khung: **base → conventions → spec → plan → test + code → review**.
Bước spec dùng chung một file; từ bước plan trở đi mỗi nhánh đi riêng.

```
Flow BE:  S0 + B0 Base → B1 Conventions (1 lần) → S1 Spec ⇄ PM [→ S2 Sơ đồ luồng]
          → B2 API spec (contract + DB + test case) → B3 Migration + Test + Code → S3 Review → B4 FE spec

Flow FE:  S0 + F0 Base → F1 Conventions (1 lần) → S1 Spec ⇄ PM [→ S2 Sơ đồ luồng]
          → F2 UI spec (component + task + test case) → F3 Test + Code UI → S3 Review
          → F4 Nối API thật (khi F3 + BE B3/B4 đều xong) → S3 Review
```

| Giai đoạn | Flow BE | Flow FE |
|---|---|---|
| Chuẩn bị (1 lần / repo) | S0 + B0, B1 | S0 + F0, F1 |
| Hỏi rõ + thiết kế nghiệp vụ | S1 (+ S2) | S1 (+ S2) — cùng một `spec.md` |
| Lập plan | B2 → `api-spec.md` | F2 → `ui-spec.md` |
| Test trước, code sau | B3 | F3, F4 |
| Review ở session mới | S3 | S3 |
| Bàn giao | B4 → `fe-spec.md` cho FE | PR |

Mã bước = chữ cái nhánh (S = dùng chung, B = backend, F = frontend) + số thứ tự. Tên file = mã bước + việc prompt làm:
`0` = cài đặt 1 lần · `1` = đọc conventions 1 lần · `2` = plan · `3` = code · `4` = bàn giao / nối API.

```
shared/    S0_setup-common-rules.md     cài quy tắc chung vào CLAUDE.md        (1 lần / repo)
           setup-code-rules.md          cài docs/ai/code-rules.md               (1 lần / repo)
           S1_write-feature-spec.md     viết spec nghiệp vụ → spec.md           (mỗi feature)
           S2_draw-flow-diagram.md      vẽ sơ đồ luồng → diagrams.md            (tuỳ chọn)
           S3_review-code.md            review code ở session mới → review.md   (sau mỗi lần code)
backend/   B0_setup-be-rules.md         cài quy tắc BE vào CLAUDE.md            (1 lần / repo BE)
           B1_scan-be-conventions.md    đọc source BE → conventions.md          (1 lần / repo BE)
           B2_design-api-and-db.md      thiết kế API + DB + test case → api-spec.md
           B3_code-api-test-first.md    migration → test trước → code API
           B4_write-api-guide-for-fe.md viết hướng dẫn gọi API → fe-spec.md
frontend/  F0_setup-fe-rules.md         cài quy tắc FE vào CLAUDE.md            (1 lần / repo FE)
           F1_scan-fe-conventions.md    đọc source FE → fe-conventions.md       (1 lần / repo FE)
           F2_design-ui-and-tasks.md    thiết kế UI + task + test case → ui-spec.md
           F3_code-ui-test-first.md     test trước → code UI (mock API nếu BE chưa xong)
           F4_connect-real-api.md       thay mock bằng API thật
slides.html                             bài trình bày cả hai nhánh BE + FE
guide.html                              hướng dẫn 3 trang: tên file · sơ đồ · cách chạy
```

Đầu mỗi file có 3 dòng tóm tắt: **Làm gì · Khi nào chạy · Ra file**.

## Sơ đồ dùng các file

```mermaid
flowchart TD
  subgraph SETUP["① Cài đặt — 1 lần / repo, xong mở session mới"]
    S0["S0_setup-common-rules"] --> B0["B0_setup-be-rules"] & F0["F0_setup-fe-rules"]
    B0 & F0 --> CR["setup-code-rules"]
    CR --> B1["B1_scan-be-conventions<br/>→ conventions.md"] & F1["F1_scan-fe-conventions<br/>→ fe-conventions.md"]
  end
  subgraph FEATURE["② Mỗi feature — dùng chung"]
    S1["S1_write-feature-spec<br/>→ spec.md"] <-->|Q / câu trả lời| PM((PM))
    S1 -.tuỳ chọn.-> S2["S2_draw-flow-diagram<br/>→ diagrams.md"]
  end
  B1 & F1 --> S1
  S1 -->|leader duyệt| B2
  S1 -->|leader duyệt| F2
  subgraph BE["③ Nhánh BE"]
    B2["B2_design-api-and-db<br/>→ api-spec.md"] -->|leader duyệt| B3["B3_code-api-test-first<br/>mỗi nhóm endpoint"]
    B3 --> RB{"S3_review-code<br/>→ review.md"}
    RB -->|Cần sửa: RVxx| B3
    RB -->|Đạt → PR| B4["B4_write-api-guide-for-fe<br/>→ fe-spec.md"]
  end
  subgraph FE["④ Nhánh FE — chạy song song với BE"]
    F2["F2_design-ui-and-tasks<br/>→ ui-spec.md"] -->|leader duyệt| F3["F3_code-ui-test-first<br/>mỗi màn hình, mock API"]
    F3 --> RF{"S3_review-code"}
    RF -->|Cần sửa: RVxx| F3
    RF -->|Đạt → PR| F4["F4_connect-real-api<br/>bỏ mock"]
    F4 --> RF2{"S3_review-code"}
  end
  B2 -. api-spec làm mock .-> F3
  B4 -->|fe-spec.md| F4
  B4 & RF2 --> ALL["S3_review-code · Cả feature → merge"]
```

S1 chỉ chạy một lần cho mỗi feature: nhánh nào bắt đầu trước thì chạy, nhánh kia dùng lại `spec.md`.
Nhánh FE chạy song song với BE ngay sau S1: task cần endpoint chưa có trong `fe-spec.md` được đánh dấu
`Chờ API` — F3 vẫn code UI, gọi API qua mock theo `api-spec.md`. Khi BE xong B3 + B4 cho endpoint đó → chạy F4
để thay mock bằng API thật.

Mỗi prompt chia 3 phần cố định:

1. **Input** — bắt buộc / tuỳ chọn. Thiếu input bắt buộc → agent dừng, hỏi.
2. **Xử lý** — các bước agent làm, theo thứ tự, kèm điểm dừng.
3. **Output** — file ghi ra + nội dung báo trong chat.

Khi dùng: copy nguyên khối prompt (kể cả dòng đầu `# Bước ...` và tiêu đề Input / Xử lý / Output), thay `[...]`
bằng giá trị thật, input tuỳ chọn không dùng thì xoá dòng hoặc ghi `(không có)`.

## Các bước

Dùng chung:

| Bước | Input bắt buộc | Input tuỳ chọn | Output |
|---|---|---|---|
| [S0 Cài quy tắc chung](shared/S0_setup-common-rules.md) | Ngôn ngữ chat, file quy tắc (`CLAUDE.md` / `AGENTS.md`) | — | Mục `# Dev flow` trong `CLAUDE.md` |
| [Cài code-rules](shared/setup-code-rules.md) (cài đặt, không phải bước) | — | — | `docs/ai/code-rules.md`: test trước code sau, xử lý khi test fail, bằng chứng |
| [S1 Viết spec](shared/S1_write-feature-spec.md) | Tên feature, Basic design, Figma | CR, câu trả lời PM, `spec.md` cũ, feature liên quan đã có | `spec.md` |
| [S2 Vẽ sơ đồ luồng](shared/S2_draw-flow-diagram.md) (tuỳ chọn) | Tên feature, `spec.md` | Công cụ (archify / Mermaid), phạm vi, danh sách luồng thay đổi từ S1, `diagrams.md` cũ | `diagrams.md` (+ `diagrams/` nếu dùng archify) |
| [S3 Review code](shared/S3_review-code.md) | Tên feature, loại review (B3 / F3 / F4 / cả feature), phạm vi, diff, tài liệu của bước | `spec.md`, `review.md` cũ | `review.md` |

Flow BE:

| Bước | Input bắt buộc | Input tuỳ chọn | Output |
|---|---|---|---|
| [B0 Cài quy tắc BE](backend/B0_setup-be-rules.md) | File quy tắc (đã có S0) | — | Mục `# Backend flow` trong `CLAUDE.md` |
| [B1 Đọc conventions BE](backend/B1_scan-be-conventions.md) | Source base | Phạm vi module, `conventions.md` cũ | `docs/ai/conventions.md` |
| [B2 Thiết kế API + DB](backend/B2_design-api-and-db.md) | `spec.md`, conventions | Phạm vi màn hình, `api-spec.md` cũ, danh sách thay đổi từ S1 | `api-spec.md`: contract, quyết định thiết kế, thay đổi DB, test case, nhóm code + file dự kiến |
| [B3 Code API, test trước](backend/B3_code-api-test-first.md) | `api-spec.md`, conventions, endpoint / nhóm | `spec.md`, sửa lỗi (RVxx / bug), ghi chú | Migration (nếu cần), unit test, code API, trạng thái endpoint trong `api-spec.md` |
| [B4 Viết hướng dẫn API cho FE](backend/B4_write-api-guide-for-fe.md) | Endpoint cần viết (Đã code / Dùng lại / Chờ cập nhật FE / Bỏ), code, conventions, `api-spec.md` | `spec.md`, `fe-spec.md` cũ | `fe-spec.md`, xoá ghi chú "Chờ cập nhật FE" trong `api-spec.md` |

Flow FE:

| Bước | Input bắt buộc | Input tuỳ chọn | Output |
|---|---|---|---|
| [F0 Cài quy tắc FE](frontend/F0_setup-fe-rules.md) | File quy tắc (đã có S0) | — | Mục `# Frontend flow` trong `CLAUDE.md` repo FE |
| [F1 Đọc conventions FE](frontend/F1_scan-fe-conventions.md) | Source FE | Phạm vi, `fe-conventions.md` cũ | `docs/ai/fe-conventions.md` |
| [F2 Thiết kế UI + task](frontend/F2_design-ui-and-tasks.md) | `spec.md`, Figma, fe-conventions, source FE | `fe-spec.md`, `api-spec.md`, phạm vi, `ui-spec.md` cũ, danh sách thay đổi từ S1 | `ui-spec.md`: component, quyết định thiết kế, task + file dự kiến, test case (+ Q mới trong `spec.md`) |
| [F3 Code UI, test trước](frontend/F3_code-ui-test-first.md) | `ui-spec.md`, fe-conventions, Figma, task | `fe-spec.md` (task gọi API thật luôn), `api-spec.md` (task `Chờ API`), `spec.md`, sửa lỗi (RVxx / bug), ghi chú | Test, code UI (mock cho task `Chờ API`), trạng thái task trong `ui-spec.md` |
| [F4 Nối API thật](frontend/F4_connect-real-api.md) | Endpoint / task (task `Đã code` còn `Chờ API`), `ui-spec.md`, `fe-spec.md`, `api-spec.md`, fe-conventions | `spec.md`, URL BE để gọi thật | Test, code gọi API thật (bỏ mock), gỡ `Chờ API` trong `ui-spec.md` |

Output của bước trước là input của bước sau.

## Tài liệu sinh ra

```
docs/
  ai/code-rules.md         ← copy từ shared/setup-code-rules.md (B3, F3, F4, S3 đọc)
  ai/conventions.md        ← B1
  ai/fe-conventions.md     ← F1
  specs/<feature>/
    spec.md                ← S1  nghiệp vụ: màn hình, luồng, R-xx, Q
    diagrams.md            ← S2  sơ đồ luồng (tuỳ chọn; archify → thêm thư mục diagrams/)
    api-spec.md            ← B2  plan BE: contract BE–FE, bảng trạng thái endpoint (B3 cập nhật),
                                 ma trận R → endpoint, thay đổi DB, test case TCxx
    fe-spec.md             ← B4  hướng dẫn gọi API cho FE, viết từ code thật
    ui-spec.md             ← F2  plan FE: component, state, form, gọi API, trạng thái UI,
                                 task Txx + test case UTxx (F3, F4 cập nhật)
    review.md              ← S3  các lần review, phát hiện RVxx (B3 / F3 cập nhật khi sửa)
```

Repo BE và FE tách riêng → `docs/specs/<feature>/` phải giống nhau ở hai repo (copy/link).
Mỗi file chỉ sửa ở repo của bước sinh ra nó.

## Test trước, review sau

- B3, F3, F4 đều theo thứ tự: viết test từ tài liệu → chạy, thấy fail vì chức năng chưa có → code → chạy lại, pass
  → chạy bộ test chung. Test case đã có sẵn trong plan (TCxx ở `api-spec.md`, UTxx ở `ui-spec.md`) và đã được leader duyệt.
- Chỉ ghi "Đã code" khi vừa chạy test trong lần chạy đó; chat ghi lệnh + kết quả.
- Mỗi test mang mã test case của nó (TCxx / UTxx). Tài liệu đổi kỳ vọng hoặc huỷ một test case → sửa / xoá test đó.
- Mỗi lần B3 chỉ làm một nhóm, mỗi lần F3 chỉ làm một màn hình, kể cả khi input ghi "mọi endpoint / task".
- Khung để test chạy được chỉ gồm khai báo (route, type, chữ ký hàm, component rỗng); lỡ viết logic trước test → xoá, làm lại.
- Mỗi lần đổi trạng thái, cột `Kiểm tra` trong `api-spec.md` / `ui-spec.md` ghi lệnh test + kết quả + ngày.
- Test fail → làm đủ 4 bước trong code-rules (đọc lỗi và tái hiện → khoanh vùng → một giả thuyết mỗi lần → test tái hiện rồi sửa ở gốc).
- Sau mỗi lần B3 / F3 / F4: chạy S3 ở session mới (review nhóm). Còn RV `Nghiêm trọng` / `Quan trọng` đang mở
  → B3 (BE) hoặc F3 (FE) với input `Sửa lỗi: RVxx` → chạy lại S3. Đạt → tạo PR.
  Bước code thấy phát hiện sai → ghi `Phản biện` kèm lý do, S3 / leader chốt.
- Mọi endpoint / task của feature đã xong → chạy S3 loại "Cả feature" trước khi merge: nhất quán giữa các nhóm,
  luồng đi qua nhiều endpoint / màn hình, sổ trạng thái, đồ thừa, toàn bộ bộ test.
- Bug QA báo, không làm đổi contract / ui-spec → vào thẳng B3 / F3 với input `Sửa lỗi: <mô tả>`:
  test tái hiện fail trước, rồi sửa. Bug làm đổi nghiệp vụ hoặc contract → quay lại S1 / B2 / F2.

## Cổng duyệt

`spec.md`, `api-spec.md`, `ui-spec.md` có dòng đầu `Trạng thái duyệt: ...`.

- S1 / B2 / F2 mỗi lần ghi nội dung → đặt `Nháp — ngày, phần cần duyệt`. Agent không tự ghi "Đã review".
- Leader duyệt xong → tự sửa thành `Đã review — tên, ngày`.
- Bước sau (B2, F2 đọc spec; B3 đọc api-spec; F3 đọc ui-spec) thấy chưa "Đã review" → dừng.
- Cập nhật sổ trạng thái, cột Kiểm tra, thêm Q mới không làm đổi dòng này.
- File sinh từ bản flow cũ chưa có dòng này → agent hỏi, user xác nhận thì thêm.

## ID và trạng thái

- ID dùng xuyên suốt: mã màn hình (theo BD), luật `R-xx`, câu hỏi `Qxx`, test case BE `TCxx`,
  task FE `Txx`, test case FE `UTxx`, phát hiện review `RVxx`.
  Đã cấp thì không đánh số lại, không xoá; bỏ thì ghi "Đã huỷ". ID mới đánh số tiếp.
- Q có cột `Chặn: Có/Không` và `Ảnh hưởng: API/DB / UI / Cả hai`.
  - BE: còn Q mở có `Chặn = Có` ảnh hưởng API/DB → chưa được sang B2
    (trừ Q đã gắn `Chờ Qxx` cho endpoint — xem bên dưới).
  - FE: F2 không dừng; task phụ thuộc Q chặn ảnh hưởng UI được gắn `Chờ Qxx`.
- Trạng thái endpoint trong `api-spec.md`:
  - `Chưa code` → (B3) `Đã code`
  - Spec đổi làm endpoint đã code phải sửa → (B2) `Cần sửa` → (B3) `Đã code` + ghi chú `Chờ cập nhật FE` → (B4) gỡ ghi chú
  - `Dùng lại`: không cần code, nhưng B4 vẫn viết vào fe-spec. Phải đổi hành vi → (B2) loại `Sửa`, `Chưa code`
    → (B3) `Đã code` + `Chờ cập nhật FE` → (B4) gỡ ghi chú
  - `Bỏ`: feature không gọi nữa, không tự xoá code → (B4) ghi "Đã bỏ" trong fe-spec (một lần)
- Ghi chú `Chờ cập nhật FE`: B3 ghi cho endpoint loại `Sửa` / từ `Cần sửa` / đổi ở C.3,
  cộng dồn (`A; B`) không ghi đè; B4 ghi mỗi thay đổi một dòng lịch sử rồi gỡ.
  Chỉ endpoint loại `Mới` code lần đầu không có ghi chú này.
- Ghi chú `Chờ Qxx` (B2 ghi khi thêm Q chặn): B3 không code endpoint đó cho tới khi B2 gỡ.
  Chạy lại B2 khi Q đó còn mở → không dừng, giữ nguyên các endpoint đó.
- Endpoint loại `Sửa` (API dùng chung): B2 tìm nơi khác đang gọi; đổi không tương thích ngược → dừng.
- Thay đổi DB trong `api-spec.md`: (B2) `Chưa migrate` → (B3) `Đã migrate`. Dòng đã migrate không sửa;
  cần đổi thêm → dòng mới.
- Trạng thái task trong `ui-spec.md`: `Chưa code` → (F3) `Đã code`; spec / Figma / fe-spec đổi → (F2) `Cần sửa`
  → (F3) `Đã code`; màn hình bị bỏ → `Bỏ`. Ghi chú `Chờ Qxx` → F3 không code, F2 gỡ khi Q đã trả lời.
  Ghi chú `Chờ API: <endpoint>` → F3 code với mock, task vẫn `Đã code` và giữ ghi chú → (F4) nối API thật, gỡ ghi chú.
  Task chưa code mà endpoint đã có trong fe-spec → F2 gỡ ghi chú, F3 gọi API thật luôn (không cần F4).
- Trạng thái RV trong `review.md`: `Mở` → (B3 / F3 chế độ sửa lỗi) `Đã sửa` → (S3 chạy lại) `Đã xác nhận`;
  bước code cho là phát hiện sai → `Phản biện` → (S3) `Rút lại` hoặc `Mở` lại;
  team chốt không sửa → `Không sửa` kèm lý do.

## Cách dùng

Flow BE:

1. Chạy S0, rồi B0, rồi code-rules: mỗi file dán nguyên khối prompt vào agent. Kết quả: `CLAUDE.md` có mục
   `# Dev flow`, `# Backend flow` (quy tắc đang có như comment/JSDoc được giữ nguyên) và có file `docs/ai/code-rules.md`.
   Cài xong mở session mới, vì agent chỉ đọc `CLAUDE.md` lúc mở session.
   Chạy B1 một lần, team xác nhận các dòng `(?)`.
2. Chạy S1 (nếu FE chưa chạy) → đọc mục "Cách hiểu" trong chat, sai thì nói lại → gửi Q cho PM
   → dán câu trả lời, chạy lại S1 → leader review.
   Cần sơ đồ luồng → chạy S2 (không bắt buộc để sang B2).
3. Chạy B2 → leader review contract API, quyết định thiết kế, thay đổi DB, test case.
4. Chạy B3 theo từng nhóm endpoint (trạng thái `Chưa code` / `Cần sửa`).
5. Chạy S3 ở session mới cho nhóm vừa code. Có RV cần sửa → B3 với `Sửa lỗi: RVxx` → S3 lại. Đạt → PR.
6. Chạy B4 cho endpoint `Đã code` đã review đạt (kèm các endpoint `Dùng lại` của màn hình liên quan) → gửi `fe-spec.md` cho FE.
   B4 chạy lại sau mỗi nhóm endpoint, chế độ cập nhật.
   Review PR làm đổi contract sau khi đã chạy B4 → cập nhật api-spec, cộng dồn ghi chú
   `Chờ cập nhật FE` cho endpoint đó, chạy lại B4.
7. Mọi endpoint đã `Đã code` → chạy S3 loại "Cả feature BE" trước khi merge.

Flow FE:

1. Chạy S0, rồi F0, rồi code-rules ở repo FE: mỗi file dán nguyên khối prompt vào agent (chung repo với BE → S0 và
   code-rules chỉ chạy một lần, giữ cả hai mục BE / FE). Cài xong mở session mới. Chạy F1 một lần, team xác nhận các dòng `(?)`.
2. Dùng `spec.md` đã có, hoặc chạy S1 nếu BE chưa chạy. Repo FE riêng → copy/link `docs/specs/<feature>/`.
3. Spec đã review → chạy F2 → leader FE review `ui-spec.md` (component, quyết định thiết kế, task, test case).
4. Chạy F3 theo từng màn hình.
5. Chạy S3 ở session mới cho các task vừa code. Có RV cần sửa → F3 với `Sửa lỗi: RVxx` → S3 lại. Đạt → PR.
6. Sau mỗi lần BE chạy B4 → chạy F4 cho task `Đã code` còn `Chờ API` có endpoint vừa xong → S3 → PR.
   Chạy lại F2 nếu fe-spec có dòng "Lịch sử thay đổi" mới (task bị đổi contract → `Cần sửa`).
7. Mọi task đã `Đã code` và hết `Chờ API` → chạy S3 loại "Cả feature FE" trước khi merge.

Chung:

- Mỗi bước mở session mới: mọi thứ đã nằm trong file.
- Gặp lỗi đặc thù dự án → thêm vào "Bẫy đã gặp" trong conventions, không sửa prompt.

## Khi có CR / PM đổi ý sau khi đã code

1. Chạy S1 với CR → chat báo danh sách R / màn hình thay đổi.
   Có dùng S2 → chạy lại S2 cho các luồng thay đổi.
2. Chạy B2 chế độ cập nhật, dán danh sách đó → endpoint bị ảnh hưởng chuyển `Cần sửa` / `Bỏ`,
   `Dùng lại` cần đổi → `Sửa`; test case và thay đổi DB được cập nhật theo.
3. Leader review phần thay đổi của `api-spec.md`.
4. Chạy B3 cho các endpoint `Cần sửa` / `Chưa code` → S3 → endpoint loại `Sửa` hoặc từ `Cần sửa`
   được ghi chú `Chờ cập nhật FE` (endpoint `Mới` thì không — B4 tự lấy vì chưa có trong fe-spec).
5. Chạy B4 chế độ cập nhật, endpoint "mặc định" → FE xem mục "Lịch sử thay đổi" trong `fe-spec.md`.
6. Chạy F2 chế độ cập nhật (danh sách thay đổi từ S1 + dòng mới trong lịch sử fe-spec) → task bị ảnh hưởng
   `Cần sửa` → chạy F3 → S3.

## Điểm dừng chờ người duyệt

| Bước | Dừng khi |
|---|---|
| Mọi bước | Thiếu input bắt buộc · thiếu `conventions.md` (BE) / `fe-conventions.md` (FE) · tài liệu input chưa `Đã review` · cùng lỗi sửa 3 lần vẫn fail |
| S1 | BD và Figma lệch / thiếu, BD / CR mâu thuẫn hiện trạng → Q · xong spec → user xác nhận "Cách hiểu", leader review |
| S2 | — (chỉ báo chỗ spec thiếu, không sửa spec) |
| B2 | Còn Q mở có `Chặn = Có` ảnh hưởng API/DB chưa gắn `Chờ Qxx` cho endpoint nào · endpoint `Sửa` đổi không tương thích ngược mà nơi khác đang gọi · spec thiếu thông tin để chốt API → Q · xong → review contract + DB + test case |
| B3 | Endpoint có ghi chú `Chờ Qxx` → bỏ qua, báo (không dừng cả bước) · cần đổi DB ngoài mục "Thay đổi DB" đã duyệt · api-spec lệch code hiện có · code buộc phải khác api-spec · lệnh migrate không được phép tự chạy · lỗi cần sửa làm đổi contract / nghiệp vụ |
| S3 | — (không sửa code; kết luận `Cần sửa` → quay lại B3 / F3) |
| B4 | — (chỉ báo chỗ code khác api-spec) |
| F2 | Figma lệch spec → Q (task gắn `Chờ Qxx`, không dừng cả bước) · xong → review |
| F3 | ui-spec lệch code FE hiện có · Figma khác ui-spec (→ chạy lại F2) · code buộc phải khác ui-spec / fe-spec · repo chưa có cách mock API · lỗi cần sửa làm đổi ui-spec |
| F4 | Mock khác fe-spec tới mức phải đổi UI (→ chạy lại F2, F3) · response BE thật khác fe-spec → báo BE (không dừng cả bước) |
