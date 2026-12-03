---
description: Luồng 1 — Khảo sát hệ thống AS-IS. 1 lệnh xuyên suốt, chỉ đọc code (không Playwright, không Figma). Ra 4 output: O1 Overview docx · O2 API xlsx · O3 DB xlsx+ERD · O4 (BUSINESS_FLOW.html + DETAIL_FLOW.html). Feedback 27/11/2026.
model: opus
---

Hãy là **System Analyst**. Đọc `.claude/agents/system-analyst.md` §3 và chạy **Luồng 1** — 1 lệnh xuyên suốt, không điểm dừng, không Playwright.

Đối tượng / gợi ý ban đầu: $ARGUMENTS

> **Quyết định lớn 27/11/2026:**
> - **Bỏ hoàn toàn Playwright** — chỉ đọc code
> - **Bỏ O5, O6, O7, O8** khỏi Luồng 1 — gọn còn 4 output
> - **O4 không dùng Figma** — thay bằng 2 file HTML template cố định
> - **Mỗi output là 1 skill** — load song song, mỗi skill có DOR/DOD/self-check

---

**Luồng 1 — 8 bước:**

0. `ensure-env.py --flow 1` → `version-tool.py context`. Có baseline → hỏi G-R.

1. **Preflight** (gọn): tên dự án · phạm vi · source code (repo · FE/BE/Mobile) · DB (từ ORM) · ngôn ngữ / người đọc · loại phần mềm. **KHÔNG hỏi** website URL, Figma, 4 câu an toàn (bỏ Playwright → không cần).

2. **S1 scan + Discovery Brief**: `scan-sensitive.py` (exit 3 → DỪNG) → đọc code → `extract-design-tokens.py --code-only` → Brief + Quyết định lớn → `version-tool.py next --create`.

3. **Skill `inventory`** → `_internal/inventory.md` (7 section bắt buộc theo `.claude/skills/inventory/SKILL.md §3`). **Dùng REA MCP** cho section `05_UI_Structure` nếu có. Self-check PASS mới sang bước 4.

4. **Multi-output — 3 skill (O2 + O3 parallel · O4 sequential):**
   - **Skill `o2-api-doc`** (parallel) → `02_API/API_Doc_<sys>_ver<N>.xlsx` → gate V-API
   - **Skill `o3-db-doc`** (parallel) → `03_DB/DB_Doc_<sys>_ver<N>.xlsx + ERD.png` → gate V-DB
   - **Skill `o4-flows`** (SEQUENTIAL, feedback 02/12/2026) — 4 bước bên trong:
     1. Phân tích nghiệp vụ → `_internal/business-analysis.md`
     2. Phân tích chức năng (use-case) → `_internal/function-analysis.md`
     3. **Self-check văn phong** (`.claude/skills/o4-flows/SKILL.md §4`) — chặn thuật ngữ technical
     4. Agent build `_internal/o4-flows.json` → chạy `build-o4-html.py` sinh 2 HTML
     **Script dùng:** `python3 .claude/skills/system-analyst/scripts/build-o4-html.py --flows _internal/o4-flows.json --business-template templates/BusinessFlow.html --detail-template templates/FunctionFLow.html --out-business 04_Flow/BUSINESS_FLOW.html --out-detail 04_Flow/DETAIL_FLOW.html`

   Mỗi skill tự load template cố định + inventory.md, tự chạy self-check. **FAIL ở bất kỳ skill nào → không chạy O1 cuối.** 2 skill cũ `o4-business-flow` + `o4-detail-flow` đã deprecated — không gọi riêng.

5. **Skill `o1-overview` (chạy CUỐI CÙNG)** — load inventory + output O2/O3/O4 → viết `_internal/business.json` → **[BẮT BUỘC, KHÔNG SKIP]** gọi skill `archify` vẽ PNG luồng nghiệp vụ → render `Overview_<sys>_ver<N>.docx` có **link tương đối**:
   - `../02_API/API_Doc_<sys>_ver<N>.xlsx`
   - `../03_DB/ERD_<sys>_ver<N>.png`
   - `../04_Flow/BUSINESS_FLOW.html`
   - `../04_Flow/DETAIL_FLOW.html`
   → gate V3.

6. Self-test · `detect-pii.js --scan` · `build-version-index.py` · run-log.

7. **Báo cáo cuối + highlight command opt-in:**
   ```
   ✅ Luồng 1 xong — các output:
      • outputs/<ver>/01_Overview/Overview_<sys>_ver<N>.docx  — tổng hợp có link tới các file khác
      • outputs/<ver>/02_API/API_Doc_…xlsx
      • outputs/<ver>/03_DB/DB_Doc_…xlsx + ERD_…png
      • outputs/<ver>/04_Flow/BUSINESS_FLOW.html
      • outputs/<ver>/04_Flow/DETAIL_FLOW.html

   💡 Muốn có TÀI LIỆU MÀN HÌNH CHI TIẾT (ảnh thật từ website + đánh số badge + P/Q từng item)?
      → Gọi `/basic-design` sau đây.
      ⚠️ Lưu ý: tốn thời gian (~30-60 phút/site) + token đáng kể vì phải chạy Playwright chụp từng màn.
   ```
