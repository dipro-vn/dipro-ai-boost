# O2 — API Documentation Skill

> Sinh `02_API/API_Doc_<sys>_ver<N>.xlsx` — danh sách API chi tiết từ code BE.

## DOR
- [ ] `inventory.md` tồn tại + section `03_API` có ≥ 1 API
- [ ] `recon/code/<REPO-BE>/api-seed.csv` có dữ liệu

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
