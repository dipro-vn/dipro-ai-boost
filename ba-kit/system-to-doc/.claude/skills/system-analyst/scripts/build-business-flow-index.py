#!/usr/bin/env python3
"""Build BUSINESS_FLOW.html MONOLITHIC có tabs — feedback 21/12/2026.

Tất cả flow nằm trong 1 file, dùng tabs chuyển qua lại. Per-flow HTML riêng
di chuyển vào `04_Flow/flows/` subfolder (ẩn, chỉ dùng cho người tò mò xem từng
file riêng).

Tab layout:
    [Tổng quan] [SC-A] [SC-B] [SC-C] ...
      ↓
    - Tab Tổng quan: bảng tổng + ảnh sequence-overview.png + cards per actor
    - Tab SC-*: embed nội dung của file flow HTML (SVG + legend + exceptions)

Usage:
    python3 build-business-flow-index.py <flows-dir> <out-dir> \\
        --scenarios <_internal>/scenarios.json \\
        --archify-dir <_internal>/archify \\
        --system <name>
"""
import argparse, html, json, re, shutil, sys
from collections import defaultdict
from pathlib import Path


def esc(s): return html.escape(str(s), quote=True)


def extract_body(html_text):
    """Trích + làm sạch body HongDT cho monolithic:
    - Bỏ <header> (title + bar tabs ngôn ngữ)
    - Unwrap <main> → giữ direct children
    - **RENAME inner `<div class="pane">` → `<div class="flow-sec">`** để tránh
      xung đột selector với outer `<section class="pane">` của monolithic
      (feedback 22/12: BUSINESS_FLOW.html không load được vì JS pane() hide
      inner .pane khi chỉ cần hide outer section)
    - Bỏ `hidden` attribute → show cả 正常系 + 異常系 nối tiếp
    - Bỏ instruction text "Bấm ⚠ đỏ để xem..."
    """
    m = re.search(r'<body[^>]*>(.*?)</body>', html_text, re.S)
    if not m:
        return html_text
    body = m.group(1)
    body = re.sub(r'<header[^>]*>.*?</header>', '', body, flags=re.S)
    # STRIP <script> trong body (HongDT có JS `const B=document.body` → trùng tên khi
    # embed nhiều flow vào 1 doc, gây SyntaxError "Identifier 'B' has already been declared")
    body = re.sub(r'<script[^>]*>.*?</script>', '', body, flags=re.S)
    # RENAME inner pane → flow-sec để KHÔNG match CSS selector outer .pane
    body = re.sub(r'<div\s+class="pane"([^>]*?)>', r'<div class="flow-sec"\1>', body)
    # Bỏ hidden attr của flow-sec (hiện tất cả)
    body = re.sub(r'<div\s+class="flow-sec"([^>]*?)\s+hidden\s*', r'<div class="flow-sec"\1 ', body)
    body = re.sub(r'<main[^>]*>', '', body)
    body = re.sub(r'</main>', '', body)
    body = re.sub(r'<p class="goal">[^<]*⚠[^<]*</p>', '', body)
    return body


def extract_head_styles(html_text):
    """Trích <style>...</style> của HongDT."""
    styles = re.findall(r'<style[^>]*>(.*?)</style>', html_text, re.S)
    return "\n".join(styles)


def extract_head_scripts(html_text):
    """Trích <script>...</script> (inline) của HongDT."""
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', html_text, re.S)
    return "\n".join(scripts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flows_dir", help="Thư mục chứa flow HTML đã render bởi flow-file")
    ap.add_argument("out_dir", help="04_Flow/ output folder")
    ap.add_argument("--scenarios", help="scenarios.json để lấy metadata end-to-end")
    ap.add_argument("--archify-dir", help="Thư mục chứa sequence-*.png")
    ap.add_argument("--system", default="")
    a = ap.parse_args()

    flows_dir = Path(a.flows_dir)
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sub_flows = out_dir / "flows"
    sub_flows.mkdir(exist_ok=True)

    # Load scenarios metadata (optional)
    scen_by_id = {}
    actors = []
    overview_png = None
    per_actor_png = {}
    if a.scenarios and Path(a.scenarios).is_file():
        scen_data = json.loads(Path(a.scenarios).read_text(encoding="utf-8"))
        actors = scen_data.get("actors", [])
        for sc in scen_data.get("scenarios", []):
            scen_by_id[sc["id"]] = sc

    if a.archify_dir and Path(a.archify_dir).is_dir():
        arch = Path(a.archify_dir)
        if (arch / "sequence-overview.png").is_file():
            overview_png = arch / "sequence-overview.png"
        for a_ in actors:
            png = arch / f"sequence-{a_['id']}.png"
            if png.is_file():
                per_actor_png[a_["id"]] = png

    # Move + collect per-flow HTMLs
    flow_items = []
    for html_file in sorted(flows_dir.glob("*.html")):
        if html_file.name in ("BUSINESS_FLOW.html", "index.html"):
            continue
        # Move vào subfolder
        new_path = sub_flows / html_file.name
        shutil.copyfile(html_file, new_path)
        content = html_file.read_text(encoding="utf-8")
        body = extract_body(content)
        style = extract_head_styles(content)
        script = extract_head_scripts(content)
        flow_id = html_file.stem
        # Lookup scenario — scenarios-to-flows.py strip "sc-" prefix khi slug.
        # scen_id "SC-A-dang-ky" → flow stem "a-dang-ky" (lowercase, không có sc-)
        sc = None
        for sid, s in scen_by_id.items():
            norm_sid = sid.lower().removeprefix("sc-")
            if flow_id.lower() == norm_sid or flow_id.lower().startswith(norm_sid):
                sc = s
                break
        title_vi = sc["title_vi"] if sc else flow_id
        title_ja = sc.get("title_ja", "") if sc else ""
        actor = sc.get("main_actor", "") if sc else ""
        n_msgs = len(sc.get("messages", [])) if sc else 0
        n_excs = len(sc.get("exceptions", [])) if sc else 0

        flow_items.append({
            "id": flow_id, "title_vi": title_vi, "title_ja": title_ja,
            "actor": actor, "n_msgs": n_msgs, "n_excs": n_excs,
            "body": body, "style": style, "script": script,
            "sub_path": f"flows/{html_file.name}",
        })

    # Collect all unique styles (bỏ scripts HongDT — monolithic có tab control riêng)
    all_styles = "\n".join(set(f["style"] for f in flow_items))
    # Giữ 1 script nhỏ: click badge ⚠ scroll tới exception
    badge_script = """
document.querySelectorAll('[data-exc]').forEach(el=>{
  el.onclick=(e)=>{
    e.stopPropagation();
    const id=el.dataset.exc;
    const sec=el.closest('.pane')?.querySelector('#'+CSS.escape(id));
    if(sec){sec.style.outline='2px solid var(--bad)';sec.scrollIntoView({behavior:'smooth',block:'center'});
      setTimeout(()=>sec.style.outline='none',2000);}
  };
});
"""
    all_scripts = badge_script

    # Overview tab content
    actors_map = {a_["id"]: a_ for a_ in actors}
    overview_html = f"""
<h2>Tổng quan hệ thống — {esc(a.system)}</h2>
<p class="desc">{len(flow_items)} luồng nghiệp vụ end-to-end, {len(actors)} actor tham gia. Mỗi luồng là 1 tab bên trên.</p>
""" + (f'<figure class="overview-pic"><img src="archify/sequence-overview.png" alt="Sequence tổng quan" loading="lazy"><figcaption>Hình: Sequence tổng quan tất cả scenario (vẽ bằng Archify)</figcaption></figure>' if overview_png else "") + """
<h3>Theo actor</h3>
<div class="actor-cards">
"""
    for a_ in actors:
        aid = a_["id"]
        png_html = ""
        if aid in per_actor_png:
            png_html = f'<img src="archify/sequence-{aid}.png" alt="Sequence {aid}" loading="lazy" class="actor-thumb">'
        n_in_flows = sum(1 for sc in scen_by_id.values() if aid in sc.get("participants", []))
        overview_html += f"""
<div class="actor-card">
  <h4>{esc(a_.get('label_vi', aid))} <small>{esc(a_.get('label_ja',''))}</small></h4>
  <p><b>{n_in_flows}</b> luồng tham gia</p>
  {png_html}
</div>
"""
    overview_html += "</div>"

    # Summary table
    overview_html += "<h3>Bảng tổng hợp scenario</h3>\n"
    overview_html += "<table><thead><tr><th>Scenario</th><th>Tên</th><th>Actor chính</th><th>Participants</th><th>#Msg</th><th>#Exc</th></tr></thead><tbody>"
    for sid, sc in sorted(scen_by_id.items()):
        parts = ", ".join(sc.get("participants", []))
        overview_html += f"""<tr>
<td><code>{esc(sid)}</code></td>
<td>{esc(sc.get('title_vi',''))}</td>
<td>{esc(sc.get('main_actor',''))}</td>
<td>{esc(parts)}</td>
<td class="num">{len(sc.get('messages', []))}</td>
<td class="num {'warn' if sc.get('exceptions') else ''}">{len(sc.get('exceptions', []))}</td>
</tr>"""
    overview_html += "</tbody></table>"

    # Tab headers
    tab_buttons = '<button class="tab on" data-pane="overview">📊 Tổng quan</button>'
    tab_panes = f'<section class="pane" id="overview">{overview_html}</section>'

    for i, f in enumerate(flow_items):
        tab_buttons += f'<button class="tab" data-pane="{esc(f["id"])}">{esc(f["title_vi"][:40])}{"…" if len(f["title_vi"])>40 else ""}</button>'
        # Thêm scenario heading rõ ràng trong mỗi tab (feedback 22/12: title xám quá nhỏ)
        actor_label = next((a_.get("label_vi","") for a_ in actors if a_["id"] == f.get("actor","")), f.get("actor",""))
        header_bar = f"""
<div class="flow-heading">
  <h2>{esc(f['title_vi'])}</h2>
  <div class="flow-meta">
    <span class="chip actor">👤 {esc(actor_label)}</span>
    <span class="chip">🔗 {f['n_msgs']} bước</span>
    <span class="chip warn">⚠ {f['n_excs']} ngoại lệ</span>
    <a class="chip link" href="flows/{esc(f['id'])}.html" target="_blank">↗ Mở file riêng</a>
  </div>
</div>
"""
        tab_panes += f'<section class="pane" id="{esc(f["id"])}" hidden>{header_bar}{f["body"]}</section>'

    CSS = """
:root{--bg:#fff;--fg:#1f2937;--mut:#6b7280;--lane0:#f8fafc;--lane1:#f1f5f9;--lab:#e2e8f0;--ok:#e0f2fe;--okb:#0284c7;--bad:#dc2626;--badbg:#fee2e2;--fix:#fef3c7;--fixb:#d97706;--border:#e5e7eb}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f172a;--fg:#e5e7eb;--mut:#94a3b8;--lane0:#111c33;--lane1:#0f172a;--lab:#1e293b;--ok:#0c4a6e;--okb:#38bdf8;--bad:#f87171;--badbg:#450a0a;--fix:#422006;--fixb:#fbbf24;--border:#1e293b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,"Hiragino Sans","Noto Sans JP",sans-serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--border);padding:12px 16px;z-index:10}
main{padding:16px;max-width:1800px;margin:0 auto}
h1{font-size:20px;margin:0 0 8px}h2{font-size:18px;margin:16px 0 8px}h3{font-size:15px;margin:16px 0 8px;color:var(--okb)}
.desc{color:var(--mut);margin:4px 0 12px}
.tabs-bar{display:flex;gap:4px;flex-wrap:wrap;padding-top:8px;overflow-x:auto}
.tab{border:1px solid var(--border);background:var(--lane1);color:var(--fg);padding:6px 14px;border-radius:6px 6px 0 0;cursor:pointer;font:inherit;font-size:13px;white-space:nowrap;flex-shrink:0}
.tab:hover{background:var(--lane0)}
.tab.on{background:var(--okb);color:#fff;border-color:var(--okb)}
.pane{animation:fadeIn .15s ease-out}@keyframes fadeIn{from{opacity:0}to{opacity:1}}
table{border-collapse:collapse;width:100%;margin:12px 0}
th,td{border:1px solid var(--border);padding:8px 10px;text-align:left;vertical-align:top;font-size:13px}
th{background:var(--lane1);font-weight:600}
td.num{text-align:center;font-weight:600}
td.num.warn{color:var(--bad)}
.actor-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;margin:12px 0}
.actor-card{background:var(--lane1);border:1px solid var(--border);border-radius:8px;padding:12px}
.actor-card h4{margin:0 0 6px;font-size:14px}.actor-card small{color:var(--mut);font-weight:400;margin-left:6px}
.actor-thumb{width:100%;height:auto;border:1px solid var(--border);border-radius:4px;margin-top:8px;cursor:zoom-in}
.actor-thumb:hover{box-shadow:0 2px 8px rgba(0,0,0,.15)}
.overview-pic{text-align:center;margin:16px 0}
.overview-pic img{max-width:100%;border:1px solid var(--border);border-radius:8px}
.overview-pic figcaption{color:var(--mut);font-size:12px;margin-top:6px}
.flow-heading{background:linear-gradient(135deg,var(--okb) 0%,#0369a1 100%);color:#fff;padding:16px 20px;border-radius:10px;margin:8px 0 20px}
.flow-heading h2{margin:0;color:#fff;font-size:20px;font-weight:700;text-shadow:0 1px 2px rgba(0,0,0,.2)}
.flow-meta{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
.chip{background:rgba(255,255,255,.15);color:#fff;padding:4px 10px;border-radius:14px;font-size:12px;font-weight:600;border:1px solid rgba(255,255,255,.25)}
.chip.actor{background:rgba(255,255,255,.25)}
.chip.warn{background:rgba(248,113,113,.3);border-color:rgba(248,113,113,.5)}
.chip.link{text-decoration:none;cursor:pointer}.chip.link:hover{background:rgba(255,255,255,.3)}
/* Nested inner sections của HongDT — không còn conflict vì đổi class → flow-sec */
.flow-sec{display:block;margin:12px 0}
"""

    JS = """
const B=document.body;
function pane(id){
  document.querySelectorAll('.pane').forEach(p=>p.hidden=p.id!==id);
  document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('on',t.dataset.pane===id));
  try{localStorage.setItem('bf-tab',id)}catch(e){}
}
document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>pane(t.dataset.pane));
try{const s=localStorage.getItem('bf-tab');if(s && document.getElementById(s))pane(s)}catch(e){}
// Click thumb mở full ảnh
document.querySelectorAll('.actor-thumb,.overview-pic img').forEach(img=>{
  img.onclick=()=>window.open(img.src,'_blank');
});
"""

    doc = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Business Flow — {esc(a.system)}</title>
<style>{CSS}
/* Styles kế thừa từ per-flow HTML (HongDT render.py) */
{all_styles}
</style>
</head>
<body data-lang="vi">
<header>
<h1>Business Flow — {esc(a.system)} <small style="color:var(--mut);font-weight:400">{len(flow_items)} luồng · {len(actors)} actor</small></h1>
<div class="tabs-bar">{tab_buttons}</div>
</header>
<main>{tab_panes}</main>
<script>{JS}
{all_scripts}
</script>
</body></html>"""

    out_file = out_dir / "BUSINESS_FLOW.html"
    out_file.write_text(doc, encoding="utf-8")
    # Clean up: xoá flat HTMLs ngoài root (chỉ còn trong flows/)
    for html_file in flows_dir.glob("*.html"):
        if html_file.name != "BUSINESS_FLOW.html":
            html_file.unlink()

    print(json.dumps({
        "out": str(out_file),
        "flows": len(flow_items),
        "actors": len(actors),
        "sub_flows_dir": str(sub_flows),
        "overview_embedded": overview_png is not None,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main() or 0)
