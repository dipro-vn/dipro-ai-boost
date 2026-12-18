#!/usr/bin/env python3
"""flow JSON -> 1ファイル HTML（スイムレーン図・正常系＋異常系・日越切替）。
使い方: python3 render.py <flow.json> --out <出力フォルダ>
"""
import argparse, html, json, re, sys
from pathlib import Path
SHOW_TBD = True  # 異常の「要確認」(tbd) を図に出す

LANE_H, LABEL_W, COL_W, BOX_W, BOX_H, PAD = 120, 130, 200, 164, 62, 20


def esc(s):
    return html.escape(str(s), quote=True)


def _cw(c, fs):
    """1文字の幅（px）の目安。全角＝fs、半角＝fs×0.56"""
    return fs * (0.56 if ord(c) < 0x2E80 else 1.0)


NO_HEAD = set("、。，．・：；）」』】〕〉》！？ー〜…")  # 行の頭に来ない文字（前の行に付ける）


def wrap_px(text, maxw, fs):
    """幅（px）で折り返す。半角の語はまとめ、全角は1文字ずつ。行は切り捨てない"""
    toks = re.findall(r"\s+|[\u2E80-\uFFFF]|[^\s\u2E80-\uFFFF]+", str(text))
    lines, cur, w = [], "", 0.0
    for tk in toks:
        if tk.isspace():
            if cur:
                cur += " "; w += fs * 0.3
            continue
        tw = sum(_cw(c, fs) for c in tk)
        if w + tw > maxw and cur.strip() and not (len(tk) == 1 and tk in NO_HEAD):
            lines.append(cur.rstrip()); cur, w = "", 0.0
        if tw > maxw:  # 長すぎる1語は文字で割る
            for c in tk:
                cwid = _cw(c, fs)
                if w + cwid > maxw and cur:
                    lines.append(cur.rstrip()); cur, w = "", 0.0
                cur += c; w += cwid
            continue
        cur += tk; w += tw
    if cur.strip():
        lines.append(cur.rstrip())
    return lines or [""]


def wrap(text, lang, maxw=BOX_W - 14, fs=12.5):
    return wrap_px(text, maxw, fs)


def tl(v, i):
    return v[i] if isinstance(v, list) else v


LINE_H, DATA_FS, DATA_LH = 14, 10.5, 13


def node_dims(n):
    """箱の高さと、下の補足（data）の高さ（日・越の長いほうに合わせる）"""
    tl_ = lambda v, i: v[i] if isinstance(v, list) else v
    nl = max(len(wrap(tl_(n["text"], i), lang)) for i, lang in enumerate(("ja", "vi")))
    bh = max(BOX_H, nl * LINE_H + 18)
    dh = 0
    if n.get("data"):
        dl = max(len(wrap_px(tl_(n["data"], i), COL_W - 10, DATA_FS)) for i in range(2))
        dh = dl * DATA_LH + 4
    return bh, dh


def node_svg(n, x, y, cls, num=None, bh=BOX_H):
    sid = f' data-sid="{esc(n["id"])}"' if n.get("id") else ""
    out = [f'<g class="node {cls}"{sid}>']
    shape = "term" if cls in ("start", "end") else "box"
    rx = 30 if shape == "term" else 8
    out.append(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{bh}" rx="{rx}"/>')
    for li, lang in enumerate(("ja", "vi")):
        lines = wrap(tl(n["text"], li), lang)
        base = y + bh / 2 - (len(lines) - 1) * LINE_H / 2 + 4
        t = "".join(f'<tspan x="{x + BOX_W / 2}" y="{base + k * 14}">{esc(l)}</tspan>' for k, l in enumerate(lines))
        out.append(f'<text class="l-{lang}" text-anchor="middle">{t}</text>')
    if num:
        if len(str(num)) <= 2:
            out.append(f'<circle cx="{x}" cy="{y}" r="11" class="num"/><text x="{x}" y="{y + 4}" text-anchor="middle" class="numt">{esc(num)}</text>')
        else:  # e8-1 などは文字の幅に合わせた丸い札
            pw = len(str(num)) * 6.6 + 12
            out.append(f'<rect x="{x - 8}" y="{y - 10}" width="{pw}" height="20" rx="10" class="num"/><text x="{x - 8 + pw / 2}" y="{y + 4}" text-anchor="middle" class="numt">{esc(num)}</text>')
    if n.get("data"):
        for li, lang in enumerate(("ja", "vi")):
            dl = wrap_px(tl(n["data"], li), COL_W - 10, DATA_FS)
            t = "".join(f'<tspan x="{x + BOX_W / 2}" y="{y + bh + 13 + k * DATA_LH}">{esc(l)}</tspan>' for k, l in enumerate(dl))
            out.append(f'<text class="data l-{lang}" text-anchor="middle">{t}</text>')
    out.append("</g>")
    return "".join(out)


def edge(x1, y1, x2, y2, cls="", label=None):
    mx = (x1 + x2) / 2
    d = f"M{x1},{y1} L{x2},{y2}" if y1 == y2 else f"M{x1},{y1} L{mx},{y1} L{mx},{y2} L{x2},{y2}"
    o = f'<path d="{d}" class="edge {cls}" marker-end="url(#ar{"r" if cls=="bad" else ""})"/>'
    if label:
        o += f'<text class="elabel" x="{mx}" y="{min(y1, y2) - 6}" text-anchor="middle">{esc(label)}</text>'
    return o


def diagram(actors, items, edges, width_cols):
    """items: [(node, col, actor_id, cls, num)] ; edges: [(i, j, cls, label)]"""
    dims = [node_dims(n) for (n, col, aid, cls, num) in items]
    lane_h = {}
    for (n, col, aid, cls, num), (bh, dh) in zip(items, dims):
        lane_h[aid] = max(lane_h.get(aid, LANE_H), bh + dh + 44)
    for a in actors:
        nl = max(len(wrap_px(tl(a["name"], i), LABEL_W - 12, 12.5)) for i in range(2))
        lane_h[a["id"]] = max(lane_h.get(a["id"], LANE_H), nl * LINE_H + 24)
    lane_y, acc = {}, 0
    for a in actors:
        lane_y[a["id"]] = acc; acc += lane_h[a["id"]]
    H = acc
    W = LABEL_W + width_cols * COL_W + PAD
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="arh"/></marker>'
             '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="arhb"/></marker></defs>']
    for k, a in enumerate(actors):
        y, lh = lane_y[a["id"]], lane_h[a["id"]]
        parts.append(f'<rect x="0" y="{y}" width="{W}" height="{lh}" class="lane l{k % 2}"/>')
        parts.append(f'<rect x="0" y="{y}" width="{LABEL_W}" height="{lh}" class="lanelab"/>')
        for li, lang in enumerate(("ja", "vi")):
            lines = wrap_px(tl(a["name"], li), LABEL_W - 12, 12.5)
            t = "".join(f'<tspan x="{LABEL_W / 2}" y="{y + lh / 2 - (len(lines) - 1) * 7 + 4 + q * 14}">{esc(l)}</tspan>' for q, l in enumerate(lines))
            parts.append(f'<text class="lane-t l-{lang}" text-anchor="middle">{t}</text>')
    pos = []
    for (n, col, aid, cls, num), (bh, dh) in zip(items, dims):
        x = LABEL_W + col * COL_W + (COL_W - BOX_W) / 2
        y = lane_y[aid] + (lane_h[aid] - bh - dh) / 2
        pos.append((x, y))
    for (i, j, cls, label) in edges:
        (xa, ya), (xb, yb) = pos[i], pos[j]
        ha, hb = dims[i][0], dims[j][0]
        if xb > xa:
            parts.append(edge(xa + BOX_W, ya + ha / 2, xb, yb + hb / 2, cls, label))
        else:  # 戻る矢印：上下の辺から回り込む
            ys = ya - 12 if ya <= yb else ya + ha + 12
            d = f"M{xa + BOX_W / 2},{ya if ys < ya else ya + ha} L{xa + BOX_W / 2},{ys} L{xb + BOX_W / 2},{ys} L{xb + BOX_W / 2},{yb + (hb if ys > yb else 0)}"
            parts.append(f'<path d="{d}" class="edge {cls} back" marker-end="url(#ar{"r" if cls=="bad" else ""})"/>')
            if label:
                parts.append(f'<text class="elabel" x="{(xa + xb) / 2 + BOX_W / 2}" y="{ys - 4}" text-anchor="middle">{esc(label)}</text>')
    for (n, col, aid, cls, num), (x, y), (bh, dh) in zip(items, pos, dims):
        parts.append(node_svg(n, x, y, cls, num, bh))
    parts.append("</svg>")
    diagram.last_pos = pos
    return "".join(parts)


def build(flow):
    actors = flow["actors"]
    aid_set = {a["id"] for a in actors}
    steps = flow["main"]["steps"]
    sid = {s["id"]: k for k, s in enumerate(steps)}
    for s in steps:
        assert s["actor"] in aid_set, f"未定義のアクター {s['actor']}"
    exc_at = {}
    for e in flow.get("exceptions", []):
        assert e["at"] in sid, f"異常 {e['id']} の at={e['at']} が正常系にない"
        exc_at.setdefault(e["at"], []).append(e["id"])

    # 正常系
    items = [(s, k, s["actor"], "ok", str(k + 1)) for k, s in enumerate(steps)]
    edges = [(k, k + 1, "", None) for k in range(len(steps) - 1)]
    main_svg = diagram(actors, items, edges, len(steps))
    main_pos = diagram.last_pos
    # 異常の印（SVGの上に重ねる）
    badges = ""
    for at, ids in exc_at.items():
        k = sid[at]
        bx, by = main_pos[k]
        x = bx + 18
        y = by - 21
        badges += f'<button class="badge" style="left:{x}px;top:{y}px" data-exc="{ids[0]}">⚠ {" ".join(ids)}</button>'
    main_block = f'<div class="canvas">{main_svg}{badges}</div>'

    # 異常系
    exc_blocks, rows = [], []
    for e in flow.get("exceptions", []):
        k0 = sid[e["at"]]
        base = steps[k0]
        its = [({"text": base["text"]}, 0, base["actor"], "ctx", str(k0 + 1)),
               ({"text": e["trigger"]}, 1, e.get("trigger_actor", base["actor"]), "start", None)]
        eds = [(0, 1, "bad", None)]
        for q, st in enumerate(e["steps"]):
            assert st["actor"] in aid_set, f"未定義のアクター {st['actor']}"
            its.append((st, 2 + q, st["actor"], "fix", f"{e['id']}-{q + 1}"))
            eds.append((len(its) - 2, len(its) - 1, "bad", st.get("label")))
        res = e["result"]
        kind, _, target = res.partition(":")
        end_actor = e["steps"][-1]["actor"] if e["steps"] else base["actor"]
        if kind == "return":
            tk = sid[target]
            its.append(({"text": e["result_text"]}, 2 + len(e["steps"]), end_actor, "end", None))
            eds.append((len(its) - 2, len(its) - 1, "bad", None))
            mark = f'↩ {tl(["正常系","chính"],0)}'
        else:
            its.append(({"text": e["result_text"]}, 2 + len(e["steps"]), end_actor, "end", None))
            eds.append((len(its) - 2, len(its) - 1, "bad", None))
        used = {it[2] for it in its}
        svg = diagram([a for a in actors if a["id"] in used], its, eds, len(its))
        ret = ""
        if kind == "return":
            tj = sid[target] + 1
            if sid[target] > k0:
                ja, vi = f"↪ 正常系のステップ {tj} に合流する", f"↪ Nhập lại luồng chính ở bước {tj}"
            else:
                ja, vi = f"↩ 解決したら正常系のステップ {tj} へ戻る", f"↩ Sau khi xử lý xong quay lại bước {tj} của luồng chính"
            ret = f'<p class="ret"><span class="l-ja">{ja}</span><span class="l-vi">{vi}</span></p>'
        kinds = {"error": ("エラー", "Lỗi"), "external": ("外部連携の失敗", "Lỗi liên kết ngoài"), "cancel": ("取消・中止", "Hủy/dừng"),
                 "timeout": ("時間切れ", "Quá hạn"), "permission": ("権限・条件", "Quyền/điều kiện"),
                 "data": ("データ不整合", "Dữ liệu không khớp"), "duplicate": ("重複・競合", "Trùng/xung đột")}
        kk = kinds.get(e.get("kind", "error"), kinds["error"])
        ref = f'<p class="ref">📎 {esc(e["ref"])}</p>' if e.get("ref") else ""
        pend = ""
        if e.get("tbd") and not SHOW_TBD:
            pend = '<p class="tbd"></p>'  # 要確認の文は出さない（確認事項へのボタンだけ bundle.py が足す）。tbd のデータは残す
        elif e.get("tbd"):
            strip = lambda t, ps: next((t[len(x):].lstrip() for x in ps if t.startswith(x)), t)
            pend = f'<p class="tbd"><span class="l-ja">❓ 要確認：{esc(strip(tl(e["tbd"],0), ("要確認：","要確認:")))}</span><span class="l-vi">❓ Cần xác nhận: {esc(strip(tl(e["tbd"],1), ("Cần xác nhận:","Cần xác nhận：","cần xác nhận:")))}</span></p>'
        exc_blocks.append(
            f'<section class="exc" id="{e["id"]}"><h3><b>{e["id"]}</b> '
            f'<span class="kind"><span class="l-ja">{kk[0]}</span><span class="l-vi">{kk[1]}</span></span> '
            f'<span class="l-ja">{esc(tl(e["trigger"],0))}</span><span class="l-vi">{esc(tl(e["trigger"],1))}</span></h3>'
            f'<div class="canvas">{svg}</div>{ret}{pend}{ref}</section>')
        rows.append(f'<tr data-exc="{e["id"]}"><td>{e["id"]}</td><td><span class="l-ja">{esc(tl(base["text"],0))}</span><span class="l-vi">{esc(tl(base["text"],1))}</span></td>'
                    f'<td><span class="l-ja">{kk[0]}</span><span class="l-vi">{kk[1]}</span></td><td><span class="l-ja">{esc(tl(e["trigger"],0))}</span><span class="l-vi">{esc(tl(e["trigger"],1))}</span></td>'
                    f'<td><span class="l-ja">{esc(tl(e["result_text"],0))}</span><span class="l-vi">{esc(tl(e["result_text"],1))}</span></td></tr>')
    table = ('<table><thead><tr><th>No</th><th><span class="l-ja">どこで</span><span class="l-vi">Ở đâu</span></th><th><span class="l-ja">種類</span><span class="l-vi">Loại</span></th><th><span class="l-ja">起きること</span><span class="l-vi">Sự cố</span></th><th><span class="l-ja">結果</span><span class="l-vi">Kết quả</span></th></tr></thead><tbody>'
             + "".join(rows) + "</tbody></table>") if rows else ""
    return main_block, "".join(exc_blocks), table


CSS = """
:root{--bg:#fff;--fg:#1f2937;--mut:#6b7280;--lane0:#f8fafc;--lane1:#f1f5f9;--lab:#e2e8f0;--ok:#e0f2fe;--okb:#0284c7;--bad:#dc2626;--badbg:#fee2e2;--fix:#fef3c7;--fixb:#d97706;--end:#e5e7eb;--ctx:#f3f4f6;--line:#64748b}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f172a;--fg:#e5e7eb;--mut:#94a3b8;--lane0:#111c33;--lane1:#0f172a;--lab:#1e293b;--ok:#0c4a6e;--okb:#38bdf8;--bad:#f87171;--badbg:#450a0a;--fix:#422006;--fixb:#fbbf24;--end:#1f2937;--ctx:#1f2937;--line:#94a3b8}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,"Hiragino Sans","Noto Sans JP",sans-serif}
header,main{max-width:1280px;margin:0 auto;padding:16px}
h1{font-size:20px;margin:0 0 4px}h3{font-size:15px;margin:0 0 8px}.goal{color:var(--mut);margin:0}
.bar{display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap}
.tab,.lang{border:1px solid var(--lab);background:var(--lane1);color:var(--fg);padding:6px 12px;border-radius:6px;cursor:pointer;font:inherit}
.tab.on{background:var(--okb);color:#fff;border-color:var(--okb)}.tab.x.on{background:var(--bad);border-color:var(--bad)}
.canvas{position:relative;overflow-x:auto;border:1px solid var(--lab);border-radius:8px}
svg{display:block}.lane.l0{fill:var(--lane0)}.lane.l1{fill:var(--lane1)}.lanelab{fill:var(--lab)}
text{font:12px system-ui,"Hiragino Sans","Noto Sans JP",sans-serif;fill:var(--fg)}.lane-t{font-weight:700}
.node rect{stroke-width:1.5}.node.ok rect{fill:var(--ok);stroke:var(--okb)}.node.fix rect{fill:var(--fix);stroke:var(--fixb)}
.node.start rect{fill:var(--badbg);stroke:var(--bad)}.node.end rect{fill:var(--end);stroke:var(--line)}.node.ctx rect{fill:var(--ctx);stroke:var(--line);stroke-dasharray:4 3}
.num,.node rect.num{fill:var(--okb);stroke:none}.numt{fill:#fff;font-size:11px;font-weight:700}.data{fill:var(--mut);font-size:10.5px}
.edge{fill:none;stroke:var(--line);stroke-width:1.6}.edge.bad{stroke:var(--bad)}.arh{fill:var(--line)}.arhb{fill:var(--bad)}.elabel{font-size:10.5px;fill:var(--mut)}
.badge{white-space:nowrap;position:absolute;border:0;background:var(--bad);color:#fff;border-radius:10px;padding:1px 7px;font-size:11px;cursor:pointer}
.exc{margin:18px 0}.kind{background:var(--badbg);color:var(--bad);border-radius:4px;padding:1px 6px;font-size:12px;margin:0 6px}.ref{color:var(--mut);margin:6px 0 0;font-size:12px}
.ret{margin:6px 0 0;color:var(--okb)}.tbd{margin:6px 0 0;color:var(--fixb);font-weight:600}
table{border-collapse:collapse;width:100%;margin-top:14px}th,td{border:1px solid var(--lab);padding:6px 8px;text-align:left;vertical-align:top}tr[data-exc]{cursor:pointer}tr[data-exc]:hover{background:var(--lane1)}
.legend{display:flex;gap:14px;flex-wrap:wrap;color:var(--mut);font-size:12px;margin:8px 0}.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:4px;vertical-align:-1px}
body[data-lang=ja] .l-vi,body[data-lang=ja] .l-vi-i{display:none}body[data-lang=vi] .l-ja{display:none}
@media(max-width:600px){header,main{padding:12px}}
"""

JS = """
const B=document.body;
function setLang(l){B.dataset.lang=l;try{localStorage.setItem('uf-lang',l)}catch(e){}document.querySelectorAll('.lang').forEach(b=>b.classList.toggle('on',b.dataset.l===l))}
let sv='ja';try{sv=localStorage.getItem('uf-lang')||'ja'}catch(e){}setLang(sv);
document.querySelectorAll('.lang').forEach(b=>b.onclick=()=>setLang(b.dataset.l));
function pane(id){document.querySelectorAll('.pane').forEach(p=>p.hidden=p.id!==id);document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('on',t.dataset.pane===id))}
function focusExc(id){pane('x');document.querySelectorAll('.exc').forEach(s=>s.style.outline=s.id===id?'2px solid var(--bad)':'none');document.getElementById(id).scrollIntoView({behavior:'smooth',block:'center'})}
document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>pane(t.dataset.pane));
document.querySelectorAll('[data-exc]').forEach(el=>el.onclick=()=>focusExc(el.dataset.exc));
pane('main');
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flow"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    flow = json.loads(Path(a.flow).read_text(encoding="utf-8"))
    main_block, exc, table = build(flow)
    n_exc = len(flow.get("exceptions", []))
    doc = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(tl(flow['title'],0))}</title><style>{CSS}</style></head><body data-lang="ja">
<header><h1><span class="l-ja">{esc(tl(flow['title'],0))}</span><span class="l-vi">{esc(tl(flow['title'],1))}</span></h1>
<p class="goal"><span class="l-ja">{esc(tl(flow['goal'],0))}</span><span class="l-vi">{esc(tl(flow['goal'],1))}</span></p>
<div class="bar"><button class="tab on" data-pane="main"><span class="l-ja">正常系</span><span class="l-vi">Luồng chính</span></button>
<button class="tab x" data-pane="x"><span class="l-ja">異常系</span><span class="l-vi">Bất thường</span> ({n_exc})</button>
<span style="flex:1"></span><button class="lang" data-l="ja">日本語</button><button class="lang" data-l="vi">Tiếng Việt</button></div>
<div class="legend"><span><i style="background:var(--ok)"></i><span class="l-ja">通常</span><span class="l-vi">Bình thường</span></span><span><i style="background:var(--badbg)"></i><span class="l-ja">異常発生</span><span class="l-vi">Sự cố</span></span><span><i style="background:var(--fix)"></i><span class="l-ja">対応</span><span class="l-vi">Xử lý</span></span><span><i style="background:var(--end)"></i><span class="l-ja">結果</span><span class="l-vi">Kết quả</span></span></div></header>
<main><div class="pane" id="main"><p class="goal"><span class="l-ja">赤い ⚠ を押すと、そのステップで起きる異常と対応が見えます。</span><span class="l-vi">Bấm ⚠ đỏ để xem sự cố ở bước đó và cách xử lý.</span></p>{main_block}</div>
<div class="pane" id="x" hidden>{exc}{table}</div>
<p class="ref"><span class="l-ja">出典</span><span class="l-vi">Nguồn</span>: {esc(flow.get('source',''))}</p></main><script>{JS}</script></body></html>"""
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    f = out / (flow["id"] + ".html")
    f.write_text(doc, encoding="utf-8")
    print(f, f"{f.stat().st_size // 1024}KB", f"異常 {n_exc} 件")


if __name__ == "__main__":
    main()
