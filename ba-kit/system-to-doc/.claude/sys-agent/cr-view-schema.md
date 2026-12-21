# cr-view.json — schema HTML view CR (thay Figma)

> **Feedback 22/12/2026:** Bỏ Figma view CR. Dùng 1 file `CR-<id>_View.html` monolithic 4 tab.
> Mockup đề xuất **là HTML component**, không phải ảnh raster — kế thừa tông màu/typography từ FE code baseline.

## File location
`<cr-ver>/_internal/cr-view.json` — agent viết tay sau khi phân tích CR
`<cr-ver>/CR-<id>_View.html` — script `build-cr-view-html.py` sinh

## 4 tab bắt buộc

| Tab | ID | Nội dung | Source trong cr-view.json |
|---|---|---|---|
| **1. Flow** | `flow` | CR-1 Flow: use-case swimlane Actor → steps → kết thúc + non-happy | `flow.lanes[]` + `flow.steps[]` + `flow.errors[]` |
| **2. Screen Flow** | `screen_flow` | CR-2: nodes màn + arrows điều hướng + popup lỗi | `screen_flow.nodes[]` + `screen_flow.edges[]` |
| **3. Change Table** | `change_table` | Thống kê số NEW/UPD/DEL/IMPACT × 6 trục + tổng MD (ĐỌC tự động từ cr.json) | auto-compute từ `cr.json.impacts[]` |
| **4. Proposals** | `proposals` | CR-3: split layout — trái = HTML mockup đề xuất, phải = bảng items/errors/business | `proposals[]` |

## Schema

```json
{
  "meta": {
    "cr_id": "CR-001",
    "cr_title": "Thêm mã giảm giá vào đơn hàng",
    "baseline_version": "ver1_181226_tokiwagi",
    "cr_version": "CR-001_221226_add-coupon",
    "tokens_source": "FE-code: tailwind.config.ts + src/styles/_variables.scss"
  },

  "tokens": {
    "color": {
      "primary": "#006DC6",
      "primary_hover": "#0055a3",
      "text": "#242424",
      "text_mut": "#6b7280",
      "bg": "#ffffff",
      "bg_alt": "#f8fafc",
      "border": "#e2e8f0",
      "success": "#00A63C",
      "warning": "#F4860C",
      "error": "#dc2626",
      "accent": "#17C1CE"
    },
    "font": {
      "family": "\"Hiragino Kaku Gothic Pro\", \"Noto Sans JP\", sans-serif",
      "size_base": "14px",
      "size_h1": "20px",
      "size_h2": "16px"
    },
    "radius": "6px",
    "spacing": "16px"
  },

  "flow": {
    "title": "Khách áp dụng mã giảm giá ở bước thanh toán",
    "lanes": [
      {"id": "guest", "label": "Khách đi tham quan"},
      {"id": "system", "label": "Hệ thống"}
    ],
    "steps": [
      {"id": "s1", "lane": "guest", "text": "Nhập mã giảm giá ở ô 「Mã giảm」", "badge": "NEW"},
      {"id": "s2", "lane": "system", "text": "Validate mã + tính lại tổng tiền", "badge": "NEW"},
      {"id": "s3", "lane": "guest", "text": "Xác nhận thanh toán với giá đã giảm"}
    ],
    "errors": [
      {"at": "s2", "trigger": "Mã hết hạn", "handler": "Hiển thị 'Mã đã hết hạn', không áp dụng"},
      {"at": "s2", "trigger": "Mã hết lượt", "handler": "Hiển thị 'Mã đã hết lượt'"}
    ]
  },

  "screen_flow": {
    "nodes": [
      {"id": "n1", "type": "screen", "label": "「Xem chi tiết đơn」", "badge": "UPD"},
      {"id": "n2", "type": "screen", "label": "「Nhập mã giảm」", "badge": "NEW"},
      {"id": "n3", "type": "decision", "label": "Mã hợp lệ?"},
      {"id": "n4", "type": "screen", "label": "「Thanh toán」", "badge": "UPD"},
      {"id": "n5", "type": "popup", "label": "Popup lỗi", "badge": "NEW"}
    ],
    "edges": [
      {"from": "n1", "to": "n2", "label": "Bấm 'Có mã giảm?'"},
      {"from": "n2", "to": "n3"},
      {"from": "n3", "to": "n4", "label": "Yes"},
      {"from": "n3", "to": "n5", "label": "No"},
      {"from": "n5", "to": "n2", "label": "Thử lại"}
    ]
  },

  "proposals": [
    {
      "id": "P-001",
      "title": "「Nhập mã giảm giá」 — màn mới",
      "badge": "NEW",
      "baseline_ref": "—",
      "mockup_html": "<div class='screen'>\n  <header class='screen-header'>Mã giảm giá</header>\n  <main class='screen-body'>\n    <label>Nhập mã</label>\n    <input type='text' placeholder='VD: SALE2026' />\n    <button class='btn-primary'>Áp dụng</button>\n  </main>\n</div>",
      "items": [
        {"no": 1, "label": "Ô nhập mã", "type": "Text input", "rule": "Required, max 20 ký tự", "note": "Validate server-side"},
        {"no": 2, "label": "Nút 「Áp dụng」", "type": "Button primary", "rule": "Enabled khi có text", "note": "POST /api/coupons/apply"}
      ],
      "errors": [
        {"no": 1, "trigger": "Mã không tồn tại", "ui": "Hiện lỗi dưới ô input + border đỏ"},
        {"no": 2, "trigger": "Mã hết hạn", "ui": "Popup 'Mã đã hết hạn'"}
      ],
      "business": {
        "purpose": "Cho khách nhập mã để giảm giá khi thanh toán",
        "happy_case": "Nhập mã hợp lệ → tổng tiền giảm → chuyển tới xác nhận thanh toán"
      }
    }
  ]
}
```

## Quy tắc viết

### 1. `tokens.color` BẮT BUỘC trích từ FE code
- Đọc `tailwind.config.ts` / `tailwind.config.js` → `theme.colors`
- Đọc `src/styles/_variables.scss` hoặc `theme.ts` → CSS variables
- Không được tự đặt màu

### 2. `mockup_html` — HTML snippet có semantic class
- Dùng class `.screen` `.screen-header` `.screen-body` `.btn-primary` `.btn-secondary` `.input` `.label` `.chip-new` `.chip-upd`
- Script `build-cr-view-html.py` sẽ inject CSS từ `tokens` vào các class này
- Component phức tạp (table, modal) dùng class `.table` `.modal` — script có CSS sẵn

### 3. Badge màu
- `NEW` → xanh `#1A7F37`
- `UPD` → cam `#F4860C`
- `DEL` → xám gạch ngang
- `IMPACT` → xanh nhạt (chỉ hiện trong Change Table)

### 4. Items table (bên phải proposal) BẮT BUỘC có 5 cột
`No · Label · Type · Rule · Note`

### 5. Mỗi proposal BẮT BUỘC có:
- `mockup_html` (không rỗng)
- `items[]` (≥ 1)
- `business.purpose` + `business.happy_case`

## Mapping từ `cr.json` sang `cr-view.json`
```
cr.json.impacts[axis=Screen, change_type=NEW/UPD] → proposals[]
cr.json.impacts[axis=System]                     → screen_flow.nodes[type=api] (optional)
cr.json.justification[].request                   → flow.title
cr.json                                           → change_table (auto-compute)
```

## Deprecated (feedback 22/12/2026)
- `render-cr-figma.py` + `use_figma` MCP + `cr-figma.json` → giữ script cho backward compat, không gọi
- `mockup-reviewer` sub-agent (so Figma vs web) → không cần vì không có Figma
- `CR-<id>_screens.html` (CR-5 opt-in) → merge vào `CR-<id>_View.html` tab Proposals
