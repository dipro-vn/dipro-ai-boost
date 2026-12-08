# Inventory Skill — Step 0 của Luồng 1

> **Chạy đầu tiên, trước tất cả skill O*.** Sinh ra `_internal/inventory.md` — nguồn dữ liệu duy nhất mà O1, O2, O3, O4 đều tham chiếu.
> Thay thế `inventory.xlsx` cũ (feedback 27/11/2026): markdown dễ git-diff, agent đọc nhanh, section rõ ràng.

**Companion:**
- `sys-agent/inventory-spec.md` — schema cũ (giữ tham khảo), schema mới ở §3 file này
- `skills/basic-design/SKILL.md` — reference cho UI structure section

---

## DOR — Definition of Ready

- [ ] `outputs/ver<N>_<DDMMYY>_<slug>/` đã được tạo bằng `version-tool.py next`
- [ ] `inputs/repo/` có ≥ 1 repo source code
- [ ] `scan-sensitive.py` đã PASS (exit 0 hoặc 2 — exit 3 thì DỪNG, không đọc code)
- [ ] REA MCP tools có sẵn (`mcp__rea__*`) — nếu không có → section `05_UI_Structure` sẽ ghi "Cần REA"

## DOD — Definition of Done

- [ ] File `outputs/ver<N>_*/_internal/Inventory.md` tồn tại (viết hoa `I`)
- [ ] Đủ 7 section bắt buộc (§3)
- [ ] Section `01_Meta` có ≥ 1 repo + commit hash
- [ ] Section `02_Screens` có ≥ 1 màn, mỗi màn có Level1 + URL
- [ ] Section `05_UI_Structure` có ≥ 3 mục (Colors, Typography, Layout) — hoặc ghi rõ "Cần chạy website / Cần REA"
- [ ] **Có reference** tới 3 recon folder: `recon/rea/`, `recon/codegraph/`, `recon/ai-scan/` (feedback 08/12/2026)
- [ ] Self-check PASS (§5)

---

## §1 Luồng 3 bước (feedback 08/12/2026 — bắt buộc 3 nguồn song song)

```
Bước 1 — Quét code SONG SONG 3 nguồn (bắt buộc, feedback 08/12):
  ├─ REA MCP (mcp__rea__*) — skill reverse-engineer-anything
  │     → _internal/recon/rea/*.md (UI structure, bundle, runtime)
  ├─ codegraph skill → _internal/recon/codegraph/*.md
  │     (nếu không có skill codegraph trong env, agent tự chạy
  │      scan-repo.py + read-orm-schema.py + ghi .md thủ công)
  └─ AI tự quét (Claude đọc code trực tiếp)
         → _internal/recon/ai-scan/*.md (nghiệp vụ, actor, use-case)
         ↓
Bước 2 — Agent viết _internal/Inventory.md TỔNG HỢP 3 nguồn trên
  + 7 section (§3) + reference link tới recon/rea/, recon/codegraph/,
    recon/ai-scan/ cho người đọc tra ngược
         ↓
Bước 3 — Self-check (§5)
  → PASS → báo xong
```

**Bắt buộc:** Các skill `o1-overview`, `o2-api-doc`, `o3-db-doc`, `o4-flows` **phải đọc `_internal/Inventory.md` TRƯỚC KHI tạo output** (feedback 08/12/2026). Thiếu Inventory.md → DỪNG, không chạy tiếp.

---

## §2 Lệnh cụ thể

```bash
S=.claude/skills/system-analyst/scripts
V=outputs/ver<N>_<DDMMYY>_<slug>
I=$V/_internal

# Nguồn 1 — code structure
python3 $S/scan-repo.py <repo> --repo-id REPO-01 --out $I

# Nguồn 2 — DB schema từ ORM/migration
python3 $S/read-orm-schema.py <repo-be> --repo-id REPO-02 --out $I

# Nguồn 3 — UI structure qua REA (chỉ chạy nếu REA sẵn sàng)
# Dùng mcp__rea__inspect_web_page hoặc analyze_javascript_application
# Lưu kết quả vào $I/recon/ui-structure/{colors,typography,layout}.md

# Agent viết inventory
# → $I/inventory.md
```

---

## §3 Schema `inventory.md` — 7 section bắt buộc

```markdown
# Inventory — <Project> ver<N>

## 01_Meta
- Project: <tên dự án>
- Version: ver<N>_<DDMMYY>_<slug>
- Created: <YYYY-MM-DD>
- Repos:
  - REPO-01 (FE): <path> · commit <hash>
  - REPO-02 (BE): <path> · commit <hash>
- Sites:
  - WEB-01: <URL> · <role chính>

## 02_Screens
> Danh sách màn hình + hierarchy. KHÔNG ghi SC-xxx vào tên — chỉ ghi tên đọc được.

### Site WEB-01
| Level1 (tab chính) | Level2 (list/detail/form) | Level3 (popup/sub) | Type | URL |
|---|---|---|---|---|
| ダッシュボード | - | - | Dashboard | /admin |
| 施設管理 | 施設一覧 | - | List | /admin/facilities |
| 施設管理 | 施設詳細 | 削除確認 | Detail + Modal | /admin/facilities/:id |
| 施設管理 | 施設編集 | - | Form | /admin/facilities/:id/edit |

## 03_API
| API ID | Method | Endpoint | Auth | Request | Response |
|---|---|---|---|---|---|
| API-001 | GET | /api/facilities | user | ?page&size | {items[]} |

## 04_DB
| Table | Column | Type | Null | FK | Note |
|---|---|---|---|---|---|
| facilities | id | int | N | - | PK |
| facilities | name | varchar(100) | N | - | - |

## 05_UI_Structure
> Tham chiếu format `06_Design_System/` (nếu có baseline cũ) hoặc chuẩn `.claude/base-design-system/`

### Colors (từ FE code: tailwind.config / theme / CSS variables)
- Primary: #2563eb (đọc từ `tailwind.config.ts` line 42)
- Secondary: #f59e0b
- Background: #ffffff
- Text: #1f2937
- Error: #ef4444
- Success: #10b981

### Typography
- Font family: `'Inter', sans-serif` (đọc từ `src/app/layout.tsx`)
- Size scale: xs=12, sm=14, base=16, lg=18, xl=20, 2xl=24
- Weight: 400 regular, 500 medium, 700 bold

### Layout
- Grid: 12-column
- Spacing scale: 4px base (0.25rem)
- Breakpoints: sm=640, md=768, lg=1024, xl=1280
- Max width container: 1280px

### Components (tổng hợp từ FE code)
- Button: `components/ui/Button.tsx` — variant: primary/secondary/outline/ghost
- Input: `components/ui/Input.tsx` — size: sm/md/lg
- Card: `components/ui/Card.tsx` — padding 16px, radius 8px
- Modal: `components/ui/Dialog.tsx` — width max 480px

## 06_Roles
| Role ID | Role Name | Permissions |
|---|---|---|
| ROLE-01 | Super Admin | ALL |
| ROLE-02 | Admin Tenant | CRUD facilities + staff |
| ROLE-03 | End User | Read-only + book |

## 07_Integration
| Service | Dùng để | Config key | Evidence |
|---|---|---|---|
| GMO Payment | Thanh toán | GMO_API_KEY | REPO-01:src/services/payment.ts |
| LINE OAuth | Đăng nhập | LINE_CLIENT_ID | REPO-01:src/auth/line.ts |
```

---

## §4 Quy tắc viết nội dung

| Hạng mục | Quy tắc |
|---|---|
| **Tên màn (cột Level1/2/3)** | Tên đọc được từ `<h1>`, `<title>` trong code — KHÔNG dùng SC-xxx hoặc route |
| **URL** | Đường dẫn thật trong code (route table) — có `:id`, `:param` thì giữ nguyên |
| **Level1** | Tab chính / sidebar — VD "ダッシュボード", "施設管理" |
| **Level2** | List, Detail, Form thuộc Level1 — VD "施設一覧", "施設詳細" |
| **Level3** | Popup, modal, màn con bấm vào từ Level2 — VD "削除確認ダイアログ" |
| **Colors** | Giá trị HEX thật từ code — KHÔNG đoán |
| **Thiếu dữ liệu** | Ghi `Cần xác nhận — Q-xxx` hoặc `Cần chạy REA` (không để trống) |

---

## §5 Self-check — chạy trước khi báo xong

```python
python3 - <<'PYEOF'
import sys, re
from pathlib import Path

INV = sys.argv[1]  # path tới inventory.md
content = Path(INV).read_text()

errors = []
required_sections = ["01_Meta","02_Screens","03_API","04_DB","05_UI_Structure","06_Roles","07_Integration"]
for sec in required_sections:
    if f"## {sec}" not in content:
        errors.append(f"[SEC] Thiếu section ## {sec}")

# 02_Screens phải có ≥1 màn với Level1 + URL
screens_sec = content.split("## 02_Screens")[1].split("## 03_")[0]
if "| " not in screens_sec or screens_sec.count("|") < 10:
    errors.append("[02_Screens] Chưa có màn hình nào")

# 05_UI_Structure phải có ≥3 mục Colors/Typography/Layout
ui_sec = content.split("## 05_UI_Structure")[1].split("## 06_")[0]
for item in ["### Colors","### Typography","### Layout"]:
    if item not in ui_sec:
        errors.append(f"[05_UI] Thiếu {item}")

# KHÔNG được còn SC-xxx trong tên màn
screens_rows = [r for r in screens_sec.split("\n") if r.startswith("|") and "SC-" in r.upper()]
if screens_rows:
    errors.append(f"[NAMING] Còn {len(screens_rows)} dòng dùng SC-xxx trong tên màn")

if errors:
    print(f"SELF-CHECK FAIL — {len(errors)} lỗi:")
    for e in errors: print(" ", e)
    sys.exit(1)
print("SELF-CHECK PASS — inventory.md hợp lệ")
PYEOF
```

**Nếu FAIL:** sửa `inventory.md` theo lỗi được báo. Không được chạy skill O* khi inventory chưa PASS.

---

## §6 Output path

`outputs/ver<N>_<DDMMYY>_<slug>/_internal/inventory.md`

**Lý do đặt trong `_internal/`:** không phải deliverable cho khách, chỉ là nguồn dữ liệu máy đọc cho các skill O* khác.
