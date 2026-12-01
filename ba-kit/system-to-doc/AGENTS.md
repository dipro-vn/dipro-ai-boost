# BA Kit — System to Doc

> **Kit ad-hoc** — mỗi dự án = 1 hệ thống đã có sẵn. Không cần khai báo trước; mọi thông tin hỏi lúc chạy.

---

## Agent

**1 agent duy nhất:** [`system-analyst`](.claude/agents/system-analyst.md) — canonical workflow cho cả 2 luồng.

**Văn phong:** mọi câu trả lời trong phiên và mọi chữ khách đọc theo [`sys-agent/writing-style.md`](.claude/sys-agent/writing-style.md) — vai PM / BrSE chuẩn Nhật, đúng trọng tâm, ngắn, dễ hiểu, không chào hỏi / tóm tắt cuối.

| Luồng | Lệnh | Spec |
|---|---|---|
| **1 — Baseline** — 1 lệnh xuyên suốt (không Playwright, không Figma, feedback 27/11/2026). Chạy 4 skill parallel: O2 API · O3 DB · O4 BUSINESS_FLOW.html · O4 DETAIL_FLOW.html → sau đó O1 Overview docx cuối cùng | `/analyze-system` | `system-analyst.md` §3 |
| **(opt-in sau Luồng 1)** — Tài liệu màn hình chi tiết (ảnh thật + badge + P/Q từng item) | `/basic-design` | `.claude/agents/basic-design.md` |
| **2 — Change Request** — **BẮT BUỘC** trỏ tới code FE (lấy màu) + website hiện tại (dùng tool đọc UI) trước khi vẽ CR-3 | `/change-request <file / link / nội dung>` | `.claude/sys-agent/flow-2-change-request.md` |

**Môi trường — kit tự cài:** đầu Luồng 1 / Luồng 2 agent chạy `ensure-env.py` (thư viện Python · Playwright + Chromium · Figma MCP), thiếu thì tự cài. User **không** cài tay; chỉ bấm Authenticate Figma (`/mcp`) khi agent nhờ.

**Preflight nhớ câu trả lời:** `outputs/_project/preflight-memory.json` (`preflight-memory.py`) — câu đã trả lời không hỏi lại (1 bảng xác nhận), 4 câu an toàn (thử nghiệm hay thật · tài khoản được phép · mức thao tác · dữ liệu thật) luôn hỏi lại gọn, câu khác cho "chạy v1 trước, bổ sung sau". Quy tắc hỏi duy nhất: `preflight-questions.md` §0. Sau khi đọc code → **Quyết định lớn** hỏi sớm trong Discovery Brief (số Design System nhờ `extract-design-tokens.py --code-only`, output nào làm, repo legacy, phạm vi, đưa sơ đồ DB lên Figma).

**Input Luồng 1** (hỏi bằng `AskUserQuestion`, không đoán): Giai đoạn 1 — Source code (repo · FE/BE/Mobile · FE↔website) · Figma (tuỳ chọn: design hiện tại + link để vẽ flow) · web hay app. Giai đoạn 2 — Website (URL · tài khoản + quyền được dùng · READ/WRITE) + 4 câu an toàn (`preflight-questions.md` §0b).

**Output Luồng 1** → `outputs/ver<N>_<DDMMYY>_<slug>/` (feedback 27/11/2026 — gọn lại 4 output core, Playwright/Figma bỏ hoàn toàn):

| # | Output | Skill | Gate |
|---|---|---|---|
| **O1** | docx tổng hợp — phạm vi · hình luồng nghiệp vụ (Archify PNG) · bảng tổng màn/API/DB · **link tương đối** tới O2 xlsx, O3 ERD png, O4 BUSINESS_FLOW.html, O4 DETAIL_FLOW.html | `.claude/skills/o1-overview/` | V3 |
| **O2** | API Documentation xlsx — danh sách endpoint chi tiết | `.claude/skills/o2-api-doc/` | V-API |
| **O3** | Database Documentation xlsx + ERD png | `.claude/skills/o3-db-doc/` | V-DB |
| **O4 BF** | `04_Flow/BUSINESS_FLOW.html` — luồng nghiệp vụ toàn cảnh, Actor × Process Group (template cố định `templates/BUSINESS_FLOW_template.html`) | `.claude/skills/o4-business-flow/` | V-O4-BF (self-check JS) |
| **O4 DF** | `04_Flow/DETAIL_FLOW.html` — luồng chi tiết từng function, swimlane + condition + error path (template cố định `templates/DETAIL_FLOW_template.html`) | `.claude/skills/o4-detail-flow/` | V-O4-DF (self-check JS) |

**BỎ** khỏi Luồng 1 (feedback 27/11/2026):
- ❌ O5 Basic Design → chuyển sang command riêng `/basic-design` (opt-in sau Luồng 1 nếu user muốn)
- ❌ O6 Design System — không cần cho baseline (Luồng 2 CR-3 lấy color từ FE code qua REA)
- ❌ O7 Bug list — không thuộc scope AS-IS baseline
- ❌ O8 DevSetup — không thuộc scope AS-IS baseline
- ❌ AI Playwright — không mở website trong Luồng 1
- ❌ Figma — O4 chuyển sang 2 file HTML template cố định

**Output opt-in `/basic-design`** → vào folder Luồng 1 gốc: `05_Basic_Design/BasicDesign_<WEB-xx>_ver<N>.xlsx` (xem `.claude/agents/basic-design.md`).

**Output Luồng 2** → `outputs/CR-<id>_<DDMMYY>_<slug>/`:
- `CR-<id>_Impact.xlsx` (7 sheet: `Summary` · `Estimation` · `Screen` · `API` · `Database` · `Figma` · `Q&A`)
- **CR-3 màn đề xuất** — **BẮT BUỘC** (feedback 27/11/2026):
  1. Hỏi user URL website hiện tại
  2. REA MCP (`mcp__rea__inspect_web_page`) đọc UI thật của màn liên quan
  3. Đọc FE code (tailwind/theme config) extract màu chính đang dùng
  4. Chỉ vẽ CR-3 sau khi đã có 2 nguồn trên — không tự đặt màu/style
- (opt-in CR-5) `CR-<id>_screens.html` viewer offline

Gate: V-CR · V-CR-FIGMA · V-CR-HTML.

`_internal/inventory.md` — **feedback 27/11/2026: đổi từ `.xlsx` → `.md`** (dễ git-diff, agent đọc nhanh). Thêm section `05_UI_Structure` (Colors/Typography/Layout từ FE code qua REA). Schema: `.claude/skills/inventory/SKILL.md §3`. Không phải deliverable.

---

## Cấu trúc kit

```
.claude/
├── agents/system-analyst.md          ← canonical workflow (sửa quy trình thì sửa file này)
├── commands/
│   ├── analyze-system.md             /analyze-system   (Luồng 1 — Giai đoạn 1 đọc code → điểm dừng → Giai đoạn 2 AI Playwright)
│   └── change-request.md             /change-request   (Luồng 2)
├── sys-agent/
│   ├── preflight-questions.md        quy tắc hỏi (§0) · bảng "đang dùng" · G-R · P0–P11 · S1 · Brief + Quyết định lớn · G9 · G10
│   ├── flow-2-change-request.md      Luồng 2: nhận CR, 6 trục impact, xlsx 7 sheet, Figma view CR
│   ├── estimate-rules.md             (DEPRECATED feedback 25/11/2026 — 見積書 đã bỏ, file giữ làm reference)
│   ├── versioning.md                 ver1 ghi tại chỗ + history · CR-<id>_… · promote ver<N+1> · README, run-log
│   ├── source-rules.md · evidence-ledger.md · inventory-spec.md
│   ├── outputs/o1-overview.md … o8-devsetup.md
│   ├── basic-design/workbook-structure.md      (copy từ requirement-to-flow)
│   ├── design-system/                          chuẩn design system + template (copy từ designer-kit)
│   └── figma/                                  (copy từ requirement-to-flow) + cr-view.md (view CR Luồng 2 — riêng kit này)
├── skills/
│   ├── system-analyst/               SKILL.md + scripts/ (ensure-env · recon · render · gate · self-test) + scripts/ast/ (bộ trích AST, package.json riêng)
│   ├── basic-design/                 **SKILL.md** — load BẮT BUỘC khi tạo O5 Basic Design xlsx: quy tắc tên sheet, B1/B4, gom màn R1–R4, P/Q theo 12 type, đánh số badge ảnh, SELF-CHECK
│   └── ba-figma-output/              (copy từ requirement-to-flow) quy tắc vẽ Figma
├── base-design-system/                Base Design System chuẩn UI Nhật (DADS + tên chuẩn công ty) — O6 dựa vào, CR-3 dùng tạm khi hệ thống không có DS
├── rules/                            DATA-PRIVACY · SECURITY · RELIABILITY · POLICY
├── hooks/detect-pii.js               H06 — chặn PII/credential trước khi ghi / đẩy lên Figma
├── config/pii-patterns.json
└── settings.json                     nối H06 vào PreToolUse
inputs/                               có sẵn repo/ · db/ · cr/ — user bỏ file vào (AI tự tìm trước khi hỏi); README trong từng folder
.auth/                                credentials.example.env (mẫu) → credentials.local.env (user điền, AI không đọc) · KHÔNG commit
outputs/                              AI tự tạo: _project/ (memory preflight, gitignore) · ver1_… (baseline) · CR-<id>_… (CR) · ver<N+1>_… (baseline sau CR)
docs/                                 hướng dẫn sử dụng (docx)
templates/                            sample_basic_design.xlsx · high-level-template.docx · template_estimation.xlsx (layout cũ) · template_mitsumori.xlsx (見積書 Luồng 2)
```

---

## Hai loại gate

| Loại | Ký hiệu | Công cụ | Nguyên tắc |
|---|---|---|---|
| **Hỏi người** | G-R · P0–P11 · B1–B5 · S1 phân loại · G9 · G10 · CR-0 · CR-1 · CR-2 · CR-3 · CR-3b · CR-5 (bỏ CR-4 cùng 見積書, feedback 25/11/2026) | `AskUserQuestion` | Cấm in text rồi tự suy ra câu trả lời |
| **Máy chấm** | S1 · V1–V3 · V8 · V9 · V-BD · V-API · V-DB · V-DS · V-DEV · V-O4 · V-CR · **V-CR-HTML** (bỏ V-EST cùng 見積書, feedback 25/11/2026) | script trong `skills/system-analyst/scripts/` | Cấm chấm bằng mắt. Script không chạy được → `❌ Blocked` |

---

## Quan hệ với kit khác

| | requirement-to-flow | system-to-doc |
|---|---|---|
| Chiều | requirement → tài liệu (TO-BE) | hệ thống → tài liệu (AS-IS) + impact CR |
| Chống sai | Source Register + R1–R8 | Evidence Ledger + RE1–RE4 |

O6 theo **chuẩn design system chung** với `designer-kit` (= format Artifact type **Design System** của claude.ai) → `06_Design_System/` copy thẳng sang `designer-kit/.../design-system/` dùng được.

**Phần copy self-contained** (file `.md`/`.py` mang header `SOURCE: …`; hook/config/settings copy nguyên — sửa logic chung thì **sửa cả hai nơi**):

| Từ | Sang |
|---|---|
| requirement-to-flow `scripts/{verify-basic-design,bd_styles,selftest-basic-design}.py` · `basic-design/workbook-structure.md` — **đã tách** (D2: cột S "API gọi", check 16–19 V-BD chỉ ở kit này) | `skills/system-analyst/scripts/` · `sys-agent/basic-design/` |
| requirement-to-flow `skills/ba-figma-output/` · `ba-agent/figma-outputs/{output-1-flow,output-2-screen-flow,shared-rules,code-patterns}.md` · `ba-agent/{granularity-principles,recheck}.md` | `skills/ba-figma-output/` · `sys-agent/figma/` |
| requirement-to-flow `rules/` · `hooks/detect-pii.js` · `config/pii-patterns.json` · `settings.json` | cùng đường dẫn |
| designer-kit `designer-agent/design-system-format.md` · `design-system-template/` | `sys-agent/design-system/design-system-format.md` · `sys-agent/design-system/template/` |
| `AI_Source/base-design-system/` (gốc, gitignored) — `project/` · `STATUS.md` · `prompt_design_system.md` · `README.md` | `.claude/base-design-system/` của **cả 3 kit** (requirement-to-flow + system-to-doc + designer-kit/document-to-figma). Lệch bản → `selftest-design-system.py` FAIL |
