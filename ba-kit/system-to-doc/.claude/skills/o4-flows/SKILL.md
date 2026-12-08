# O4 — Business Flow Skill (feedback 08/12/2026 — chỉ còn BUSINESS_FLOW.html)

> **Thay thế cả `o4-business-flow` + `o4-detail-flow` cũ** (feedback 02/12/2026).
> **Cập nhật 08/12/2026:** **BỎ `DETAIL_FLOW.html`** — chỉ còn `BUSINESS_FLOW.html`.
> Trước khi vẽ: **phân tích deep 2 lớp (nghiệp vụ → chức năng) + file `business.md` (VI)** rồi mới render HTML.

**Companion:**
- `templates/BusinessFlow.html` — template render, có tab (tab đầu = flow tổng quan · mỗi use-case = 1 tab) + 2 tab ngôn ngữ JA/VI
- `.claude/skills/system-analyst/scripts/build-o4-html.py` — script render (chỉ dùng `--business-template` + `--out-business`)

## DOR (feedback 08/12/2026)
- [ ] **`_internal/Inventory.md` tồn tại và đã đọc** (bắt buộc)
- [ ] `inventory.md` section `02_Screens` + `06_Roles` + `03_API` có dữ liệu
- [ ] Template `templates/BusinessFlow.html` + script `build-o4-html.py` có trong kit

## DOD
- [ ] File `_internal/business.md` (tiếng VI, 3 section — feedback 08/12, xem §2)
- [ ] File `_internal/business-analysis.md` + `_internal/function-analysis.md` (analysis deep)
- [ ] File `_internal/o4-flows.json` (schema của `build-o4-html.py`)
- [ ] File `04_Flow/BUSINESS_FLOW.html`
- [ ] **KHÔNG** sinh `DETAIL_FLOW.html` (đã bỏ từ 08/12/2026)
- [ ] Mở HTML trong browser không lỗi JS, VI/JP toggle hoạt động, tab đầu là flow tổng quan, mỗi use-case 1 tab
- [ ] Self-check văn phong PASS (§4)

---

## §1 Workflow — 5 bước SEQUENTIAL (feedback 08/12/2026 — thêm Bước 0 + Bước 2b, bỏ DETAIL)

```
Bước 0: Đọc _internal/Inventory.md (BẮT BUỘC)
  → Thiếu Inventory.md → DỪNG, không chạy tiếp

Bước 1: Phân tích nghiệp vụ (deep)
  → _internal/business-analysis.md

Bước 2: Phân tích chức năng (deep, mỗi chức năng = use-case)
  → _internal/function-analysis.md

Bước 2b: Tổng hợp thành _internal/business.md (feedback 08/12 — xem §2b)
  → Tiếng Việt, 3 section: Tổng quan · Use-case theo Actor · Flow tổng quan

Bước 3: Self-check văn phong trên 3 file (business/business-analysis/function-analysis)
  → PASS mới sang bước 4

Bước 4: Build JSON + render CHỈ 1 HTML (BUSINESS_FLOW.html)
  → _internal/o4-flows.json → build-o4-html.py
  ❌ KHÔNG sinh DETAIL_FLOW.html (bỏ từ 08/12/2026)
```

---

## §2 Bước 1 — Phân tích nghiệp vụ

**Mục đích:** liệt kê nghiệp vụ hệ thống hỗ trợ — không phải module code, mà là **việc khách muốn làm**.

**Đọc:**
- `inventory.md ## 02_Screens` — suy ra nghiệp vụ từ cluster màn hình Level1
- `inventory.md ## 06_Roles` — actor nào có liên quan
- `inventory.md ## 07_Integration` — dịch vụ ngoài có tham gia không

**Output `_internal/business-analysis.md`** — format cố định:

```markdown
# Phân tích nghiệp vụ — <Project>

## A. <Tên nghiệp vụ 1>
- **Mô tả 1 câu khách hiểu:** "Việc gì, phục vụ ai, đạt được gì"
  (VD: "Khách đăng ký hợp đồng với hệ thống ES để bắt đầu nhận hàng")
- **Actor chính:** <role name, KHÔNG dùng ROLE-01>
- **Actor phụ:** <các role khác tham gia>
- **Kết quả nghiệp vụ:** <trạng thái cuối người dùng đạt được>
- **Phạm vi màn hình liên quan:** <tên tab/màn trong hệ thống>
- **Dịch vụ ngoài:** <nếu có — payment gateway, mail, ...>

## B. <Tên nghiệp vụ 2>
...
```

**Quy tắc đặt tên nghiệp vụ:**
- Dùng **câu động từ khách hiểu**: "Đăng ký hợp đồng", "Đặt hàng tháng", "Giao hàng tới cơ sở"
- KHÔNG dùng: tên module code (`UserController`), API group (`/api/orders/*`), tên bảng DB (`t_contract`)

**Ngưỡng:** 3-10 nghiệp vụ. Vượt 10 → cluster lại (ghép gần nhau). Dưới 3 → chia nhỏ hơn.

---

## §3 Bước 2 — Phân tích chức năng (use-case)

**Mục đích:** mỗi nghiệp vụ gồm nhiều chức năng. Mỗi chức năng = **use-case có steps cụ thể của actor**.

**Output `_internal/function-analysis.md`** — format cố định:

```markdown
# Phân tích chức năng — <Project>

## A. <Tên nghiệp vụ> (trùng với business-analysis.md)

### A.1 <Tên chức năng 1>
- **Mục đích:** "Khách làm gì trong chức năng này"
- **Actor:** <chủ actor>
- **Điều kiện trước:** <phải có gì trước khi chạy>
- **Use-case steps (happy path):**
  1. Khách vào trang 「Đăng ký」
  2. Khách nhập email + mật khẩu
  3. Hệ thống gửi mã OTP qua email
  4. Khách nhập mã OTP
  5. Hệ thống xác nhận → chuyển sang trang 「Trang chủ」
- **Nhánh lỗi:**
  - **E1 — Email đã tồn tại:** hệ thống báo "Email đã đăng ký" → quay về bước 2
  - **E2 — OTP sai 3 lần:** khoá tài khoản 15 phút → về trang 「Đăng nhập」
  - **E3 — Hết hạn OTP (10 phút):** yêu cầu gửi lại từ bước 3
- **Kết quả:** <trạng thái cuối>

### A.2 <Tên chức năng 2>
...

## B. <Tên nghiệp vụ 2>

### B.1 ...
```

**Nguồn suy ra steps:**
- `recon/code/<REPO>/fe-api-calls.csv` — màn → trigger → API gọi
- `recon/code/<REPO>/fe-screen-files.json` — màn → file component (đọc handler)
- i18n / validation / `setErrorDialogMsg` → nhánh lỗi

**Quy tắc viết step:**
- Mỗi step 1 câu, bắt đầu bằng **chủ ngữ** (Khách / Nhân viên / Hệ thống / Dịch vụ ngoài)
- **KHÔNG viết endpoint, tên hàm, tên bảng** trong step
- **KHÔNG viết route path** (`/signup`, `/tenant-list`, `/admin/*`) — khách không biết URL. Viết hành động khách THẤY / LÀM:
  - ❌ `Khách vào /signup · nhập email + mật khẩu` → ✅ `Khách nhập email + mật khẩu. Xác thực bằng token`
  - ❌ `Gọi GET /api/tenant-list` → ✅ `Khách xem danh sách tenant`
  - ❌ `Redirect /admin/dashboard` → ✅ `Chuyển sang 「Bảng điều khiển」`
- Tên màn trong 「 」 đúng như trên UI
- Nhánh lỗi: mỗi lỗi có `E<n>` + mô tả lỗi khách thấy + cách xử lý tiếp

**Ngưỡng:** mỗi nghiệp vụ 1-7 chức năng. Vượt → chia nghiệp vụ nhỏ hơn.

---

## §4 Bước 3 — Self-check văn phong (BẮT BUỘC)

Chạy sau khi viết xong 2 file `.md`, **trước khi render HTML**. Gồm 2 lớp:
1. **Script regex** (bên dưới) — chặn 12 nhóm thuật ngữ technical + 3 nhóm route path
2. **Skill `humanizer`** — gọi `/humanizer` trên cả 2 file `.md` để loại 26 pattern AI-sound (xem `.claude/skills/humanizer/SKILL.md`). Agent phải apply suggestion của humanizer vào file trước khi sang Bước 4.

```python
python3 - <<'PYEOF'
import sys, re
from pathlib import Path

BA = Path(sys.argv[1])  # business-analysis.md
FA = Path(sys.argv[2])  # function-analysis.md

errors = []

# ⛔ Danh từ technical cấm xuất hiện trong văn khách đọc
# (cho phép xuất hiện trong block code hoặc tên file; chỉ chặn trong bullet/text)
TECHNICAL_WORDS = [
    r'\b[A-Z][a-zA-Z]+Controller\b', r'\bendpoint\b', r'\bAPI-\d+\b',
    r'\b/api/\S+', r'\bt_[a-z_]+\b', r'\bSC-\d+\b', r'\bROLE-\d+\b',
    r'\bEV-\d+\b', r'\bGET \b', r'\bPOST \b', r'\bPUT \b', r'\bDELETE \b',
    r'\bonClick\b', r'\bonSubmit\b', r'\bfetchData\b', r'\bsetState\b',
    r'\bforeign key\b', r'\bprimary key\b', r'\bmigration\b',
    # Route path — khách không biết URL, chỉ biết tên màn
    r'(?<!\.)(?<![\w/])/(?:admin|signup|signin|signout|login|logout|tenant-list|tenant/|user/|booking/|reset-password|forgot-password|price-list|home|dashboard|api)[/\w-]*',
    r'\bredirect\s+/\S+',
]
for path in [BA, FA]:
    if not path.exists():
        errors.append(f"[FILE] Thiếu {path.name}"); continue
    content = path.read_text()
    for pat in TECHNICAL_WORDS:
        matches = re.findall(pat, content)
        if matches:
            errors.append(f"[TECH] {path.name}: còn thuật ngữ technical: {set(matches)}")

# ⛔ Mỗi nghiệp vụ phải có đủ 5 mục bắt buộc
if BA.exists():
    biz_text = BA.read_text()
    biz_sections = re.findall(r'^## [A-Z]\. (.+)$', biz_text, re.M)
    for sec in biz_sections:
        for required in ["Mô tả", "Actor chính", "Kết quả", "Phạm vi màn hình"]:
            if required not in biz_text.split(f"## {sec[0]}. {sec}")[-1].split("## ")[0]:
                errors.append(f"[BA] Nghiệp vụ '{sec}' thiếu mục: {required}")

# ⛔ Mỗi chức năng phải có ≥3 use-case steps + ≥1 nhánh lỗi
if FA.exists():
    func_text = FA.read_text()
    func_sections = re.findall(r'^### ([A-Z]\.\d+) (.+)$', func_text, re.M)
    if not func_sections:
        errors.append("[FA] Không tìm thấy section ### A.1, ### A.2...")
    for fid, fname in func_sections:
        block = func_text.split(f"### {fid} {fname}")[-1].split("### ")[0]
        steps = re.findall(r'^\s+\d+\.\s', block, re.M)
        errs = re.findall(r'\*\*E\d+', block)
        if len(steps) < 3:
            errors.append(f"[FA] Chức năng {fid}: cần ≥3 steps use-case (có {len(steps)})")
        if not errs:
            errors.append(f"[FA] Chức năng {fid}: thiếu nhánh lỗi (E1/E2...)")

# ⛔ Mọi bullet phải ngắn (<180 ký tự, tránh viết văn dài kỹ thuật)
for path in [BA, FA]:
    if not path.exists(): continue
    for i, line in enumerate(path.read_text().splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith(('- ', '* ')) and len(stripped) > 180:
            errors.append(f"[LEN] {path.name}:{i}: bullet quá dài ({len(stripped)} ký tự, max 180)")

if errors:
    print(f"SELF-CHECK VĂN PHONG FAIL — {len(errors)} lỗi:")
    for e in errors[:20]: print(" ", e)
    sys.exit(1)
print("SELF-CHECK VĂN PHONG PASS")
PYEOF
```

**Chạy:** `python3 <script> _internal/business-analysis.md _internal/function-analysis.md`

**FAIL → sửa văn phong trong .md, KHÔNG render HTML cho tới khi PASS.**

---

## §5 Bước 4 — Build JSON + render HTML

Agent đọc 2 file `.md` → convert sang schema của `build-o4-html.py`:

```json
{
  "project_ja": "...", "project_vi": "...",
  "subtitle_ja": "...", "subtitle_vi": "...",
  "actors": [{"id":"client","ja":"...","vi":"..."}, ...],
  "groups": [
    {"id":"A","ja":"...","vi":"...",
     "scenarios": [
        {"id":"A.1","ja":"...","vi":"...",
         "steps":[{"actor":"client","type":"op|auto|out",
                   "ja":"...","vi":"...","evidence":"file:line"}, ...],
         "errors":[{"id":"e1","kind":"timeout|validation|external|business",
                    "at":"n2","ja":"...","vi":"...",
                    "fix_ja":"","fix_vi":"","evidence":""}]}
     ]}
  ]
}
```

Mapping:
- `business-analysis.md ## A. <tên>` → `groups[0]` với `id=A`, `ja/vi = <tên>`
- `function-analysis.md ### A.1 <tên>` → `scenarios[0]` trong group A
- Use-case steps → `scenarios[].steps[]`
- Nhánh lỗi E1/E2 → `scenarios[].errors[]`

Chạy:

```bash
python3 .claude/skills/system-analyst/scripts/build-o4-html.py \
    --flows _internal/o4-flows.json \
    --business-template templates/BusinessFlow.html \
    --detail-template templates/FunctionFLow.html \
    --out-business 04_Flow/BUSINESS_FLOW.html \
    --out-detail   04_Flow/DETAIL_FLOW.html
```

Script tự assert cấu trúc + sinh HTML với dark/light theme + VI/JP toggle.

---

## §6 Anti-patterns — không lặp lại lỗi feedback 02/12/2026

| ❌ Sai (output cũ) | ✅ Đúng (sau fix) |
|---|---|
| Vẽ flow dựa trên route code (`/admin/facilities`) | Vẽ flow dựa trên use-case khách làm ("Đăng ký hợp đồng") |
| Step: `GET /api/facilities → table.map()` | Step: "Khách bấm 「Xem danh sách cơ sở」 → hệ thống hiện bảng" |
| Actor: `Super Admin (ROLE-01)` | Actor: `Quản trị trung tâm` |
| `Khách vào /signup nhập email + mật khẩu` | `Khách nhập email + mật khẩu. Xác thực bằng token` |
| `Gọi GET /api/tenant-list` | `Khách xem danh sách tenant` |
| Nhánh lỗi: `catch (err) { setErrorMsg }` | Nhánh lỗi: "Sai mật khẩu → hiện 'Thông tin đăng nhập không đúng'" |
| Render thẳng → khách không hiểu | Phân tích deep 2 lớp + self-check văn phong → render |
