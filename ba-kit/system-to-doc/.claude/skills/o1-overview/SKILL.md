# O1 — Overview Skill (chạy CUỐI CÙNG)

> Sinh `01_Overview/Overview_<sys>_ver<N>.docx` — tài liệu tổng hợp cuối cùng, chứa link tương đối tới O2/O3/O4 HTML.
> **Chạy cuối cùng** sau khi tất cả skill O2/O3/O4 đã xong.

**Companion:**
- `templates/high-level-template.docx` — template Word của công ty
- Skill `archify` — vẽ sơ đồ luồng nghiệp vụ tổng quan → PNG chèn vào chương 1

## DOR
- [ ] `inventory.md` tồn tại
- [ ] O2 (`02_API/API_Doc_…xlsx`), O3 (`03_DB/DB_Doc_…xlsx` + ERD.png), O4 (`04_Flow/BUSINESS_FLOW.html` + `DETAIL_FLOW.html`) đều tồn tại
- [ ] Mọi gate V-API, V-DB, V-O4 đã PASS

## DOD
- [ ] File `01_Overview/Overview_<sys>_ver<N>.docx` tồn tại
- [ ] **Mỗi flow trong business.flows[] có 1 ảnh Archify dưới heading**
- [ ] Chương 3 "Website & màn hình" có dòng **Tổng: N website · M màn hình**
- [ ] Chương "Liên kết tài liệu" có link tương đối tới O2/O3/O4
- [ ] **KHÔNG còn chữ "O5 Basic Design", "Figma"** trong docx
- [ ] Gate V3 PASS + Self-check PASS

---

## §1 Luồng tạo file

```
Bước 1 — Đọc inventory.md → viết _internal/business.json
  business.flows[] = mỗi luồng 1 object:
    { title, actor, screens, steps, flow_image: "<sẽ điền ở bước 2>" }

Bước 2 — [BẮT BUỘC] Gọi skill archify N lần — 1 PNG cho MỖI flow
  Với mỗi flow in business.flows[]:
    Input: steps + actors của flow đó
    Output: PNG → _internal/archify/flow-<slug>.png
    Ghi path vào business.flows[i].flow_image
  ⛔ KHÔNG dùng 1 PNG tổng — phải N ảnh riêng từng luồng

Bước 3 — Chạy render-overview-docx.py (KHÔNG còn --flow-image và --figma-links)
  Input: inventory + business.json + link O2/O3/O4
  Script tự chèn ảnh dưới mỗi flow heading dựa trên flow_image field
  Output: Overview_<sys>_ver<N>.docx

Bước 4 — Gate V3 (verify-overview.py)
Bước 5 — Self-check
```

## §2 Lệnh
```bash
S=.claude/skills/system-analyst/scripts
V=outputs/ver<N>_…; I=$V/_internal

# Bước 1: viết business.json
# (agent thao tác)

# Bước 2: gọi skill archify
# (Skill tool invocation)

# Bước 3: render docx
python3 $S/render-overview-docx.py \
    --template templates/high-level-template.docx \
    --business $I/business.json \
    --inventory $I/inventory.md \
    --flow-image $I/flow-overview.png \
    --links "02=../02_API/API_Doc_<sys>_ver<N>.xlsx,03_erd=../03_DB/ERD_…png,04_bf=../04_Flow/BUSINESS_FLOW.html,04_df=../04_Flow/DETAIL_FLOW.html" \
    --out $V/01_Overview/Overview_<sys>_ver<N>.docx

# Bước 4: gate
python3 $S/verify-overview.py $V/01_Overview/Overview_…docx --out $I/gates/v3.md
```

---

## §3 Rule link tương đối trong docx

| Link tới | Path tương đối trong docx | Lý do |
|---|---|---|
| O2 API xlsx | `../02_API/API_Doc_<sys>_ver<N>.xlsx` | Cùng cấp folder ver<N> |
| O3 DB xlsx | `../03_DB/DB_Doc_<sys>_ver<N>.xlsx` | Cùng cấp |
| O3 ERD png | `../03_DB/ERD_<sys>_ver<N>.png` | Cùng cấp |
| O4 BUSINESS_FLOW | `../04_Flow/BUSINESS_FLOW.html` | Cùng cấp |
| O4 DETAIL_FLOW | `../04_Flow/DETAIL_FLOW.html` | Cùng cấp |

**Lý do relative:** khi gửi khách folder `ver<N>_<DDMMYY>_<slug>/` nguyên block, link vẫn hoạt động.

---

## §4 Structure docx — 5 chương

```
Chương 1 — Tổng quan hệ thống
  1.1 Phạm vi dự án (từ 01_Meta)
  1.2 Luồng nghiệp vụ (hình PNG từ Archify)
  1.3 Nghiệp vụ chính (từ business.json)

Chương 2 — Danh sách màn hình
  Bảng từ ## 02_Screens (Level1 → Level3 + URL)
  → Chi tiết xem O4 BUSINESS_FLOW.html / DETAIL_FLOW.html

Chương 3 — API
  Bảng tóm tắt từ ## 03_API
  → Chi tiết xem O2 API_Doc.xlsx

Chương 4 — Database
  Bảng tóm tắt từ ## 04_DB + ERD PNG chèn vào
  → Chi tiết xem O3 DB_Doc.xlsx

Chương 5 — Liên kết tài liệu
  Danh sách file + link tương đối (xem §3)
```

---

## §5 Self-check

```python
python3 - <<'PYEOF'
import sys
from docx import Document
from pathlib import Path

doc = Document(sys.argv[1])
errors = []

# 1. Phải có ảnh (luồng nghiệp vụ)
has_image = any(shape._inline is not None for shape in doc.inline_shapes) if hasattr(doc, 'inline_shapes') else False
# Simpler: check inline_shapes count
if len(doc.inline_shapes) == 0:
    errors.append("Chưa có hình (Archify PNG)")

# 2. Phải có link tương đối tới O4 HTML
rels = [r.target_ref for r in doc.part.rels.values()]
html_rels = [r for r in rels if '.html' in r]
if len(html_rels) < 2:
    errors.append(f"Thiếu link HTML O4 (có {len(html_rels)}, cần ≥2)")
# Check relative path
for r in html_rels:
    if r.startswith('/') or r.startswith('http'):
        errors.append(f"Link {r} không phải relative path")

# 3. Phải có ≥ 5 heading (5 chương)
headings = [p for p in doc.paragraphs if p.style.name.startswith('Heading 1')]
if len(headings) < 5:
    errors.append(f"Chỉ có {len(headings)} heading level 1, cần ≥5")

if errors:
    print("SELF-CHECK FAIL:")
    for e in errors: print(" ", e)
    sys.exit(1)
print("SELF-CHECK PASS — Overview.docx hợp lệ")
PYEOF
```
