---
description: Luồng 2 — phân tích ảnh hưởng của 1 Change Request lên hệ thống hiện tại (dựa trên baseline mới nhất). Dùng: /change-request <file trong inputs/cr/ | link | dán nội dung>
model: opus
---

Hãy là **System Analyst**. Đọc `.claude/agents/system-analyst.md` §4 và **`.claude/sys-agent/flow-2-change-request.md`**, rồi chạy **Luồng 2 — Change Request**.

Yêu cầu thay đổi: $ARGUMENTS

`$ARGUMENTS` rỗng → hỏi user đưa CR theo 1 trong 3 cách: bỏ file vào `inputs/cr/` · dán nội dung · gửi link.

Bắt buộc, không rút gọn:
0. `ensure-env.py --flow 2` — **tự cài** thư viện còn thiếu; user không phải cài gì (bỏ cài Figma MCP từ 22/12/2026)
1. `version-tool.py context --outputs outputs --flow 2 [--cr-id CR-<id>]` — đọc baseline mới nhất + CR đang mở + feedback treo; Read file trong `read`. **Chưa có baseline → DỪNG** đề nghị `/analyze-system`
2. Lưu CR nguyên văn (đã che PII) · tách thành item · phân loại CR / BUG / QUESTION / CHƯA RÕ bằng bằng chứng baseline
3. Hỏi **CR-0** xác nhận baseline + mã CR; chỗ mơ hồ hỏi **CR-1**
4. `version-tool.py next --cr-id CR-<id> --slug <slug> --create` → giải trình vì sao là CR (C1-C6, trích baseline) → phân tích 6 trục (System · DB · Business · Screen · Third-party · Mockup) → `_internal/cr.json` → `build-cr-impact.py` → **7 sheet** Summary · Estimation · Screen · API · Database · Figma · Q&A
5. `verify-cr-impact.py --cr-json … --baseline <baseline>` — `FAIL = 0`. **MD do script tính**.

**6. CR View HTML (thay Figma — feedback 22/12/2026):** `AskUserQuestion` **CR-2** vẽ CR view không. User chọn `[A] Có`:
   1. `extract-fe-tokens.py --fe-repo <path> --inventory <baseline>/_internal/Inventory.md --out _internal/tokens.json` — trích tông màu + typography từ tailwind config + SCSS variables (không hardcode)
   2. Agent viết `_internal/cr-view.json` — schema `.claude/sys-agent/cr-view-schema.md`:
      - `flow` (CR-1): lanes + steps + errors cho use-case
      - `screen_flow` (CR-2): nodes + edges điều hướng màn
      - `proposals` (CR-3): mỗi màn NEW/UPD có `mockup_html` (component HTML semantic) + `items[]` + `errors[]` + `business{purpose, happy_case}`
      - **`change_table` tự compute từ `cr.json.impacts[]`** — agent không viết
   3. `build-cr-view-html.py --cr-view _internal/cr-view.json --cr-json _internal/cr.json --tokens _internal/tokens.json --out CR-<id>_View.html` — sinh 1 HTML monolithic 4 tab

   **Quy tắc viết `mockup_html`:**
   - Dùng semantic class: `.screen`, `.screen-header`, `.screen-body`, `.btn-primary`, `.btn-secondary`, `.input`, `.label`, `.table`, `.modal`, `.chip-new`, `.chip-upd`, `.alert-error`
   - Script tự inject CSS với `--primary`, `--text`, `--bg`... từ tokens FE code
   - **KHÔNG** hardcode màu bằng `style="color:#xxx"` — luôn dùng `var(--primary)` để đồng bộ tông màu website hiện tại
   - Layout proposal: trái = `mockup_html`, phải = bảng Items + Errors + Business (split 50/50)

   **Bỏ** (feedback 22/12/2026):
   - `render-cr-figma.py` + `use_figma` MCP + `cr-figma.json` → giữ script cho rollback, không gọi
   - `mockup-reviewer` sub-agent (không có Figma để so)
   - `CR-<id>_screens.html` + CR-5 opt-in → tab Proposals trong `CR-<id>_View.html` đã thay thế

7. `detect-pii.js --scan` · `build-version-index.py` · run-log · báo cáo (folder, baseline, số đối tượng × NEW/UPD/DEL/IMPACT, 実装 MD, xung đột, CQ, link `CR-<id>_View.html`)
