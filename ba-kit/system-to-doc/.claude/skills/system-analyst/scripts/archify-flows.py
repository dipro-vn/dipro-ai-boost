#!/usr/bin/env python3
"""Sinh Archify PNG cho O1 Overview: business.json → JSON specs → HTML → PNG.

Quy trình (feedback 18/12/2026):
    1. Đọc `business.json` (narrative + flows[])
    2. Sinh 1 overview spec (multi-lane swimlane) + N per-flow spec (single-lane)
    3. Gọi `archify render workflow` → HTML interactive
    4. Playwright headless → screenshot HTML → PNG
    5. Ghi path PNG vào business.json (`business.flows[i].flow_image`)

**BẮT BUỘC tạo HTML trước, mới export PNG** — không dùng matplotlib.

Usage:
    python3 archify-flows.py <business.json> --out <_internal>/archify \
        [--archify-bin <path>] [--viewport 1600x1200]

Yêu cầu môi trường:
    - Node.js + archify CLI tại `~/.agents/skills/archify/bin/archify.mjs` (hoặc --archify-bin)
    - Playwright (npm install playwright @playwright/test) + chromium cached
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ARCHIFY_DEFAULT = Path.home() / ".agents" / "skills" / "archify" / "bin" / "archify.mjs"

# Icons hợp lệ của archify workflow schema
ICONS_CYCLE = ["frontend", "briefcase", "external", "success", "active", "database",
               "person", "calendar", "flag", "clock", "cloud", "messagebus"]

# Actor VI → lane info (JA label, display order)
ACTOR_LANES = {
    "Khách đi tham quan": ("guest", "観光客 / Khách", 0),
    "Khách": ("guest", "観光客 / Khách", 0),
    "Nhân viên quầy": ("staff", "スタッフ / Nhân viên", 1),
    "Quản trị cơ sở": ("tenant", "施設管理 / QT cơ sở", 2),
    "Quản trị trung tâm": ("center", "中央管理 / QT trung tâm", 3),
    "Dịch vụ ngoài": ("external", "外部 / Dịch vụ ngoài", 4),
}


def slug(title):
    s = title.lower()
    for a, b in [("á","a"),("à","a"),("ả","a"),("ã","a"),("ạ","a"),("â","a"),("ă","a"),("đ","d"),
                 ("é","e"),("è","e"),("ẻ","e"),("ẽ","e"),("ẹ","e"),("ê","e"),
                 ("í","i"),("ì","i"),("ỉ","i"),("ĩ","i"),("ị","i"),
                 ("ó","o"),("ò","o"),("ỏ","o"),("õ","o"),("ọ","o"),("ô","o"),("ơ","o"),
                 ("ú","u"),("ù","u"),("ủ","u"),("ũ","u"),("ụ","u"),("ư","u"),
                 ("ý","y"),("ỳ","y"),("ỷ","y"),("ỹ","y"),("ỵ","y")]:
        s = s.replace(a, b)
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s)).strip("-")[:40]


def short_label(text, maxlen=24):
    """Rút gọn label để fit box archify (width 200px ~ 24 char)."""
    text = re.sub(r"\s*\([^)]+\)\s*$", "", text).strip()  # bỏ (N API cùng loại)
    if len(text) <= maxlen:
        return text
    return text[: maxlen - 1] + "…"


def build_single_flow_spec(flow, out_filename):
    """1 flow với 1 actor lane. Dùng cho per-flow PNG."""
    steps = flow.get("steps", [])[:6]  # cap 6 step cho PNG dễ đọc
    actor = flow.get("actor", "Khách")
    lane_id, lane_label, _ = ACTOR_LANES.get(actor, ("guest", actor, 0))

    nodes = []
    for i, step in enumerate(steps):
        nodes.append({
            "id": f"n{i+1}", "lane": lane_id, "col": i,
            "type": "frontend" if i == 0 else ("backend" if i < len(steps)-1 else "database"),
            "label": short_label(step), "icon": ICONS_CYCLE[i % len(ICONS_CYCLE)],
            "width": 200,
        })
    edges = [{"from": f"n{i}", "to": f"n{i+1}"} for i in range(1, len(steps))]
    return {
        "schema_version": 2, "diagram_type": "workflow",
        "meta": {"title": flow["title"], "locale": "vi-VN",
                 "quality_profile": "showcase", "output": out_filename},
        "lanes": [{"id": lane_id, "label": lane_label}],
        "mainPath": [n["id"] for n in nodes],
        "nodes": nodes, "edges": edges,
    }


def build_overview_spec(biz, out_filename):
    """Multi-lane spec. Archify cap col <= 5 → mỗi flow đóng góp 2 step
    (start + end) vào lane của actor, tối đa 5 step/lane."""
    MAX_COL = 5
    STEP_PER_FLOW = 2

    by_lane = {}
    for f in biz.get("flows", []):
        actor = f.get("actor", "Khách")
        lane_id, lane_label, order = ACTOR_LANES.get(actor, ("guest", actor, 0))
        by_lane.setdefault((order, lane_id, lane_label), []).append(f)

    lanes = [{"id": lid, "label": llabel} for (_, lid, llabel) in sorted(by_lane.keys())]
    nodes, edges = [], []
    nid = 0
    for (_, lid, _), flows in sorted(by_lane.items()):
        col = 0
        prev_id = None
        for flow in flows:
            if col > MAX_COL:
                break
            steps = flow.get("steps", [])
            if not steps:
                continue
            picks = [steps[0]] + ([steps[-1]] if len(steps) >= 2 else [])
            for step in picks[:STEP_PER_FLOW]:
                if col > MAX_COL:
                    break
                nid += 1
                node_id = f"n{nid}"
                nodes.append({
                    "id": node_id, "lane": lid, "col": col,
                    "type": "frontend" if col == 0 else "backend",
                    "label": short_label(step, 20),
                    "icon": ICONS_CYCLE[(nid-1) % len(ICONS_CYCLE)],
                    "width": 180,
                })
                if prev_id:
                    edges.append({"from": prev_id, "to": node_id})
                prev_id = node_id
                col += 1

    # mainPath phải là chain có edges liên tiếp — lấy lane có nhiều node nhất
    from collections import Counter
    if nodes:
        busiest_lane = Counter(n["lane"] for n in nodes).most_common(1)[0][0]
        main_path = [n["id"] for n in nodes if n["lane"] == busiest_lane]
    else:
        main_path = []
    return {
        "schema_version": 2, "diagram_type": "workflow",
        "meta": {"title": biz.get("overview_title", "Tổng quan nghiệp vụ"),
                 "locale": "vi-VN", "quality_profile": "showcase",
                 "output": out_filename},
        "lanes": lanes,
        "mainPath": main_path,
        "nodes": nodes, "edges": edges,
    }


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def archify_render(archify_bin, spec_json, out_html):
    rc, out, err = run(["node", str(archify_bin), "render", "workflow",
                        str(spec_json), str(out_html), "--quality", "showcase"])
    if rc != 0 or not Path(out_html).is_file():
        return False, (err or out)[:500]
    return True, ""


def find_playwright():
    """Tìm node_modules/playwright đã cài trong máy."""
    for candidate in [
        Path.home() / ".agents/skills/archify/node_modules/playwright/package.json",
        Path("/Users/longtd/Desktop/WORK/Pre-Sale/node_modules/playwright/package.json"),
    ]:
        if candidate.is_file():
            return candidate.parent.parent.parent  # dir chứa node_modules
    # Last resort: npm ls global
    rc, out, _ = run(["npm", "root", "-g"])
    if rc == 0:
        p = Path(out.strip()) / "playwright"
        if p.is_dir():
            return Path(out.strip()).parent
    return None


SCREENSHOT_MJS = """
import { chromium } from 'playwright';
import { existsSync } from 'fs';
import path from 'path';
const [,, viewport, ...htmls] = process.argv;
const [vw, vh] = viewport.split('x').map(Number);
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: vw, height: vh }, deviceScaleFactor: 2 });
const page = await ctx.newPage();
for (const h of htmls) {
  if (!existsSync(h)) { console.error('missing:', h); continue; }
  const png = h.replace(/\\.html$/, '.png');
  await page.goto('file://' + path.resolve(h), { waitUntil: 'networkidle' });
  await page.waitForTimeout(500);
  const target = await page.$('svg') || await page.$('body');
  await target.screenshot({ path: png, omitBackground: false });
  console.log('OK', png);
}
await browser.close();
"""


def screenshot_all(htmls, viewport):
    """Dùng Playwright chromium để screenshot tất cả HTML."""
    pw_root = find_playwright()
    if pw_root is None:
        return False, "Không tìm thấy Playwright node_modules. Cài: npm i -D playwright + npx playwright install chromium"
    script = Path(pw_root) / "__archify_screenshot.mjs"
    script.write_text(SCREENSHOT_MJS)
    try:
        rc, out, err = run(["node", str(script), viewport, *map(str, htmls)], cwd=pw_root)
        if rc != 0:
            return False, (err or out)[:500]
        return True, out
    finally:
        script.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("business_json", help="Đường dẫn business.json")
    ap.add_argument("--out", required=True, help="Thư mục xuất (_internal/archify)")
    ap.add_argument("--archify-bin", default=str(ARCHIFY_DEFAULT),
                    help=f"Archify CLI path (default: {ARCHIFY_DEFAULT})")
    ap.add_argument("--viewport", default="1600x1200", help="Playwright viewport (WxH)")
    ap.add_argument("--overview-title", default="Tổng quan luồng nghiệp vụ")
    a = ap.parse_args()

    biz_path = Path(a.business_json).resolve()
    biz = json.loads(biz_path.read_text(encoding="utf-8"))
    biz.setdefault("overview_title", a.overview_title)
    out_dir = Path(a.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if not Path(a.archify_bin).is_file():
        print(f"ERROR: archify CLI không tồn tại: {a.archify_bin}", file=sys.stderr)
        return 2

    # 1. Build specs
    specs = []
    overview_spec = build_overview_spec(biz, "flow-overview.html")
    overview_path = out_dir / "flow-overview.json"
    overview_path.write_text(json.dumps(overview_spec, ensure_ascii=False, indent=2))
    specs.append(("overview", overview_path, out_dir / "flow-overview.html"))

    for flow in biz.get("flows", []):
        fid = slug(flow["title"])
        spec = build_single_flow_spec(flow, f"flow-{fid}.html")
        p_json = out_dir / f"flow-{fid}.json"
        p_html = out_dir / f"flow-{fid}.html"
        p_json.write_text(json.dumps(spec, ensure_ascii=False, indent=2))
        specs.append((fid, p_json, p_html))

    print(f"[1/3] Wrote {len(specs)} JSON specs")

    # 2. Render HTML
    html_paths = []
    failures = []
    for fid, p_json, p_html in specs:
        ok, err = archify_render(a.archify_bin, p_json, p_html)
        if ok:
            html_paths.append(p_html)
        else:
            failures.append((fid, err))

    if failures:
        print(f"[2/3] Archify render FAIL cho {len(failures)} flow:", file=sys.stderr)
        for fid, err in failures:
            print(f"  - {fid}: {err[:200]}", file=sys.stderr)
        return 3

    print(f"[2/3] Archify render OK: {len(html_paths)} HTML")

    # 3. Screenshot → PNG
    ok, msg = screenshot_all(html_paths, a.viewport)
    if not ok:
        print(f"[3/3] Playwright screenshot FAIL: {msg}", file=sys.stderr)
        return 4
    png_count = len(list(out_dir.glob("*.png")))
    print(f"[3/3] Screenshot OK: {png_count} PNG")

    # 4. Update business.json
    name_to_png = {}
    for flow in biz.get("flows", []):
        fid = slug(flow["title"])
        png = out_dir / f"flow-{fid}.png"
        if png.is_file():
            flow["flow_image"] = str(png)
            name_to_png[flow["title"]] = str(png)

    biz_path.write_text(json.dumps(biz, ensure_ascii=False, indent=2))
    print(f"[4/4] business.json updated với {len(name_to_png)} flow_image")

    print(json.dumps({
        "overview_png": str(out_dir / "flow-overview.png"),
        "per_flow_pngs": {k: v for k, v in name_to_png.items()},
        "html_count": len(html_paths),
        "png_count": png_count,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
