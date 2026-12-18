# O4 — Business Flow Skill (feedback 17/12/2026 — code-derived flows)

> **Thay toàn bộ cách vẽ cũ.** Flow giờ trích **trực tiếp từ handler code** (không phải viết tay).
> Mỗi business = N use-case; mỗi use-case = 1 flow.json (schema HongDT) → 1 HTML riêng.
> `BUSINESS_FLOW.html` giờ là **index page** gom các use-case thành bảng + card.

**Companion:**
- **Skill `usecase-flow`** (`.claude/skills/usecase-flow/SKILL.md`) — **BẮT BUỘC đọc** trước khi edit flow JSON. Quy tắc viết step theo góc nhìn người dùng (feedback 18/12/2026, chống lặp API → step).
- Skill `flow-file` (`.claude/skills/flow-file/`) — HongDT render.py (chuẩn schema + HTML)
- `.claude/skills/system-analyst/scripts/extract-flows-from-code.py` — đọc handler code → flow.json (đã áp quy tắc 1, 3, 4 của usecase-flow)
- `.claude/skills/system-analyst/scripts/build-business-flow-index.py` — build `BUSINESS_FLOW.html` index
- Script cũ `build-o4-html.py` (template `BusinessFlow.html`) — **DEPRECATED**, giữ cho CR/legacy

## DOR
- [ ] `_internal/Inventory.md` tồn tại
- [ ] `_internal/recon/code/REPO-01/api-seed.csv` + `fe-api-calls.csv` + `fe-routes.json` tồn tại (`scan-repo.py` đã chạy)
- [ ] Repo source tồn tại (để đọc handler trực tiếp)

## DOD
- [ ] `_internal/flows/<uc-id>.json` (N file, schema HongDT: `main.steps[]` + `exceptions[]`, mỗi step/exception có `ref` trỏ code)
- [ ] `04_Flow/<uc-id>.html` (N file, render từ flow.json qua `flow-file/scripts/render.py`)
- [ ] `04_Flow/BUSINESS_FLOW.html` = index page (bảng tổng + cards gom theo business)
- [ ] Mỗi step trong flow.json có `ref` dạng `src/pages/api/...#L<line>` (verify bằng self-check)
- [ ] Self-check văn phong PASS (không còn thuật ngữ technical trong `text[]`)

---

## §1 Workflow — 4 bước SEQUENTIAL

```
Bước 1: Trích flow từ code (TỰ ĐỘNG — không viết tay)
  python3 extract-flows-from-code.py <repo> \
      --api-seed <recon>/api-seed.csv \
      --fe-api-calls <recon>/fe-api-calls.csv \
      --fe-routes <recon>/fe-routes.json \
      --out _internal/flows
  → Mỗi module (admin/tenants, bookings, auth...) → 1 flow.json
  → Steps từ: FE route trigger → API handler chain → Prisma call → response
  → Exceptions từ: res.status(4xx|5xx), throw Error, auth middleware check

Bước 2: Self-check (chặn flow quá thô)
  - Mỗi flow phải có ≥ 3 steps + ≥ 1 exception (hoặc note "không có error path")
  - Mỗi step phải có `ref` trỏ code (src/pages/api/...#L<line>) HOẶC "fe-routes.json"
  - Text không được chứa /api/..., table name raw, throw/return keyword

Bước 3: Render từng flow → HTML
  for j in _internal/flows/*.json:
      python3 .claude/skills/flow-file/scripts/render.py $j --out 04_Flow

Bước 4: Build BUSINESS_FLOW.html = index
  python3 build-business-flow-index.py _internal/flows 04_Flow --system <name>
  → bảng tổng (biz · use-case · actor · #steps · #exceptions · source)
  → section mỗi biz với cards link tới flow HTML riêng
  → VI/JA toggle
```

---

## §2 Schema flow.json (99% HongDT)

```json
{
  "id": "a-dat-ve-tham-quan",
  "title": ["予約フロー", "Đặt vé tham quan"],
  "goal": ["予約フロー (code-derived)", "Đặt vé — trích từ handler code"],
  "source": "source code REPO-01 (7 API)",
  "actors": [
    {"id":"guest","name":["観光客","Khách đi tham quan"]},
    {"id":"system","name":["システム","Hệ thống"]}
  ],
  "main":{"steps":[
    {"id":"s1","actor":"guest","text":["画面を開く","Mở màn hình"],"ref":"fe-routes.json"},
    {"id":"s2","actor":"guest","text":["予約を送信","Gửi đơn đặt vé"],"ref":"src/pages/api/bookings/index.ts#L1"},
    {"id":"s3","actor":"system","text":["DBに書き込み","Ghi DB"],
     "data":["状態: bookings.create","Trạng thái: bảng `bookings` tạo mới"],
     "ref":"src/pages/api/bookings/index.ts#L42"}
  ]},
  "exceptions":[
    {"id":"e1","at":"s3","kind":"error",
     "trigger":["エラー 400: 在庫なし","Lỗi 400: hết chỗ"],
     "trigger_actor":"system",
     "steps":[{"actor":"system","text":["400を返す","Trả lỗi 400"]}],
     "result":"end",
     "result_text":["予約失敗","Đặt vé thất bại"],
     "ref":"src/pages/api/bookings/index.ts#L59"}
  ]
}
```

**Khác HongDT gốc:** thêm field `ref` cho mỗi step (HongDT chỉ có `ref` ở exception level); render.py vẫn chạy OK vì field này không bắt buộc trong schema render.

---

## §3 Module → Business mapping

Logic trong `extract-flows-from-code.py` biến tên folder API thành business id:

| Module (folder) | Biz ID | Tên nghiệp vụ | Actor chính |
|---|---|---|---|
| `admin/tenants` · `admin/facilities` | B | Quản lý cơ sở | Quản trị cơ sở |
| `admin/tickets` · `admin/ticket-booking-schedules` | C | Quản lý loại vé | Quản trị cơ sở |
| `admin/bookings` · `admin/booking-queue` · `admin/partial-checkouts` | D | Soát vé / Check-out | Nhân viên quầy |
| `admin/users` · `admin/staffs` · `admin/activity-logs` | G | Quản lý nhân sự | Quản trị trung tâm |
| `admin/news` · `admin/coupons` · `admin/discounts` | H | Thông báo + giảm giá | Quản trị trung tâm |
| `auth` | E | Đăng ký và đăng nhập | Khách đi tham quan |
| `bookings` · `user/*` | A | Đặt vé | Khách đi tham quan |
| `gmo` | A | Thanh toán | Dịch vụ ngoài |

Repo khác module khác → sửa `MODULE_TO_BIZ` trong `extract-flows-from-code.py`.

---

## §4 Anti-pattern

| ❌ Sai | ✅ Đúng |
|---|---|
| Viết `business-analysis.md` + `function-analysis.md` tay dựa vào tên route | Chạy `extract-flows-from-code.py` → flow.json có `ref` code thực |
| Step text chứa `GET /api/...`, `prisma.X.create`, tên bảng raw | Step text là hành động khách thấy: "Xem danh sách cơ sở", "Lưu đơn" |
| Exception bịa (không có `res.status(4xx)` trong code) | Exception chỉ xuất hiện khi code có `res.status(4xx)` / `throw` / auth check |
| 1 HTML monolithic cho tất cả flow | N HTML riêng (1/use-case) + 1 index BUSINESS_FLOW.html |

---

## §5 File cũ (deprecated)

- `_internal/business-analysis.md` + `_internal/function-analysis.md` + `_internal/business.md` — có thể bỏ, không còn skill dùng. Giữ nếu PM muốn đọc văn xuôi.
- `_internal/o4-flows.json` + `build-o4-html.py` + `templates/BusinessFlow.html` + `templates/FunctionFLow.html` — deprecated từ 17/12/2026, giữ cho CR view hoặc backward compat.
