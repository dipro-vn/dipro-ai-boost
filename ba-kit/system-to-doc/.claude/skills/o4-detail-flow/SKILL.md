# O4 — Detail Flow Skill

> Sinh `04_Flow/DETAIL_FLOW.html` — luồng chi tiết từng chức năng, swimlane dark, mỗi scenario có start/end + điều kiện + nhánh lỗi.
> **Thay thế Output 2 Figma cũ** (bỏ Figma, dùng HTML template cố định).

**Companion:**
- `templates/DETAIL_FLOW_template.html` — template cố định
- Reference: artifact https://claude.ai/artifact/PC94Tbdzxxd6uSkbdd6JW5
- `skills/o4-business-flow/` — chạy trước, cung cấp functions list

## DOR
- [ ] `inventory.md` tồn tại
- [ ] `BUSINESS_FLOW.html` tồn tại (functions trong DETAIL_FLOW = groups trong BUSINESS_FLOW, map 1-1)
- [ ] Section `03_API` có đủ endpoint
- [ ] `recon/code/*/fe-api-calls.csv` có dữ liệu error scenario (từ validation + i18n)

## DOD
- [ ] File `04_Flow/DETAIL_FLOW.html` tồn tại
- [ ] Browser mở không lỗi JS
- [ ] Mỗi function có ≥ 1 scenario
- [ ] Mỗi scenario có ≥ 1 start (num=1) + ≥ 1 end (type=terminal hoặc error)
- [ ] Mỗi scenario có `approval` status (wait/doing/done)
- [ ] **Điền ĐỦ 2 bản DATA_VI + DATA_JP** (dual language)
- [ ] Toggle Tiếng Việt / 日本語 hoạt động — swap data + nhãn confirm_opts/mode/legend
- [ ] Nút ⚠ trên node mở popup lỗi — click thử ít nhất 1 lần OK
- [ ] Self-check PASS (§3)

---

## §1 Luồng tạo file

```
Bước 1 — Load template DETAIL_FLOW_template.html
Bước 2 — Load BUSINESS_FLOW.html → trích danh sách groups → map thành functions
Bước 3 — Cho mỗi function:
  Mở inventory + fe-api-calls + i18n/validation trong code
  Suy ra scenarios (happy + error paths)
  Vẽ nodes theo swimlane + arrows + errors
Bước 4 — Điền DATA, save ra output
Bước 5 — Self-check
```

---

## §2 Rule viết scenario

| Trường | Nguồn | Quy tắc |
|---|---|---|
| `functions[].id` | Khớp group id trong BUSINESS_FLOW (A, B, C...) | Bắt buộc |
| `scenarios[].id` | A.1, A.2, A.3... | Dùng dấu `.` để distinct |
| `scenarios[].name` | VD "HĐ mới", "Thêm điểm", "Dừng thử → chính thức" | Ngắn, khách đọc được |
| `scenarios[].lanes` | 2-4 actor | Khớp subset actors của BUSINESS_FLOW |
| `scenarios[].nodes[]` | Swimlane steps | — |
| `node.type` | `normal` · `system` · `decision` · `error` · `terminal` | Terminal = kết thúc success/fail |
| `node.errors[]` | Lỗi phát sinh TẠI bước này | Lấy từ i18n/validation/catch block |
| `node.errors[].id` | E1, E2, E3 | Ngắn |
| `node.errors[].text` | Mô tả lỗi khách đọc được | KHÔNG dùng error code |
| `node.errors[].handle` | Cách xử lý sau lỗi | VD "hiện toast + giữ nguyên màn" |

**Nguồn error paths** (đọc từ code FE/BE):
- `try/catch` block trong handler
- i18n error message (file `locales/*.json`)
- Yup / Zod validation schema
- `setErrorDialogMsg()` / `toast.error()` call

---

## §3 Self-check

```python
python3 - <<'PYEOF'
import re, sys
from pathlib import Path
html = Path(sys.argv[1]).read_text()

# Trích DATA
m = re.search(r'const DATA = (\{.*?\n\};)', html, re.DOTALL)
if not m:
    print("FAIL: Không tìm thấy const DATA"); sys.exit(1)

data_text = m.group(1)
errors = []

# Placeholder check
ph = re.findall(r'\{\{[A-Z_0-9]+\}\}', data_text)
if ph:
    errors.append(f"Còn {len(ph)} placeholder: {set(ph)}")

# Functions
if data_text.count('"functions"') < 1:
    errors.append("Thiếu functions[]")

# Mỗi scenario phải có ≥1 node num=1 (start) và ≥1 type=terminal/error (end)
func_blocks = re.findall(r'"scenarios": \[(.*?)\]', data_text, re.DOTALL)
for i, fb in enumerate(func_blocks):
    if '"num":1' not in fb:
        errors.append(f"Function thứ {i+1}: thiếu node start (num:1)")
    if '"type":"terminal"' not in fb and '"type":"error"' not in fb:
        errors.append(f"Function thứ {i+1}: thiếu node end (terminal/error)")

if errors:
    print("SELF-CHECK FAIL:")
    for e in errors: print(" ", e)
    sys.exit(1)
print("SELF-CHECK PASS — DETAIL_FLOW.html hợp lệ")
PYEOF
```

---

## §4 Mapping với BUSINESS_FLOW

BUSINESS_FLOW chỉ hiện cấp cao: 1 group = 1 node compact với màu actor.
DETAIL_FLOW mở ra chi tiết: mỗi group = 1 function, mỗi function có N scenario, mỗi scenario là swimlane đầy đủ với condition + error.

**Rule kiểm chéo:**
- `set(DETAIL_FLOW.functions.id) == set(BUSINESS_FLOW.groups.id)` — cùng A/B/C/D
- Actors của scenario ⊆ Actors của BUSINESS_FLOW
