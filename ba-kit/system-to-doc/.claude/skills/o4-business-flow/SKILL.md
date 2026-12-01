# O4 — Business Flow Skill

> Sinh `04_Flow/BUSINESS_FLOW.html` — luồng nghiệp vụ toàn cảnh, swimlane theo Actor × Process Group.
> **Thay thế Output 1 Figma cũ** (bỏ Figma, dùng HTML template cố định).

**Companion:**
- `templates/BUSINESS_FLOW_template.html` — template cố định, agent điền `DATA` object
- Reference: artifact https://claude.ai/artifact/X5YHK9R25MRkD3BiNDsbpm (format Actor × Group swimlane)

## DOR
- [ ] `inventory.md` tồn tại
- [ ] Section `02_Screens` có ≥ 1 màn
- [ ] Section `06_Roles` có ≥ 1 role
- [ ] Section `03_API` có ≥ 1 endpoint (để suy flow)
- [ ] `recon/code/*/fe-api-calls.csv` có dữ liệu

## DOD
- [ ] File `04_Flow/BUSINESS_FLOW.html` tồn tại
- [ ] Mở HTML trong browser không có lỗi JS (check console)
- [ ] Có ≥ 2 Actor
- [ ] Có ≥ 3 process group (A, B, C...)
- [ ] Mỗi group có ≥ 2 step
- [ ] **Điền ĐỦ 2 bản DATA_VI + DATA_JP** (dual language, user chuyển qua nút góc trên)
- [ ] Toggle Tiếng Việt / 日本語 hoạt động — swap data source + title/subtitle/legend
- [ ] Self-check PASS (§3)

---

## §1 Luồng tạo file

```
Bước 1 — Load template BUSINESS_FLOW_template.html
Bước 2 — Đọc inventory.md:
  Actors = unique role_names từ section 06_Roles + system + external services từ 07_Integration
  Groups = cluster các màn theo Level1 (cùng Level1 = 1 group)
  Steps = cho mỗi group, suy flow từ:
    - fe-api-calls.csv (màn → API gọi)
    - 02_Screens.Type (List → Form → Confirmation)
Bước 3 — Điền DATA object vào template, save ra output
Bước 4 — Self-check JS parse + required fields
```

---

## §2 Quy tắc viết nội dung DATA

| Field | Nguồn | Quy tắc |
|---|---|---|
| `project` | `inventory.md ## 01_Meta.Project` | Tên dự án |
| `actors[]` | `## 06_Roles` + `## 07_Integration` | type = user/system/external/partner |
| `actors[].name` | Role name đọc được | KHÔNG dùng ROLE-01, dùng "Super Admin" |
| `groups[]` | Cluster Level1 từ `## 02_Screens` | id = A/B/C/D, name = tên tab chính |
| `groups[].steps[]` | fe-api-calls + screen flow | Mỗi step là 1 hành động nghiệp vụ |
| `step.text` | Dễ đọc, 1 câu ngắn | VD "Gửi đơn đăng ký", KHÔNG "POST /api/apply" |
| `step.type` | `normal` user làm · `system` auto · `external` 3rd party · `auto` batch | — |
| `step.to[]` | ID step tiếp theo | Nhiều ID = fan-out |
| `step.errorRef` | Có lỗi gắn với bước → `true` | Để DETAIL_FLOW tham chiếu |

---

## §3 Self-check

```python
python3 - <<'PYEOF'
import re, json, sys
from pathlib import Path
html = Path(sys.argv[1]).read_text()

# Trích DATA object
m = re.search(r'const DATA = (\{.*?\n\};)', html, re.DOTALL)
if not m:
    print("FAIL: Không tìm thấy const DATA trong HTML"); sys.exit(1)

# Validate shape bằng JS eval wrapper (dùng python-style eval ko ok, check cơ bản)
data_text = m.group(1)
errors = []
if '"project":"{{PROJECT_NAME}}"' in data_text:
    errors.append("DATA.project chưa điền (còn placeholder {{}})")
if '"actors"' not in data_text or data_text.count('"id":"') < 2:
    errors.append("Actors chưa đủ (<2)")
if data_text.count('"groups"') < 1 or data_text.count('"id":"A"') < 1:
    errors.append("Chưa có group nào")
# Count placeholder còn lại
placeholders = re.findall(r'\{\{[A-Z_]+\}\}', data_text)
if placeholders:
    errors.append(f"Còn {len(placeholders)} placeholder {{}} chưa điền: {set(placeholders)}")

if errors:
    print("SELF-CHECK FAIL:")
    for e in errors: print(" ", e)
    sys.exit(1)
print("SELF-CHECK PASS — BUSINESS_FLOW.html hợp lệ")
PYEOF
```

---

## §4 Rule mapping Actor type → màu

Template tự xử lý, agent chỉ cần set `type`:
- `user` → xanh dương (`#dbeafe`)
- `system` → tím (`#e9d5ff`)
- `external` → xanh lá (`#d1fae5`)
- `auto` → vàng (`#fef3c7`)
