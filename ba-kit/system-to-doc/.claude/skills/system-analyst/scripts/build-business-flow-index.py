#!/usr/bin/env python3
"""Build BUSINESS_FLOW.html = index page cho N flow HTML (feedback 17/12/2026).

Usage:
    python3 build-business-flow-index.py <flows-dir> <out-dir> \
        --system <name> [--embed]

Thay thế `index.py` của HongDT skill — nhiều thông tin hơn:
- Mỗi flow: title · actor · steps · exceptions · source
- Nhóm theo business (A, B, C...) — mỗi business = 1 section
- Bảng tổng ở trên: business → use-cases → #APIs → #Steps → #Exceptions
- 2 ngôn ngữ VI/JA toggle
- Link mở từng flow HTML riêng
"""
import argparse, html, json, re, sys
from collections import defaultdict
from pathlib import Path

def esc(s): return html.escape(str(s), quote=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flows_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--system", default="")
    a = ap.parse_args()

    flows_dir = Path(a.flows_dir)
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    items = []
    for jf in sorted(flows_dir.glob("*.json")):
        d = json.loads(jf.read_text(encoding="utf-8"))
        if "main" not in d:
            continue
        html_file = jf.stem + ".html"
        biz_id = d["id"].split("-")[0].upper() if "-" in d["id"] else "?"
        actor = next((a_["name"] for a_ in d["actors"]
                      if a_["id"] not in ("system", "external")), ["", ""])
        items.append({
            "id": d["id"],
            "biz_id": biz_id,
            "title": d["title"],
            "goal": d.get("goal", ["", ""]),
            "actor": actor,
            "html": html_file,
            "n_steps": len(d["main"]["steps"]),
            "n_exceptions": len(d.get("exceptions", [])),
            "source": d.get("source", ""),
        })

    # Group by biz_id
    by_biz = defaultdict(list)
    for it in items:
        by_biz[it["biz_id"]].append(it)

    # Summary table
    summary_rows = []
    for biz, flows in sorted(by_biz.items()):
        for f in flows:
            summary_rows.append(f"""<tr>
                <td>{esc(biz)}</td>
                <td><a href="{esc(f['html'])}">
                    <span class="l-ja">{esc(f['title'][0])}</span>
                    <span class="l-vi">{esc(f['title'][1])}</span>
                </a></td>
                <td>
                    <span class="l-ja">{esc(f['actor'][0])}</span>
                    <span class="l-vi">{esc(f['actor'][1])}</span>
                </td>
                <td class="num">{f['n_steps']}</td>
                <td class="num {'warn' if f['n_exceptions']>0 else ''}">{f['n_exceptions']}</td>
                <td class="src">{esc(f['source'])}</td>
            </tr>""")

    # Section per biz
    sections = []
    for biz, flows in sorted(by_biz.items()):
        cards = []
        for f in flows:
            cards.append(f"""<a class="card" href="{esc(f['html'])}">
                <div class="card-title">
                    <span class="l-ja">{esc(f['title'][0])}</span>
                    <span class="l-vi">{esc(f['title'][1])}</span>
                </div>
                <div class="card-meta">
                    <span class="badge">
                        <span class="l-ja">{esc(f['actor'][0])}</span>
                        <span class="l-vi">{esc(f['actor'][1])}</span>
                    </span>
                    <span class="badge">
                        <span class="l-ja">{f['n_steps']} ステップ</span>
                        <span class="l-vi">{f['n_steps']} bước</span>
                    </span>
                    {'<span class="badge warn"><span class="l-ja">' + str(f['n_exceptions']) + ' 異常</span><span class="l-vi">' + str(f['n_exceptions']) + ' sự cố</span></span>' if f['n_exceptions'] > 0 else ''}
                </div>
                <div class="card-goal">
                    <span class="l-ja">{esc(f['goal'][0])}</span>
                    <span class="l-vi">{esc(f['goal'][1])}</span>
                </div>
            </a>""")
        sections.append(f"""<section class="biz-section">
            <h2>Business {esc(biz)}</h2>
            <div class="cards">{''.join(cards)}</div>
        </section>""")

    total_flows = len(items)
    total_exc = sum(f["n_exceptions"] for f in items)
    total_apis_source = sum(
        int(re.search(r"(\d+) API", f["source"]).group(1)) if re.search(r"(\d+) API", f["source"]) else 0
        for f in items
    )

    CSS = """
:root{--bg:#fff;--fg:#1f2937;--mut:#6b7280;--lane0:#f8fafc;--lane1:#f1f5f9;--lab:#e2e8f0;--ok:#e0f2fe;--okb:#0284c7;--bad:#dc2626;--badbg:#fee2e2;--fix:#fef3c7;--fixb:#d97706;--border:#e5e7eb}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f172a;--fg:#e5e7eb;--mut:#94a3b8;--lane0:#111c33;--lane1:#0f172a;--lab:#1e293b;--ok:#0c4a6e;--okb:#38bdf8;--bad:#f87171;--badbg:#450a0a;--fix:#422006;--fixb:#fbbf24;--border:#1e293b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,"Hiragino Sans","Noto Sans JP",sans-serif}
header,main{max-width:1280px;margin:0 auto;padding:16px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:24px 0 10px;color:var(--okb);border-bottom:2px solid var(--okb);padding-bottom:4px}
.goal{color:var(--mut);margin:0}
.bar{display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap}
.lang{border:1px solid var(--lab);background:var(--lane1);color:var(--fg);padding:6px 12px;border-radius:6px;cursor:pointer;font:inherit}
.lang.on{background:var(--okb);color:#fff;border-color:var(--okb)}
.stats{display:flex;gap:16px;margin:12px 0;flex-wrap:wrap}
.stat{background:var(--lane1);border:1px solid var(--border);border-radius:8px;padding:10px 14px}
.stat b{font-size:20px;color:var(--okb)}
table{border-collapse:collapse;width:100%;margin:12px 0 24px}
th,td{border:1px solid var(--border);padding:8px 10px;text-align:left;vertical-align:top;font-size:13px}
th{background:var(--lane1);font-weight:600}
td.num{text-align:center;font-weight:600}
td.num.warn,.badge.warn{color:var(--bad)}
td.src{font-size:11px;color:var(--mut)}
tr:hover{background:var(--lane1)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.card{display:block;text-decoration:none;color:inherit;background:var(--lane1);border:1px solid var(--border);border-radius:8px;padding:12px;transition:all .15s}
.card:hover{border-color:var(--okb);transform:translateY(-1px);box-shadow:0 4px 12px rgba(0,0,0,.08)}
.card-title{font-weight:600;font-size:14px;margin-bottom:6px}
.card-meta{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px}
.badge{background:var(--ok);color:var(--okb);border-radius:4px;padding:2px 8px;font-size:11px;font-weight:600}
.badge.warn{background:var(--badbg);color:var(--bad)}
.card-goal{color:var(--mut);font-size:12px}
.note{color:var(--mut);font-size:12px;margin:8px 0}
body[data-lang=ja] .l-vi{display:none}body[data-lang=vi] .l-ja{display:none}
"""

    JS = """
const B=document.body;
function setLang(l){B.dataset.lang=l;try{localStorage.setItem('bf-lang',l)}catch(e){}document.querySelectorAll('.lang').forEach(b=>b.classList.toggle('on',b.dataset.l===l))}
let sv='vi';try{sv=localStorage.getItem('bf-lang')||'vi'}catch(e){}setLang(sv);
document.querySelectorAll('.lang').forEach(b=>b.onclick=()=>setLang(b.dataset.l));
"""

    doc = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Business Flow — {esc(a.system)}</title><style>{CSS}</style></head>
<body data-lang="vi">
<header>
<h1><span class="l-ja">ビジネスフロー総覧 — {esc(a.system)}</span><span class="l-vi">Tổng quan Business Flow — {esc(a.system)}</span></h1>
<p class="goal">
<span class="l-ja">ソースコードから抽出した {total_flows} 個の use-case フロー。各フローは正常系＋異常系を含む（1 Business = 1 use-case グループ）。</span>
<span class="l-vi">{total_flows} use-case trích tự động từ source code. Mỗi flow gồm luồng chính + luồng bất thường (1 Business = 1 nhóm use-case).</span>
</p>
<div class="bar">
<span class="lang" data-l="ja">日本語</span>
<span class="lang" data-l="vi">Tiếng Việt</span>
</div>
<div class="stats">
<div class="stat"><b>{len(by_biz)}</b><br>
<span class="l-ja">Business</span><span class="l-vi">Nghiệp vụ</span></div>
<div class="stat"><b>{total_flows}</b><br>
<span class="l-ja">Use-case</span><span class="l-vi">Chức năng</span></div>
<div class="stat"><b>{total_exc}</b><br>
<span class="l-ja">異常ケース</span><span class="l-vi">Trường hợp bất thường</span></div>
<div class="stat"><b>{total_apis_source}</b><br>
<span class="l-ja">API analyzed</span><span class="l-vi">API đã phân tích</span></div>
</div>
</header>
<main>
<h2><span class="l-ja">サマリー</span><span class="l-vi">Bảng tổng hợp</span></h2>
<table>
<thead><tr>
<th>Biz</th>
<th><span class="l-ja">Use-case</span><span class="l-vi">Chức năng</span></th>
<th><span class="l-ja">Actor</span><span class="l-vi">Người thực hiện</span></th>
<th><span class="l-ja">#Step</span><span class="l-vi">#Bước</span></th>
<th><span class="l-ja">#異常</span><span class="l-vi">#Sự cố</span></th>
<th><span class="l-ja">出典</span><span class="l-vi">Nguồn</span></th>
</tr></thead>
<tbody>{''.join(summary_rows)}</tbody>
</table>
<p class="note">
<span class="l-ja">👉 use-case 名をクリックして詳細（ステップ図＋異常系）を開きます。</span>
<span class="l-vi">👉 Bấm tên use-case để mở flow chi tiết (sơ đồ bước + nhánh bất thường).</span>
</p>
{''.join(sections)}
</main>
<script>{JS}</script>
</body></html>"""

    out_file = out_dir / "BUSINESS_FLOW.html"
    out_file.write_text(doc, encoding="utf-8")
    print(json.dumps({"out": str(out_file), "flows": total_flows, "biz": len(by_biz),
                      "exceptions": total_exc}, ensure_ascii=False))

if __name__ == "__main__":
    sys.exit(main() or 0)
