#!/usr/bin/env python3
"""Build CR-<id>_View.html — monolithic 4-tab HTML thay cho Figma view CR.

4 tab (feedback 22/12/2026):
    1. Flow         — swimlane use-case Actor × steps + nhánh non-happy
    2. Screen Flow  — nodes (màn/decision/popup) + arrows điều hướng
    3. Change Table — thống kê số NEW/UPD/DEL/IMPACT × 6 trục + tổng MD
    4. Proposals    — split: HTML mockup trái + bảng items/errors/business phải
                       (mỗi proposal là 1 section cuộn dọc)

Input:
    - cr-view.json  (agent viết tay — schema cr-view-schema.md)
    - cr.json       (nguồn thật — tự compute change_table)
    - tokens.json   (optional — từ extract-fe-tokens.py)

Output:
    - <cr-ver>/CR-<id>_View.html

Usage:
    python3 build-cr-view-html.py --cr-view <cr-view.json> --cr-json <cr.json> \\
        [--tokens <tokens.json>] --out <CR-id_View.html>
"""
import argparse, html, json, re, sys
from collections import defaultdict
from pathlib import Path


def esc(s): return html.escape(str(s), quote=True)


# ---------- SVG helpers ----------
def build_flow_svg(flow_data, tokens):
    """Tab 1: swimlane SVG cho use-case flow."""
    lanes = flow_data.get("lanes", [])
    steps = flow_data.get("steps", [])
    errors = flow_data.get("errors", [])
    if not lanes or not steps:
        return '<p class="muted">Chưa có dữ liệu flow.</p>'

    LANE_H = 120
    LANE_W = 160
    BOX_W = 200
    BOX_H = 70
    COL_W = 240
    TOP = 30
    LEFT = 10

    actor_y = {l["id"]: TOP + i * LANE_H for i, l in enumerate(lanes)}
    total_w = LANE_W + len(steps) * COL_W + 40
    total_h = TOP + len(lanes) * LANE_H + 40 + (len(errors) * 32 if errors else 0)

    parts = [f'<svg viewBox="0 0 {total_w} {total_h}" xmlns="http://www.w3.org/2000/svg" class="flow-svg">']
    # Lanes
    for i, lane in enumerate(lanes):
        y = actor_y[lane["id"]]
        shade = tokens["color"]["bg_alt"] if i % 2 == 0 else tokens["color"]["bg"]
        parts.append(f'<rect x="0" y="{y}" width="{total_w}" height="{LANE_H}" fill="{shade}" stroke="{tokens["color"]["border"]}" />')
        parts.append(f'<rect x="0" y="{y}" width="{LANE_W}" height="{LANE_H}" fill="{tokens["color"]["border"]}" opacity="0.4" />')
        parts.append(f'<text x="{LANE_W/2}" y="{y + LANE_H/2}" text-anchor="middle" dominant-baseline="middle" font-weight="700" fill="{tokens["color"]["text"]}" font-size="13">{esc(lane["label"])}</text>')

    # Steps as boxes
    for i, step in enumerate(steps):
        x = LANE_W + 20 + i * COL_W
        y = actor_y.get(step["lane"], TOP) + (LANE_H - BOX_H) / 2
        badge = step.get("badge", "")
        badge_color = {"NEW": "#1A7F37", "UPD": "#F4860C", "DEL": "#6b7280"}.get(badge, tokens["color"]["primary"])
        badge_label_vi = {"NEW": "Mới", "UPD": "Cập nhật", "DEL": "Bỏ"}.get(badge, badge)
        parts.append(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="6" fill="{tokens["color"]["bg"]}" stroke="{badge_color if badge else tokens["color"]["primary"]}" stroke-width="2" />')
        # Wrap text to 2 lines
        text_lines = wrap_text(step["text"], 28)
        for li, line in enumerate(text_lines[:3]):
            parts.append(f'<text x="{x + BOX_W/2}" y="{y + 22 + li*16}" text-anchor="middle" fill="{tokens["color"]["text"]}" font-size="12">{esc(line)}</text>')
        if badge:
            parts.append(f'<rect x="{x + BOX_W - 50}" y="{y - 10}" width="46" height="20" rx="10" fill="{badge_color}" />')
            parts.append(f'<text x="{x + BOX_W - 27}" y="{y + 4}" text-anchor="middle" fill="white" font-size="10" font-weight="700">{esc(badge_label_vi)}</text>')
        # Number badge
        parts.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{tokens["color"]["primary"]}" />')
        parts.append(f'<text x="{x}" y="{y + 4}" text-anchor="middle" fill="white" font-size="11" font-weight="700">{i+1}</text>')

    # Arrows between steps
    for i in range(len(steps) - 1):
        s1 = steps[i]
        s2 = steps[i+1]
        x1 = LANE_W + 20 + i * COL_W + BOX_W
        y1 = actor_y.get(s1["lane"], TOP) + LANE_H / 2
        x2 = LANE_W + 20 + (i+1) * COL_W
        y2 = actor_y.get(s2["lane"], TOP) + LANE_H / 2
        parts.append(f'<path d="M{x1},{y1} L{x1+10},{y1} L{x1+10},{y2} L{x2},{y2}" stroke="{tokens["color"]["primary"]}" stroke-width="2" fill="none" marker-end="url(#arrow)" />')

    parts.append(f'<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="{tokens["color"]["primary"]}" /></marker></defs>')
    parts.append('</svg>')
    svg = "".join(parts)

    # Errors list
    err_html = ""
    if errors:
        err_html = '<h3 style="margin-top:20px">Nhánh lỗi</h3><ul class="err-list">'
        for e in errors:
            err_html += f'<li><span class="chip-err">⚠ {esc(e.get("trigger","?"))}</span> <em>tại {esc(e.get("at","?"))}</em> → {esc(e.get("handler",""))}</li>'
        err_html += '</ul>'

    return f'<h2>{esc(flow_data.get("title", "Luồng chính"))}</h2>{svg}{err_html}'


def wrap_text(text, max_chars):
    """Wrap text thành dòng ≤ max_chars."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > max_chars and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines or [""]


def layer_layout(nodes, edges):
    """Topological layer layout: xếp node theo layer từ root (BFS).
    Root = node không có incoming edge. Mỗi layer = 1 column trái→phải.
    Trong column, xếp node theo thứ tự xuất hiện (giữ gọn, giảm crossing cơ bản).
    """
    node_ids = {n["id"] for n in nodes}
    incoming = {nid: [] for nid in node_ids}
    outgoing = {nid: [] for nid in node_ids}
    for e in edges:
        if e["from"] in node_ids and e["to"] in node_ids:
            incoming[e["to"]].append(e["from"])
            outgoing[e["from"]].append(e["to"])

    roots = [nid for nid in node_ids if not incoming[nid]]
    if not roots:
        # Cycle detected — pick first node as root
        roots = [nodes[0]["id"]]

    # BFS assign layer
    layer = {}
    queue = [(nid, 0) for nid in roots]
    while queue:
        nid, lvl = queue.pop(0)
        if nid in layer:
            layer[nid] = max(layer[nid], lvl)
        else:
            layer[nid] = lvl
        for nxt in outgoing[nid]:
            if nxt not in layer or layer[nxt] < lvl + 1:
                queue.append((nxt, lvl + 1))

    # Node không reachable → layer cuối
    max_lvl = max(layer.values(), default=0)
    for nid in node_ids:
        layer.setdefault(nid, max_lvl + 1)

    # Group by layer, preserve input order within layer
    layers = defaultdict(list)
    for n in nodes:
        layers[layer[n["id"]]].append(n["id"])
    return dict(layers), max(layer.values()) + 1


def mermaid_escape_label(s):
    """Escape cho label mermaid: thay " bằng #quot;, bỏ `|`, `(`, `)` trong label."""
    s = str(s).replace('"', '#quot;').replace("\n", " ")
    # Mermaid: dùng dấu < > cũng problematic
    s = s.replace("<", "&lt;").replace(">", "&gt;")
    return s


def build_screen_list_table(nodes, tokens):
    """Bảng danh sách màn hình/popup — hiển thị TRƯỚC sơ đồ screen flow (feedback 22/12)."""
    if not nodes:
        return ""

    TYPE_VI = {
        "screen": ("Màn hình", "📄"),
        "popup": ("Cửa sổ pop-up", "🪟"),
        "decision": ("Nhánh quyết định", "◆"),
        "api": ("Chức năng server", "⚙"),
    }
    BADGE_VI = {
        "NEW": ("Mới", "#dcfce7", "#1A7F37"),
        "UPD": ("Cập nhật", "#fef3c7", "#F4860C"),
        "DEL": ("Bỏ", "#f3f4f6", "#6b7280"),
        "": ("Giữ nguyên", "#e0f2fe", "#0284c7"),
    }

    rows_html = ""
    for i, n in enumerate(nodes, 1):
        node_type = n.get("type", "screen")
        type_label, icon = TYPE_VI.get(node_type, ("Khác", "•"))
        badge = n.get("badge", "")
        badge_label, bg, fg = BADGE_VI.get(badge, BADGE_VI[""])
        label = n.get("label", n.get("id", "?"))
        rows_html += f"""<tr>
  <td class="num">{i}</td>
  <td>{icon} {type_label}</td>
  <td><b>{esc(label)}</b></td>
  <td><span class="screen-badge" style="background:{bg};color:{fg}">{esc(badge_label)}</span></td>
</tr>"""

    return f"""
<h3>Danh sách màn hình và popup trong luồng</h3>
<p class="muted">Gồm cả luồng chính (happy case) và các trường hợp xử lý ngoài luồng (non-happy case).</p>
<table class="screen-list-tbl">
  <thead><tr><th>#</th><th>Loại</th><th>Tên màn / pop-up</th><th>Trạng thái</th></tr></thead>
  <tbody>{rows_html}</tbody>
</table>
"""


def build_screen_flow_svg(data, tokens):
    """Tab 2: điều hướng màn — dùng Mermaid flowchart TD (top-down) auto-layout.

    Mermaid CDN tự lay-out không chồng chéo, tự wrap text, hỗ trợ decision diamond,
    different shapes cho popup/api. Script chỉ sinh mermaid source code, trình duyệt
    render thành SVG đẹp hơn custom SVG layout thủ công.
    """
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    if not nodes:
        return '<p class="muted">Chưa có dữ liệu điều hướng màn hình.</p>'

    # Build mermaid flowchart source
    lines = ["flowchart TD"]

    BADGE_VI = {"NEW": "Mới", "UPD": "Cập nhật", "DEL": "Bỏ"}
    # Shape theo type
    def shape_wrap(nid, label, node_type):
        label = mermaid_escape_label(label)
        if node_type == "decision":
            return f'{nid}{{"{label}"}}'  # diamond
        if node_type == "popup":
            return f'{nid}(["{label}"])'  # stadium
        if node_type == "api":
            return f'{nid}[/"{label}"/]'  # parallelogram
        # screen (default) — rectangle rounded
        return f'{nid}("{label}")'

    # CSS class theo badge / type để tô màu
    classes_to_set = defaultdict(list)
    for n in nodes:
        nid = n["id"]
        label_parts = [n.get("label", nid)]
        badge = n.get("badge", "")
        if badge in BADGE_VI:
            label_parts.append(f"⟨{BADGE_VI[badge]}⟩")
        label = " ".join(label_parts)
        node_type = n.get("type", "screen")
        lines.append(f'  {shape_wrap(nid, label, node_type)}')
        # Assign class
        if badge == "NEW":
            classes_to_set["newNode"].append(nid)
        elif badge == "UPD":
            classes_to_set["updNode"].append(nid)
        elif badge == "DEL":
            classes_to_set["delNode"].append(nid)
        if node_type == "decision":
            classes_to_set["decisionNode"].append(nid)
        elif node_type == "popup":
            classes_to_set["popupNode"].append(nid)
        elif node_type == "api":
            classes_to_set["apiNode"].append(nid)

    # Edges
    for e in edges:
        f = e["from"]; t = e["to"]
        label = e.get("label", "").strip()
        if label:
            lbl = mermaid_escape_label(label)
            lines.append(f'  {f} -->|"{lbl}"| {t}')
        else:
            lines.append(f'  {f} --> {t}')

    # Class defs — dùng màu từ tokens
    primary = tokens["color"]["primary"]
    text = tokens["color"]["text"]
    bg_alt = tokens["color"]["bg_alt"]
    lines.append(f"  classDef newNode fill:#dcfce7,stroke:#1A7F37,stroke-width:2px,color:{text}")
    lines.append(f"  classDef updNode fill:#fef3c7,stroke:#F4860C,stroke-width:2px,color:{text}")
    lines.append(f"  classDef delNode fill:#f3f4f6,stroke:#6b7280,stroke-width:2px,color:{text}")
    lines.append(f"  classDef decisionNode fill:#fef3c7,stroke:#d97706,stroke-width:2px")
    lines.append(f"  classDef popupNode fill:#fee2e2,stroke:#dc2626,stroke-width:2px")
    lines.append(f"  classDef apiNode fill:#ddf4ff,stroke:#0ea5e9,stroke-width:2px")
    lines.append(f"  classDef defaultNode fill:{bg_alt},stroke:{primary},stroke-width:2px,color:{text}")

    # Assign classes
    for cls, ids in classes_to_set.items():
        if ids:
            lines.append(f"  class {','.join(ids)} {cls}")

    mermaid_src = "\n".join(lines)

    # Legend
    legend_html = """
<div class="mermaid-legend">
  <span class="chip chip-new">Mới</span>
  <span class="chip chip-upd">Cập nhật</span>
  <span class="chip chip-del">Bỏ</span>
  <span class="chip chip-decision">Quyết định</span>
  <span class="chip chip-popup">Cửa sổ pop-up</span>
  <span class="chip chip-api">Chức năng server</span>
</div>"""

    # Pre tag will be rendered by mermaid.js in doc
    # Feedback 22/12/2026: tab 02 giờ gồm 2 phần — bảng danh sách TRƯỚC + sơ đồ SAU
    table_html = build_screen_list_table(nodes, tokens)
    return f'''<h2>Danh sách màn hình</h2>
{table_html}
<h3 style="margin-top:28px">Sơ đồ điều hướng giữa các màn</h3>
{legend_html}
<div class="mermaid-wrap"><pre class="mermaid">
{mermaid_src}
</pre></div>'''


def build_change_table(cr_json, tokens):
    """Tab 3: thống kê auto từ cr.json."""
    impacts = cr_json.get("impacts", [])
    # Group by axis × change_type
    stats = defaultdict(lambda: defaultdict(int))
    for imp in impacts:
        axis = imp.get("axis", "Unknown")
        ct = imp.get("change_type", "UPD")
        stats[axis][ct] += 1

    # Feedback 22/12/2026: tên trục tiếng Việt, bỏ NEW/UPD/DEL/IMPACT, dùng từ khách hiểu
    AXES = [("Screen", "Màn hình"), ("System", "Chức năng xử lý"),
            ("Database", "Cơ sở dữ liệu"), ("Business", "Quy tắc nghiệp vụ"),
            ("ThirdParty", "Kết nối bên ngoài"), ("Mockup", "Thành phần giao diện")]
    CHANGE_TYPES = [("NEW", "Thêm mới"), ("UPD", "Cập nhật"),
                    ("DEL", "Bỏ"), ("IMPACT", "Ảnh hưởng gián tiếp")]

    rows = ""
    for axis_key, axis_vi in AXES:
        s = stats[axis_key]
        total = sum(s.values())
        row_cls = "warn" if total == 0 else ""
        rows += f'<tr class="{row_cls}"><td><b>{esc(axis_vi)}</b></td>'
        for ct_key, _ct_vi in CHANGE_TYPES:
            v = s.get(ct_key, 0)
            cls = ct_key.lower() if v > 0 else "zero"
            rows += f'<td class="num {cls}">{v or "—"}</td>'
        rows += f'<td class="num total">{total}</td></tr>'

    total_new = sum(stats[a[0]].get("NEW", 0) for a in AXES)
    total_upd = sum(stats[a[0]].get("UPD", 0) for a in AXES)
    total_del = sum(stats[a[0]].get("DEL", 0) for a in AXES)
    total_impact = sum(stats[a[0]].get("IMPACT", 0) for a in AXES)
    grand = total_new + total_upd + total_del + total_impact
    rows += f'<tr class="grand"><td><b>Tổng</b></td><td class="num new">{total_new}</td><td class="num upd">{total_upd}</td><td class="num del">{total_del}</td><td class="num impact">{total_impact}</td><td class="num total">{grand}</td></tr>'

    # Feedback 22/12/2026: Vì sao đây là Change Request — chỉ 2 cột
    # (Yêu cầu + Vì sao cần). Bỏ Baseline + Tiêu chí (quá kỹ thuật cho khách).
    just_html = ""
    if cr_json.get("justification"):
        just_html = '<h3 style="margin-top:28px">Vì sao đây là yêu cầu thay đổi</h3>'
        just_html += '<table class="just-tbl"><thead><tr><th>Yêu cầu</th><th>Vì sao cần</th></tr></thead><tbody>'
        for j in cr_json["justification"]:
            just_html += f'<tr><td><b>{esc(j.get("request",""))}</b></td><td>{esc(j.get("why",""))}</td></tr>'
        just_html += '</tbody></table>'

    return f'''
<h2>Thống kê thay đổi</h2>
<table class="change-tbl">
<thead><tr><th>Loại thay đổi</th><th>Thêm mới</th><th>Cập nhật</th><th>Bỏ</th><th>Ảnh hưởng<br>gián tiếp</th><th>Tổng</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<p class="muted">Số liệu tự tổng hợp từ bảng phân tích ảnh hưởng. Chi tiết từng hạng mục xem file Impact.</p>
{just_html}
'''


def build_proposals_html(proposals, tokens):
    """Tab 4: split mockup + items table cho mỗi proposal."""
    if not proposals:
        return '<p class="muted">Chưa có màn đề xuất.</p>'

    parts = []
    BADGE_LABEL_VI = {"NEW": "Mới", "UPD": "Cập nhật", "DEL": "Bỏ"}
    for p in proposals:
        badge = p.get("badge", "NEW")
        badge_color = {"NEW": "#1A7F37", "UPD": "#F4860C", "DEL": "#6b7280"}.get(badge, "#6b7280")
        badge_label_vi = BADGE_LABEL_VI.get(badge, badge)

        # Items table — feedback 22/12: tiêu đề cột tiếng Việt
        items_html = ""
        if p.get("items"):
            items_html = '<h4>Các mục trên màn hình</h4><table class="items-tbl"><thead><tr><th>Số thứ tự</th><th>Mục</th><th>Loại</th><th>Quy tắc</th><th>Ghi chú</th></tr></thead><tbody>'
            for it in p["items"]:
                items_html += f'<tr><td>{it.get("no","")}</td><td><b>{esc(it.get("label",""))}</b></td><td>{esc(it.get("type",""))}</td><td>{esc(it.get("rule",""))}</td><td>{esc(it.get("note",""))}</td></tr>'
            items_html += '</tbody></table>'

        # Errors
        err_html = ""
        if p.get("errors"):
            err_html = '<h4>Các trường hợp lỗi</h4><table class="errors-tbl"><thead><tr><th>#</th><th>Khi nào xảy ra</th><th>Giao diện báo lỗi</th></tr></thead><tbody>'
            for e in p["errors"]:
                err_html += f'<tr><td>{e.get("no","")}</td><td>{esc(e.get("trigger",""))}</td><td>{esc(e.get("ui",""))}</td></tr>'
            err_html += '</tbody></table>'

        # Business — văn phong khách Nhật đọc được
        biz_html = ""
        if p.get("business"):
            b = p["business"]
            biz_html = f'<h4>Mô tả nghiệp vụ</h4><p><b>Mục đích:</b> {esc(b.get("purpose",""))}</p><p><b>Luồng thường (happy case):</b> {esc(b.get("happy_case",""))}</p>'

        parts.append(f'''
<section class="proposal">
  <div class="proposal-header">
    <h3>{esc(p.get("title","?"))}</h3>
    <span class="chip-badge" style="background:{badge_color}">{esc(badge_label_vi)}</span>
    <code class="baseline-ref">{esc(p.get("baseline_ref","—"))}</code>
  </div>
  <div class="proposal-body">
    <div class="mockup-wrap">
      <div class="mockup-frame">{p.get("mockup_html","<em>(Chưa có mockup)</em>")}</div>
      <p class="muted" style="text-align:center;font-size:11px">Màn hình đề xuất</p>
    </div>
    <div class="panel-wrap">
      {items_html}
      {err_html}
      {biz_html}
    </div>
  </div>
</section>''')

    return "<h2>Màn hình đề xuất</h2>" + "".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cr-view", required=True)
    ap.add_argument("--cr-json", required=True)
    ap.add_argument("--tokens")
    ap.add_argument("--components",
                    help="JSON từ scan-fe-components.py — inject component_css cho mockup")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    view = json.loads(Path(a.cr_view).read_text(encoding="utf-8"))
    cr = json.loads(Path(a.cr_json).read_text(encoding="utf-8"))

    # Component CSS (real từ FE) — override generic
    components_css = ""
    components_info = None
    if a.components and Path(a.components).is_file():
        comp = json.loads(Path(a.components).read_text(encoding="utf-8"))
        components_css = comp.get("component_css", "")
        components_info = comp

    # Tokens: ưu tiên components > --tokens > view.tokens > defaults
    tokens = view.get("tokens", {})
    if a.tokens and Path(a.tokens).is_file():
        tokens = json.loads(Path(a.tokens).read_text(encoding="utf-8"))
    # Nếu có components, override primary từ đó (đã scan thực tế)
    if components_info:
        tokens.setdefault("color", {})
        tokens["color"]["primary"] = components_info.get("primary", tokens["color"].get("primary", "#006DC6"))
        tokens["color"]["text"] = components_info.get("text", tokens["color"].get("text", "#242424"))
        tokens["color"]["bg"] = components_info.get("bg", tokens["color"].get("bg", "#ffffff"))
        tokens["color"]["success"] = components_info.get("green", tokens["color"].get("success", "#00a63c"))
        tokens["color"]["error"] = components_info.get("red", tokens["color"].get("error", "#dc2626"))
    # Fill missing with sensible defaults
    DEFAULTS = {
        "color": {"primary": "#006DC6", "primary_hover": "#0055a3", "text": "#242424",
                  "text_mut": "#6b7280", "bg": "#ffffff", "bg_alt": "#f8fafc",
                  "border": "#e2e8f0", "success": "#00A63C", "warning": "#F4860C",
                  "error": "#dc2626", "accent": "#17C1CE"},
        "font": {"family": '"Noto Sans JP", sans-serif', "size_base": "14px",
                 "size_h1": "20px", "size_h2": "16px"},
        "radius": "6px", "spacing": "16px",
    }
    for k, v in DEFAULTS.items():
        if isinstance(v, dict):
            tokens.setdefault(k, {})
            for sk, sv in v.items():
                tokens[k].setdefault(sk, sv)
        else:
            tokens.setdefault(k, v)

    # 4 tab contents
    tab1 = build_flow_svg(view.get("flow", {}), tokens)
    tab2 = build_screen_flow_svg(view.get("screen_flow", {}), tokens)
    tab3 = build_change_table(cr, tokens)
    tab4 = build_proposals_html(view.get("proposals", []), tokens)

    meta = view.get("meta", {})

    CSS = f"""
:root {{
  --primary: {tokens['color']['primary']};
  --primary-hover: {tokens['color']['primary_hover']};
  --text: {tokens['color']['text']};
  --text-mut: {tokens['color']['text_mut']};
  --bg: {tokens['color']['bg']};
  --bg-alt: {tokens['color']['bg_alt']};
  --border: {tokens['color']['border']};
  --success: {tokens['color']['success']};
  --warning: {tokens['color']['warning']};
  --error: {tokens['color']['error']};
  --accent: {tokens['color']['accent']};
  --radius: {tokens['radius']};
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg-alt); color: var(--text); font: {tokens['font']['size_base']}/1.5 {tokens['font']['family']}; }}
header {{ position: sticky; top: 0; background: var(--bg); border-bottom: 1px solid var(--border); padding: 12px 20px; z-index: 10; box-shadow: 0 1px 3px rgba(0,0,0,.05); }}
h1 {{ margin: 0 0 6px; font-size: {tokens['font']['size_h1']}; color: var(--text); }}
h2 {{ margin: 0 0 14px; font-size: {tokens['font']['size_h2']}; color: var(--primary); border-bottom: 2px solid var(--primary); padding-bottom: 6px; display: inline-block; }}
h3 {{ margin: 16px 0 10px; font-size: 15px; color: var(--text); }}
h4 {{ margin: 14px 0 8px; font-size: 13px; color: var(--text); }}
main {{ padding: 20px; max-width: 1800px; margin: 0 auto; }}
.meta-bar {{ color: var(--text-mut); font-size: 12px; margin: 4px 0 8px; }}
.tabs-bar {{ display: flex; gap: 4px; flex-wrap: wrap; }}
.tab {{ border: 1px solid var(--border); background: var(--bg-alt); color: var(--text); padding: 8px 18px; border-radius: 8px 8px 0 0; cursor: pointer; font: inherit; font-size: 14px; font-weight: 500; }}
.tab:hover {{ background: var(--bg); }}
.tab.on {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
.pane {{ background: var(--bg); border-radius: 0 10px 10px 10px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,.04); animation: fadeIn .15s; }}
@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
.muted {{ color: var(--text-mut); }}
code {{ background: var(--bg-alt); padding: 2px 6px; border-radius: 3px; font-size: 12px; }}
.flow-svg {{ max-width: 100%; height: auto; display: block; margin-top: 10px; }}

/* Mermaid */
.mermaid-wrap {{ background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 20px; overflow-x: auto; margin-top: 12px; }}
.mermaid-wrap .mermaid {{ text-align: center; min-height: 100px; }}
.mermaid-wrap .mermaid svg {{ max-width: 100%; height: auto; }}
.mermaid-legend {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 10px 0; }}
.mermaid-legend .chip {{ padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; border: 1px solid; }}
.mermaid-legend .chip-new {{ background: #dcfce7; color: #1A7F37; border-color: #1A7F37; }}
.mermaid-legend .chip-upd {{ background: #fef3c7; color: #F4860C; border-color: #F4860C; }}
.mermaid-legend .chip-del {{ background: #f3f4f6; color: #6b7280; border-color: #6b7280; }}
.mermaid-legend .chip-decision {{ background: #fef3c7; color: #d97706; border-color: #d97706; }}
.mermaid-legend .chip-popup {{ background: #fee2e2; color: #dc2626; border-color: #dc2626; }}
.mermaid-legend .chip-api {{ background: #ddf4ff; color: #0ea5e9; border-color: #0ea5e9; }}

/* Screen list table */
.screen-list-tbl th {{ background: var(--bg-alt); }}
.screen-list-tbl th:nth-child(1), .screen-list-tbl td:nth-child(1) {{ width: 50px; text-align: center; }}
.screen-list-tbl th:nth-child(2), .screen-list-tbl td:nth-child(2) {{ width: 180px; }}
.screen-list-tbl th:nth-child(4), .screen-list-tbl td:nth-child(4) {{ width: 140px; text-align: center; }}
.screen-list-tbl tbody tr:hover {{ background: var(--bg-alt); }}
.screen-badge {{ display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }}

/* Tables */
table {{ border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 13px; }}
th, td {{ border: 1px solid var(--border); padding: 8px 10px; text-align: left; vertical-align: top; }}
th {{ background: var(--bg-alt); font-weight: 600; color: var(--text); }}
td.num {{ text-align: center; font-weight: 600; }}
td.num.zero {{ color: var(--text-mut); font-weight: 400; }}
td.num.new {{ color: var(--success); }}
td.num.upd {{ color: var(--warning); }}
td.num.del {{ color: var(--text-mut); text-decoration: line-through; }}
td.num.impact {{ color: var(--accent); }}
td.num.total {{ background: var(--bg-alt); font-size: 14px; color: var(--primary); }}
tr.grand {{ background: var(--bg-alt); }}
tr.grand td {{ font-weight: 700; }}
tr.warn td:first-child {{ color: var(--warning); }}

/* Change table */
.change-tbl {{ max-width: 760px; }}
.just-tbl td:nth-child(2) {{ max-width: 280px; }}
.just-tbl small {{ color: var(--text-mut); font-style: italic; }}

/* Proposals (split layout) */
.proposal {{ border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: 24px; overflow: hidden; }}
.proposal-header {{ background: var(--bg-alt); padding: 12px 16px; display: flex; align-items: center; gap: 12px; border-bottom: 1px solid var(--border); }}
.proposal-header h3 {{ margin: 0; flex: 1; font-size: 15px; }}
.proposal-header .baseline-ref {{ margin-left: auto; }}
.chip-badge {{ color: #fff; padding: 3px 10px; border-radius: 12px; font-size: 11px; font-weight: 700; letter-spacing: .5px; }}
.proposal-body {{ display: grid; grid-template-columns: minmax(360px, 1fr) minmax(360px, 1fr); gap: 20px; padding: 20px; }}
.mockup-wrap {{ background: var(--bg-alt); padding: 16px; border-radius: var(--radius); }}
.mockup-frame {{ background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; min-height: 240px; }}
.panel-wrap {{ overflow-x: auto; }}
.items-tbl th:first-child, .items-tbl td:first-child {{ width: 40px; text-align: center; }}
.errors-tbl {{ margin-top: 12px; }}
.errors-tbl td:first-child {{ width: 40px; text-align: center; }}

/* Mockup default component CSS (inject vào .mockup-frame .screen, .btn-primary, .input...) */
.mockup-frame .screen {{ background: var(--bg); border-radius: var(--radius); overflow: hidden; }}
.mockup-frame .screen-header {{ background: var(--primary); color: #fff; padding: 12px 16px; font-weight: 600; font-size: 14px; }}
.mockup-frame .screen-body {{ padding: 16px; }}
.mockup-frame .screen-body > * + * {{ margin-top: 12px; }}
.mockup-frame label {{ display: block; font-weight: 500; font-size: 12px; color: var(--text); margin-bottom: 4px; }}
.mockup-frame input, .mockup-frame select, .mockup-frame textarea {{ width: 100%; padding: 8px 10px; border: 1px solid var(--border); border-radius: 4px; font: inherit; font-size: 13px; background: var(--bg); }}
.mockup-frame input:focus {{ outline: 2px solid var(--primary); outline-offset: -1px; }}
.mockup-frame .btn-primary {{ background: var(--primary); color: #fff; border: none; padding: 10px 18px; border-radius: 4px; cursor: pointer; font: inherit; font-weight: 600; font-size: 13px; }}
.mockup-frame .btn-primary:hover {{ background: var(--primary-hover); }}
.mockup-frame .btn-secondary {{ background: var(--bg); color: var(--primary); border: 1px solid var(--primary); padding: 10px 18px; border-radius: 4px; cursor: pointer; font: inherit; font-weight: 600; font-size: 13px; }}
.mockup-frame .table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
.mockup-frame .table th, .mockup-frame .table td {{ padding: 8px; border-bottom: 1px solid var(--border); text-align: left; }}
.mockup-frame .table th {{ background: var(--bg-alt); font-weight: 600; }}
.mockup-frame .chip-new {{ background: #dcfce7; color: var(--success); padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: 600; }}
.mockup-frame .chip-upd {{ background: #fef3c7; color: var(--warning); padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: 600; }}
.mockup-frame .alert-error {{ background: #fee2e2; color: var(--error); padding: 8px 12px; border-radius: 4px; border-left: 3px solid var(--error); font-size: 13px; }}
.mockup-frame .modal {{ border: 2px solid var(--border); border-radius: var(--radius); padding: 16px; box-shadow: 0 4px 12px rgba(0,0,0,.1); max-width: 400px; margin: 0 auto; }}
.err-list {{ padding-left: 0; list-style: none; }}
.err-list li {{ padding: 8px 0; border-bottom: 1px dashed var(--border); }}
.chip-err {{ background: #fee2e2; color: var(--error); padding: 2px 8px; border-radius: 10px; font-size: 12px; font-weight: 600; }}
"""

    JS = """
const panes = ['flow', 'screen_flow', 'change', 'proposals'];
function show(id) {
  document.querySelectorAll('.pane').forEach(p => p.hidden = p.id !== id);
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('on', t.dataset.pane === id));
  try { localStorage.setItem('cr-view-tab', id); } catch(e) {}
}
document.querySelectorAll('.tab').forEach(t => t.onclick = () => show(t.dataset.pane));
try { const s = localStorage.getItem('cr-view-tab'); if (s) show(s); } catch(e) {}
"""

    doc = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(meta.get('cr_title','Yêu cầu thay đổi'))}</title>
<style>{CSS}
{components_css}
</style>
</head>
<body>
<header>
  <h1>Yêu cầu thay đổi: {esc(meta.get('cr_title','?'))}</h1>
  <div class="meta-bar">Dựa trên hệ thống hiện tại: <code>{esc(meta.get('baseline_version','?'))}</code></div>
  <div class="tabs-bar">
    <button class="tab on" data-pane="flow">① Luồng nghiệp vụ</button>
    <button class="tab" data-pane="screen_flow">② Danh sách màn hình</button>
    <button class="tab" data-pane="change">③ Thống kê thay đổi</button>
    <button class="tab" data-pane="proposals">④ Màn hình đề xuất</button>
  </div>
</header>
<main>
  <section class="pane" id="flow">{tab1}</section>
  <section class="pane" id="screen_flow" hidden>{tab2}</section>
  <section class="pane" id="change" hidden>{tab3}</section>
  <section class="pane" id="proposals" hidden>{tab4}</section>
</main>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.0/dist/mermaid.min.js"></script>
<script>
  if (window.mermaid) {{
    mermaid.initialize({{
      startOnLoad: true,
      theme: 'neutral',
      securityLevel: 'loose',
      flowchart: {{ curve: 'basis', padding: 20, nodeSpacing: 50, rankSpacing: 60, htmlLabels: true, useMaxWidth: true }},
      fontFamily: '"Noto Sans JP", "Hiragino Kaku Gothic Pro", sans-serif'
    }});
  }}
</script>
<script>{JS}</script>
</body>
</html>"""

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print(json.dumps({
        "out": str(out),
        "size_kb": out.stat().st_size // 1024,
        "proposals": len(view.get("proposals", [])),
        "flow_steps": len(view.get("flow", {}).get("steps", [])),
        "screen_nodes": len(view.get("screen_flow", {}).get("nodes", [])),
        "impacts_in_cr": len(cr.get("impacts", [])),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
