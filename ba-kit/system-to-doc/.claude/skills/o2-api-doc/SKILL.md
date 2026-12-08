# O2 — API Documentation Skill

> Sinh `02_API/API_Doc_<sys>_ver<N>.xlsx` — danh sách API chi tiết từ code BE.

## DOR (feedback 08/12/2026)
- [ ] **`_internal/Inventory.md` tồn tại và đã đọc** (bắt buộc đọc trước khi tạo output)
- [ ] Section `03_API` có ≥ 1 API
- [ ] `recon/code/<REPO-BE>/api-seed.csv` có dữ liệu

## §4 Schema xlsx (feedback 08/12/2026 — gọn lại)

**Sheet `00_Index`** — chỉ giữ các cột nghiệp vụ, **BỎ**:
- ❌ Kind · Status · Ghi chú
- ❌ Summary · Auth · Called By Screens · Related Tables

**Từng sheet API** (1 sheet / endpoint) — **BỎ**:
- ❌ Summary · Called By Screens · Status · Evidence

**Section Request + Response** trong từng sheet API:
- Đọc trực tiếp từ code (DTO, schema validator) hoặc từ output skill REA (`recon/rea/*`)
- KHÔNG ghi "Cần xác nhận" nếu code có DTO rõ ràng

**Self-check văn phong (feedback 08/12/2026):** sau khi build xong xlsx, agent phải mở xlsx bằng openpyxl, duyệt sheet `00_Index` + sample 3 sheet API đầu tiên, assert các cột đã bỏ KHÔNG còn trong header.

## DOD
- [ ] File `02_API/API_Doc_…xlsx` tồn tại
- [ ] Số dòng API trong xlsx = số API trong `inventory.md ## 03_API`
- [ ] Gate `V-API` PASS
- [ ] Self-check PASS

## Luồng

```
Bước 1 — Đọc inventory.md ## 03_API + api-seed.csv
Bước 2 — Chạy build-api-doc.py
Bước 3 — Gate V-API (verify-api-doc.py)
Bước 4 — Self-check: count dòng xlsx vs inventory
```

## Lệnh
```bash
S=.claude/skills/system-analyst/scripts
V=outputs/ver<N>_…; I=$V/_internal
python3 $S/build-api-doc.py --inventory $I/inventory.md --api-seed $I/recon/code/REPO-02/api-seed.csv \
    --out $V/02_API/API_Doc_<sys>_ver<N>.xlsx
python3 $S/verify-api-doc.py $V/02_API/API_Doc_…xlsx --out $I/gates/v-api.md
```

> **Shortcut:** scripts `build-api-doc.py` + `verify-api-doc.py` hiện vẫn đọc từ `inventory.xlsx`. Khi chuyển sang `inventory.md` thì cần adapter hoặc rewrite — tạm thời skill này giả định scripts đã hỗ trợ `--inventory *.md`. Upgrade khi script chuyển xong.

## Self-check
```bash
# Đếm số API trong inventory.md vs xlsx
INV_COUNT=$(grep -cE "^\| API-" $I/inventory.md || echo 0)
XLSX_COUNT=$(python3 -c "import openpyxl; wb=openpyxl.load_workbook('$V/02_API/API_Doc_…xlsx'); print(sum(1 for r in wb['APIs'].iter_rows(min_row=2) if r[0].value))")
[ "$INV_COUNT" = "$XLSX_COUNT" ] && echo "SELF-CHECK PASS" || echo "SELF-CHECK FAIL: inv=$INV_COUNT xlsx=$XLSX_COUNT"
```
