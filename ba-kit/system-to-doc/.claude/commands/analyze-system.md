---
description: Luồng 1 — Khảo sát hệ thống AS-IS. 1 lệnh xuyên suốt, chỉ đọc code (không Playwright, không Figma). Ra 4 output: O1 Overview docx · O2 API xlsx · O3 DB xlsx+ERD · O4 BUSINESS_FLOW.html. Feedback 08/12/2026.
model: opus
---

Hãy là **System Analyst**. Đọc `.claude/agents/system-analyst.md` §3 và chạy **Luồng 1** — 1 lệnh xuyên suốt, không điểm dừng, không Playwright.

Đối tượng / gợi ý ban đầu: $ARGUMENTS

> **Quyết định lớn 08/12/2026 (áp lên 27/11):**
> - **Bỏ hoàn toàn Playwright** — chỉ đọc code
> - **Bỏ O5, O6, O7, O8** khỏi Luồng 1 — gọn còn 4 output
> - **O4 chỉ còn `BUSINESS_FLOW.html`** — bỏ `DETAIL_FLOW.html` (08/12)
> - **Inventory `_internal/Inventory.md`** là nguồn duy nhất cho O1–O4 (gộp REA + codegraph + AI tự quét)
> - **O2/O3 xlsx bỏ cột thừa**, **O1 docx bỏ chương API & Batch**, bảng bên thứ 3 còn 3 cột
> - **Mỗi output là 1 skill** — có DOR/DOD/self-check

---

**Luồng 1 — 7 bước:**

0. `ensure-env.py --flow 1` → `version-tool.py context`. Có baseline → hỏi G-R.

1. **Preflight** (gọn): tên dự án · phạm vi · source code (repo · FE/BE/Mobile) · DB (từ ORM) · ngôn ngữ / người đọc · loại phần mềm. **KHÔNG hỏi** website URL, Figma, 4 câu an toàn (bỏ Playwright → không cần).

2. **S1 scan + Discovery Brief**: `scan-sensitive.py` (exit 3 → DỪNG) → đọc code → `extract-design-tokens.py --code-only` → Brief + Quyết định lớn → `version-tool.py next --create`.

3. **Skill `inventory`** → `_internal/Inventory.md` (7 section bắt buộc theo `.claude/skills/inventory/SKILL.md §3`). **Dùng REA MCP** cho section `05_UI_Structure` nếu có. Self-check PASS mới sang bước 4.

4. **Multi-output — 3 skill (O2 + O3 parallel · O4 sequential):**
   - **Skill `o2-api-doc`** (parallel) → `02_API/API_Doc_<sys>_ver<N>.xlsx` → gate V-API (00_Index 5 cột, sheet riêng bỏ Summary/Status/Evidence — feedback 08/12)
   - **Skill `o3-db-doc`** (parallel) → `03_DB/DB_Doc_<sys>_ver<N>.xlsx + ERD.png` → gate V-DB (00_Overview 7 cột, Purpose tự suy luận, các sheet khác bỏ Evidence/Confidence — feedback 08/12)
   - **Skill `o4-flows` + `flow-file`** (feedback 17/12/2026 — code-derived flow):
     1. `extract-flows-from-code.py <repo> --api-seed ... --out _internal/flows` → sinh N flow.json (schema HongDT) từ handler code thật
     2. Self-check: mỗi step có `ref` trỏ code, text không chứa thuật ngữ technical
     3. Render từng flow qua `.claude/skills/flow-file/scripts/render.py` → `04_Flow/<uc-id>.html`
     4. `build-business-flow-index.py _internal/flows 04_Flow` → `04_Flow/BUSINESS_FLOW.html` (index page, bảng + cards theo business)

5. **Skill `o1-overview` (chạy CUỐI CÙNG)** — load inventory + output O2/O3/O4 → viết `_internal/business.json` (chưa có flow_image) → **[BẮT BUỘC]** chạy `archify-flows.py <business.json> --out <_internal>/archify` (sinh JSON → HTML Archify → PNG qua Playwright → update business.json với flow_image) → render `Overview_<sys>_ver<N>.docx` có **link tương đối**:
   - `../02_API/API_Doc_<sys>_ver<N>.xlsx`
   - `../03_DB/ERD_<sys>_ver<N>.png`
   - `../04_Flow/BUSINESS_FLOW.html`

   Docx **BỎ** (feedback 08/12): chương "API & Batch" · dòng Database trong chương 1 · "Màn hình liên quan" trong 2.2 · dòng "Chưa có sơ đồ trên Figma". Bảng bên thứ 3 chỉ 3 cột (Tên · Loại · Mục đích). Văn phong Business — không phải technical. → gate V3.

6. Self-test · `detect-pii.js --scan` · `build-version-index.py` · run-log.

7. **Báo cáo cuối + highlight command opt-in:**
   ```
   ✅ Luồng 1 xong — các output:
      • outputs/<ver>/01_Overview/Overview_<sys>_ver<N>.docx  — tổng hợp có link tới các file khác
      • outputs/<ver>/02_API/API_Doc_…xlsx
      • outputs/<ver>/03_DB/DB_Doc_…xlsx + ERD_…png
      • outputs/<ver>/04_Flow/BUSINESS_FLOW.html

   💡 Muốn có TÀI LIỆU MÀN HÌNH CHI TIẾT (ảnh thật từ website + đánh số badge + P/Q từng item)?
      → Gọi `/basic-design` sau đây.
      ⚠️ Lưu ý: tốn thời gian (~30-60 phút/site) + token đáng kể vì phải chạy Playwright chụp từng màn.
   ```
