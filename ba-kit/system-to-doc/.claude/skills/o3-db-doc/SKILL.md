# O3 — Database Documentation Skill

> Sinh `03_DB/DB_Doc_<sys>_ver<N>.xlsx` + `ERD_<sys>_ver<N>.png`.

## DOR (feedback 08/12/2026)
- [ ] **`_internal/Inventory.md` tồn tại và đã đọc** (bắt buộc đọc trước khi tạo output)
- [ ] Section `04_DB` có ≥ 1 bảng
- [ ] `read-orm-schema.py` đã chạy: `recon/db-code/REPO-xx/{tables,columns,code-schema}.csv` tồn tại
- [ ] ORM detected (Prisma / TypeORM / SQL migration) — nếu không có → ⬜ `db_mode=NONE`

## §4 Schema xlsx (feedback 08/12/2026 — gọn lại)

**Sheet `00_Overview`** — **BỎ** các cột:
- ❌ DB Mode · Ghi chú · Related Function IDs · Confidence

**Cột `Purpose`** trong `00_Overview`: agent **đọc nội dung các cột trong bảng** rồi **suy luận (giả định)** mục đích bảng. Không dùng giá trị từ `code-schema.csv` nếu trống — tự viết câu giả định (VD: "bảng lưu thông tin tài khoản người dùng — dựa vào cột `email, password_hash, created_at`").

**Các sheet còn lại** (`01_Tables`, `02_Columns`, v.v.) — **BỎ**:
- ❌ Evidence · Confidence

**Self-check văn phong (feedback 08/12/2026):** sau khi build xong xlsx, agent mở xlsx, assert header 00_Overview + sample sheet không còn cột đã bỏ; mọi dòng `Purpose` có ≥ 1 câu (không trống, không "Cần xác nhận").

## DOD
- [ ] File `03_DB/DB_Doc_…xlsx` + `ERD_…png` tồn tại (hoặc README ghi rõ ⬜ lý do bỏ qua)
- [ ] Số bảng trong xlsx = số dòng `04_DB` trong inventory
- [ ] Gate `V-DB` PASS
- [ ] Self-check PASS

## Luồng
```
Bước 1 — Đọc inventory.md ## 04_DB + csv recon
Bước 2 — build-db-doc.py sinh xlsx + ERD PNG
Bước 3 — V-DB (verify-db-doc.py)
Bước 4 — Self-check: count bảng, FK chặt chẽ
```

## Lệnh
```bash
S=.claude/skills/system-analyst/scripts
V=outputs/ver<N>_…; I=$V/_internal
python3 $S/build-db-doc.py --inventory $I/inventory.md \
    --orm $I/recon/db-code/REPO-02/ \
    --out $V/03_DB/DB_Doc_<sys>_ver<N>.xlsx \
    --erd $V/03_DB/ERD_<sys>_ver<N>.png
python3 $S/verify-db-doc.py $V/03_DB/DB_Doc_…xlsx --out $I/gates/v-db.md
```

> **Shortcut:** cũng như O2, script hiện đọc xlsx inventory. Upgrade khi chuyển sang .md.

## Self-check
```bash
INV_TBL=$(grep -cE "^\| [a-z_]+ \|" $I/inventory.md | head -1 || echo 0)
# Chi tiết self-check: ERD PNG > 10KB, DB_Doc có đủ sheet Tables + Columns + FK
```
