#!/usr/bin/env python3
"""O4 — Luong nghiep vu (HTML) tu flow-def JSON.

  python3 build-o4-html.py --flows <_internal>/o4-flows.json \
      --business-template templates/BusinessFlow.html \
      --detail-template   templates/FunctionFLow.html \
      --out-business <ver>/04_Flow/BUSINESS_FLOW.html \
      --out-detail   <ver>/04_Flow/DETAIL_FLOW.html

BUSINESS_FLOW.html: dung CSS cua BusinessFlow.html (swimlane SVG dark/light theme) +
  minimal JS switch flow/lang (bo QA/status/deadlines/claude.use cua template goc).
DETAIL_FLOW.html: dung chrome cua FunctionFLow.html (tabs + canvas div-boxes + exception panels).

Flow-def JSON (schema):
{
  "project_ja": "...", "project_vi": "...",
  "subtitle_ja": "...", "subtitle_vi": "...",
  "actors": [{"id":"client","ja":"...","vi":"..."}, ...],
  "groups": [
    {"id":"A","ja":"...","vi":"...",
     "scenarios": [
        {"id":"A.1","ja":"...","vi":"...",
         "steps":[{"actor":"client","type":"op|auto|out","ja":"...","vi":"...",
                   "evidence":"file:line"}, ...],
         "errors":[{"id":"e1","kind":"timeout|validation|external|business",
                    "at":"n2","ja":"...","vi":"...",
                    "fix_ja":"","fix_vi":"","evidence":""}]}
     ]}
  ]
}
"""
import argparse, json, re, html as H
from pathlib import Path

# ----- FF (detail) layout constants
LANE_W, LANE_X0, BOX_W, BOX_H, OFF_X, ROW_H, ROW_Y0 = 184, 14, 148, 64, 18, 96, 50
# ----- BF (business) SVG constants
BF_LANE_H = 110
BF_LANE_LAB_W = 180
BF_NODE_W = 170
BF_NODE_H = 62
BF_COL_W = 210
BF_LEFT_PAD = 24
BF_TOP_PAD = 24

def esc(s): return H.escape(str(s or ""), quote=True)

def bilingual(ja, vi, cls_ja="ja", cls_vi="vi"):
    return f'<span><span class="{cls_ja}">{esc(ja)}</span><span class="{cls_vi}">{esc(vi)}</span></span>'

def extract_css(tpl_path):
    html = Path(tpl_path).read_text()
    m = re.search(r'<title>[^<]+</title>.*?<style>(.*?)</style>', html, re.DOTALL)
    return m.group(1) if m else ""

# ============================================================
# BUSINESS_FLOW — BF chrome (SVG swimlane, nav, groups)
# ============================================================

def bf_render_lanes(actors, width):
    """Vertical lanes (one row per actor). Returns SVG."""
    parts = []
    for i, a in enumerate(actors):
        y = BF_TOP_PAD + i * BF_LANE_H
        cls = "l0" if i % 2 == 0 else "l1"
        parts.append(f'<rect x="0" y="{y}" width="{width}" height="{BF_LANE_H}" class="lane {cls}"/>')
        parts.append(f'<rect x="0" y="{y}" width="{BF_LANE_LAB_W}" height="{BF_LANE_H}" class="lanelab"/>')
        # labels
        parts.append(
            f'<text x="{BF_LANE_LAB_W//2}" y="{y + BF_LANE_H//2 - 6}" text-anchor="middle" class="lane-t l-ja">{esc(a["ja"])}</text>'
            f'<text x="{BF_LANE_LAB_W//2}" y="{y + BF_LANE_H//2 + 10}" text-anchor="middle" class="lane-t l-vi">{esc(a["vi"])}</text>'
        )
    return "".join(parts)

def bf_layout_scenario(sc, actors):
    actor_idx = {a["id"]: i for i, a in enumerate(actors)}
    boxes = []
    for i, s in enumerate(sc["steps"]):
        lane = actor_idx.get(s["actor"], 0)
        col = i  # one column per step
        x = BF_LANE_LAB_W + BF_LEFT_PAD + col * BF_COL_W
        y = BF_TOP_PAD + lane * BF_LANE_H + (BF_LANE_H - BF_NODE_H) // 2
        boxes.append({"idx": i, "x": x, "y": y, "lane": lane, **s})
    width = BF_LANE_LAB_W + BF_LEFT_PAD + max(1, len(sc["steps"])) * BF_COL_W + 20
    height = BF_TOP_PAD * 2 + len(actors) * BF_LANE_H
    return boxes, width, height

def bf_node_class(t):
    return {"op": "ok", "auto": "ctx", "out": "end", "jump": "ctx"}.get(t, "ok")

def bf_render_nodes(boxes):
    parts = []
    for b in boxes:
        cls = bf_node_class(b["type"])
        bid = f'n-{b["idx"]+1}'
        # Node group with rect + num + text
        parts.append(
            f'<g class="node {cls}" id="{bid}">'
            f'<rect x="{b["x"]}" y="{b["y"]}" width="{BF_NODE_W}" height="{BF_NODE_H}" rx="7" ry="7"/>'
            f'<rect class="num" x="{b["x"]+6}" y="{b["y"]+6}" width="18" height="16" rx="3"/>'
            f'<text x="{b["x"]+15}" y="{b["y"]+18}" text-anchor="middle" fill="#fff" font-size="11" font-weight="700">{b["idx"]+1}</text>'
            f'<foreignObject x="{b["x"]+28}" y="{b["y"]+4}" width="{BF_NODE_W-34}" height="{BF_NODE_H-8}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="font:11px/1.3 system-ui;overflow:hidden">'
            f'<div class="l-ja">{esc(b["ja"])}</div><div class="l-vi">{esc(b["vi"])}</div>'
            f'</div></foreignObject>'
            f'</g>'
        )
    return "".join(parts)

def bf_render_edges(boxes):
    paths = []
    for i in range(len(boxes) - 1):
        s, d = boxes[i], boxes[i + 1]
        x1 = s["x"] + BF_NODE_W; y1 = s["y"] + BF_NODE_H // 2
        x2 = d["x"]; y2 = d["y"] + BF_NODE_H // 2
        if s["lane"] == d["lane"]:
            paths.append(f'<path d="M{x1},{y1} L{x2},{y2}" class="e-d" marker-end="url(#ar)"/>')
        else:
            mx = (x1 + x2) / 2
            paths.append(f'<path d="M{x1},{y1} Q{mx},{y1} {mx},{(y1+y2)/2} T{x2},{y2}" class="e-d" marker-end="url(#ar)"/>')
    return "".join(paths)

def bf_render_scenario(sc, actors):
    boxes, w, h = bf_layout_scenario(sc, actors)
    defs = '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--lineg)"/></marker></defs>'
    return (
        f'<section class="pane"><h3>{esc(sc["id"])} · {bilingual(sc["ja"], sc["vi"])}</h3>'
        f'<div class="canvas"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block">{defs}'
        f'{bf_render_lanes(actors, w)}'
        f'<style>.e-d{{stroke:var(--lineg);stroke-width:1.5;fill:none}}</style>'
        f'{bf_render_edges(boxes)}'
        f'{bf_render_nodes(boxes)}'
        f'</svg></div>'
        f'{bf_render_errors(sc)}'
        f'</section>'
    )

def bf_render_errors(sc):
    errs = sc.get("errors") or []
    if not errs: return ""
    parts = ['<div class="exc" style="margin-top:10px"><h4 style="margin:6px 0"><span class="l-ja">異常系</span><span class="l-vi">Ca bất thường</span></h4>']
    for e in errs:
        kind = esc(e.get("kind","business"))
        parts.append(
            f'<div style="border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:6px 0;background:var(--surface)">'
            f'<div style="display:flex;gap:8px;align-items:center;margin-bottom:4px">'
            f'<b>{esc(e["id"])}</b>'
            f'<span style="font-size:11px;padding:1px 7px;border-radius:9px;background:var(--badbg);color:var(--bad);font-weight:600">{kind}</span>'
            f'<span style="font-size:11px;color:var(--mut)">@ {esc(e.get("at",""))}</span></div>'
            f'<div style="background:var(--badbg);padding:3px 7px;border-radius:4px;margin:3px 0">{bilingual(e["ja"], e["vi"])}</div>'
            f'<div style="background:var(--fix);padding:3px 7px;border-radius:4px;margin:3px 0">{bilingual(e.get("fix_ja",""), e.get("fix_vi",""))}</div>'
            + (f'<div style="font-size:10.5px;color:var(--mut);margin-top:3px">{esc(e.get("evidence",""))}</div>' if e.get("evidence") else '')
            + '</div>'
        )
    parts.append('</div>')
    return "".join(parts)

def bf_render_flow(group):
    actors = group["actors"]
    body = [
        f'<section class="flow" id="f-{esc(group["id"])}">',
        f'<h2>{esc(group["id"])}. {bilingual(group["ja"], group["vi"])}</h2>',
    ]
    for sc in group["scenarios"]:
        body.append(bf_render_scenario(sc, actors))
    body.append('</section>')
    return "".join(body)

BF_JS = """
(function(){
  var app = document.getElementById('app');
  function show(fid){
    document.querySelectorAll('.flow').forEach(function(s){ s.hidden = s.id !== 'f-'+fid; });
    document.querySelectorAll('.nav .btn[data-flow]').forEach(function(b){ b.classList.toggle('on', b.dataset.flow === fid); });
    try{history.replaceState(null,'','#'+fid)}catch(e){}
    window.scrollTo(0,0);
  }
  function setLang(l){
    app.dataset.lang = l;
    document.querySelectorAll('.langs .btn').forEach(function(b){ b.classList.toggle('on', b.dataset.l === l); });
    try{localStorage.setItem('tkw-bf-lang', l)}catch(e){}
  }
  document.querySelectorAll('.nav .btn[data-flow]').forEach(function(b){ b.onclick=function(){ show(b.dataset.flow); }; });
  document.querySelectorAll('.langs .btn').forEach(function(b){ b.onclick=function(){ setLang(b.dataset.l); }; });
  var l='ja';try{l=localStorage.getItem('tkw-bf-lang')||'ja'}catch(e){}
  setLang(l);
  var h=(location.hash||'').slice(1);
  var first=document.querySelector('.nav .btn[data-flow]');
  show(document.getElementById('f-'+h)?h:(first?first.dataset.flow:''));
})();
"""

def build_business_flow(flows, bf_css):
    groups = flows["groups"]
    for g in groups:
        g.setdefault("actors", flows.get("actors", []))
    header = (
        f'<div class="top">'
        f'<div><h1>{bilingual(flows["project_ja"], flows["project_vi"])}</h1>'
        f'<p class="sub">{bilingual(flows.get("subtitle_ja",""), flows.get("subtitle_vi",""))}</p></div>'
        f'<div class="langs">'
        f'<button class="btn on" data-l="ja">日本語</button>'
        f'<button class="btn" data-l="vi">Tiếng Việt</button>'
        f'</div></div>'
    )
    nav = ['<nav class="nav">']
    for g in groups:
        nav.append(f'<button class="btn" data-flow="{esc(g["id"])}">{esc(g["id"])} {bilingual(g["ja"], g["vi"])}</button>')
    nav.append('</nav>')
    body = [bf_render_flow(g) for g in groups]
    return (
        f'<!doctype html><html><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(flows["project_ja"])} — 業務フロー</title>'
        f'<style>{bf_css}</style></head>'
        f'<body><div id="app" class="app" data-lang="ja">{header}{"".join(nav)}{"".join(body)}</div>'
        f'<script>{BF_JS}</script></body></html>'
    )

# ============================================================
# DETAIL_FLOW — FF chrome (keep previous div-canvas approach)
# ============================================================

def ff_extract_chrome(tpl_path):
    html = Path(tpl_path).read_text()
    css = re.search(r'<title>[^<]+</title>.*?<style>(.*?)</style>', html, re.DOTALL).group(1)
    js  = re.search(r'<script>(.*?)</script>', html, re.DOTALL).group(1)
    leg = re.search(r'<div class="legend">.*?</div>', html, re.DOTALL).group(0)
    return css, js, leg

def ff_kind_class(t):
    return {"op":"", "auto":"k-auto", "out":"k-out", "jump":"k-jump"}.get(t, "")

def ff_layout(sc, actors):
    actor_idx = {a["id"]: i for i, a in enumerate(actors)}
    boxes = []
    for i, s in enumerate(sc["steps"]):
        lane = actor_idx.get(s["actor"], 0)
        boxes.append({"idx": i, "x": LANE_X0 + lane*LANE_W + OFF_X, "y": ROW_Y0 + i*ROW_H, "lane": lane, **s})
    width = max(LANE_X0 + len(actors)*LANE_W, 1200)
    height = ROW_Y0 + len(sc["steps"])*ROW_H + 40
    return boxes, width, height

def ff_render_lanes(actors, width):
    out = [f'<div class="lanehead" style="width:{width}px">']
    for i, a in enumerate(actors):
        x = LANE_X0 + i*LANE_W
        out.append(f'<div class="lh" style="left:{x}px;width:{LANE_W}px">{bilingual(a["ja"], a["vi"])}</div>')
    out.append('</div>')
    return "".join(out)

def ff_render_stripes(actors, width, height):
    out = []
    for i in range(len(actors)):
        x = LANE_X0 + i*LANE_W
        cls = "s0" if i % 2 == 0 else "s1"
        out.append(f'<div class="stripe {cls}" style="left:{x}px;width:{LANE_W}px;height:{height}px"></div>')
    return "".join(out)

def ff_render_boxes(sc_id, boxes):
    out = []
    for b in boxes:
        kcls = ff_kind_class(b["type"])
        ic = '⚙ ' if b["type"] == "auto" else ''
        out.append(
            f'<div class="box {kcls}" id="b-{sc_id}-{b["idx"]+1}" '
            f'style="left:{b["x"]}px;top:{b["y"]}px;width:{BOX_W}px;height:{BOX_H}px">'
            f'<i class="ic">{ic}</i><div class="tx">{bilingual(b["ja"], b["vi"])}</div></div>'
        )
    return "".join(out)

def ff_render_edges(boxes, width, height):
    paths = []
    for i in range(len(boxes) - 1):
        s, d = boxes[i], boxes[i+1]
        x1, y1 = s["x"] + BOX_W, s["y"] + BOX_H//2
        x2, y2 = d["x"], d["y"] + BOX_H//2
        if s["lane"] == d["lane"]:
            cx = s["x"] + BOX_W//2
            paths.append(f'<path d="M{cx},{s["y"]+BOX_H} L{cx},{d["y"]}" class="e-d" marker-end="url(#ar)"/>')
        else:
            mx = (x1 + x2) / 2
            paths.append(f'<path d="M{x1},{y1} Q{mx},{y1} {mx},{(y1+y2)/2} T{x2},{y2}" class="e-d" marker-end="url(#ar)"/>')
    defs = '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="ahd"/></marker></defs>'
    return f'<svg class="edges" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{defs}{"".join(paths)}</svg>'

def ff_render_view(group, is_on=False):
    on = ' on' if is_on else ''
    chunks = [f'<section class="view{on}" id="v-{esc(group["id"])}">',
              f'<h2>{bilingual(group["ja"], group["vi"])}</h2>']
    for sc in group["scenarios"]:
        boxes, width, height = ff_layout(sc, group["actors"])
        chunks.append(f'<div class="scrsec"><h3>{esc(sc["id"])} · {bilingual(sc["ja"], sc["vi"])}</h3>')
        chunks.append(f'<div class="scroll"><div class="canvas" style="width:{width}px;height:{height}px">')
        chunks.append(ff_render_stripes(group["actors"], width, height))
        chunks.append(ff_render_lanes(group["actors"], width))
        chunks.append(f'<div class="body" style="width:{width}px;height:{height}px">')
        chunks.append(ff_render_edges(boxes, width, height))
        chunks.append(ff_render_boxes(sc["id"].replace(".","_"), boxes))
        chunks.append('</div></div></div></div>')
        if sc.get("errors"):
            chunks.append('<section class="exc"><h3><span class="l-ja">異常系</span><span class="l-vi">Ca bất thường</span></h3><div class="xgrid">')
            for e in sc["errors"]:
                chunks.append(
                    f'<div class="xc" data-k="{esc(e.get("kind","business"))}">'
                    f'<header><b>{esc(e["id"])}</b> <span class="kd k-{esc(e.get("kind","business"))}">{esc(e.get("kind","business"))}</span></header>'
                    f'<p class="xtr">{bilingual(e["ja"], e["vi"])}</p>'
                    f'<p class="xres">{bilingual(e.get("fix_ja",""), e.get("fix_vi",""))}</p>'
                    + (f'<p class="xref">{esc(e.get("evidence",""))}</p>' if e.get("evidence") else '')
                    + '</div>'
                )
            chunks.append('</div></section>')
    chunks.append('</section>')
    return "".join(chunks)

def build_detail_flow(flows, css, js, legend):
    groups = flows["groups"]
    for g in groups:
        g.setdefault("actors", flows.get("actors", []))
    header = (f'<header><h1>{bilingual(flows["project_ja"], flows["project_vi"])}</h1>'
              f'<p class="note">{bilingual(flows.get("subtitle_ja",""), flows.get("subtitle_vi",""))}</p></header>')
    tabs = ['<div class="bar"><div class="tabs">']
    for i, g in enumerate(groups):
        on = ' class="on"' if i == 0 else ''
        tabs.append(f'<button{on} data-v="{esc(g["id"])}" data-go="{esc(g["id"])}">{esc(g["id"])} {bilingual(g["ja"], g["vi"])}</button>')
    tabs.append('</div><div class="lang"><button class="on" data-l="ja" data-lang="ja">日本語</button> <button data-l="vi" data-lang="vi">Tiếng Việt</button></div></div>')
    views = [ff_render_view(g, is_on=(i==0)) for i, g in enumerate(groups)]
    return (f'<!doctype html><html><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(flows["project_ja"])} — 詳細フロー</title><style>{css}</style></head>'
            f'<body>{header}{"".join(tabs)}{legend}{"".join(views)}<script>{js}</script></body></html>')

# ============================================================

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flows", required=True)
    ap.add_argument("--business-template", required=True)
    # Feedback 08/12/2026: DETAIL_FLOW đã bỏ — --detail-template / --out-detail giờ optional.
    ap.add_argument("--detail-template")
    ap.add_argument("--out-business", required=True)
    ap.add_argument("--out-detail")
    a = ap.parse_args()
    flows = json.loads(Path(a.flows).read_text())

    bf_css = extract_css(a.business_template)

    Path(a.out_business).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out_business).write_text(build_business_flow(flows, bf_css), encoding="utf-8")

    bh = Path(a.out_business).read_text()
    assert '<section class="flow"' in bh and '<svg' in bh and 'data-lang="ja"' in bh, "BUSINESS_FLOW assertions failed"

    result = {
        "business": a.out_business,
        "groups": len(flows["groups"]),
        "scenarios": sum(len(g["scenarios"]) for g in flows["groups"]),
        "errors": sum(len(sc.get("errors", [])) for g in flows["groups"] for sc in g["scenarios"]),
        "steps": sum(len(sc["steps"]) for g in flows["groups"] for sc in g["scenarios"]),
    }
    if a.out_detail and a.detail_template:
        ff_css, ff_js, ff_leg = ff_extract_chrome(a.detail_template)
        Path(a.out_detail).write_text(build_detail_flow(flows, ff_css, ff_js, ff_leg), encoding="utf-8")
        dh = Path(a.out_detail).read_text()
        assert '<section class="view' in dh and '<div class="tabs">' in dh, "DETAIL_FLOW assertions failed"
        result["detail"] = a.out_detail
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
