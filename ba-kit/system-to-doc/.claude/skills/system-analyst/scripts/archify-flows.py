#!/usr/bin/env python3
"""Sinh Archify SEQUENCE PNG cho O1 Overview (feedback 21/12/2026).

Thay đổi so với workflow:
    - Dùng `diagram_type: sequence` của Archify
    - **1 actor = 1 sequence file** đi qua TẤT CẢ scenario actor tham gia
    - Mỗi scenario có cross-actor handoff (vd Khách → Hệ thống → Admin → Khách)
    - Overview tổng = 1 sequence hợp nhất các scenario của `main_actor`

Input: `_internal/scenarios.json` (schema trong usecase-flow/scenarios-schema.md)
Output:
    - `_internal/archify/sequence-<actor>.html` + `.png` (1 file / actor)
    - `_internal/archify/sequence-overview.html` + `.png` (hợp nhất 5-8 scenario)
    - Update `_internal/business.json` với `flow_image` cho mỗi flow (map scenario → PNG)

Usage:
    python3 archify-flows.py <scenarios.json> --out <_internal>/archify \\
        [--business-json <_internal>/business.json] \\
        [--archify-bin <path>] [--viewport 2400x1800]
"""
import argparse, json, os, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

ARCHIFY_DEFAULT = Path.home() / ".agents" / "skills" / "archify" / "bin" / "archify.mjs"

# Archify sequence participant types (allowed)
TYPE_MAP = {
    "guest":   "external",
    "staff":   "frontend",
    "tenant":  "frontend",
    "center":  "frontend",
    "system":  "backend",
    "external":"external",
}

# Message variants (Archify allowed): default | emphasis | return | dashed | security
VARIANT_FROM_KIND = {
    "duplicate": "emphasis", "timeout": "dashed",
    "error": "emphasis", "data": "dashed",
    "permission": "security", "external": "dashed", "cancel": "dashed",
}

MESSAGE_SPACING_Y = 32  # px giữa 2 message
MESSAGE_START_Y = 180   # Archify yêu cầu >= 160
MESSAGE_LABEL_MAX_LEN = 40
MIN_VIEWBOX_H = 480


def slug(s):
    s = s.lower()
    for a, b in [("á","a"),("à","a"),("ả","a"),("ã","a"),("ạ","a"),("â","a"),("ă","a"),
                 ("đ","d"),("é","e"),("è","e"),("ẻ","e"),("ẽ","e"),("ẹ","e"),("ê","e"),
                 ("í","i"),("ì","i"),("ỉ","i"),("ĩ","i"),("ị","i"),
                 ("ó","o"),("ò","o"),("ỏ","o"),("õ","o"),("ọ","o"),("ô","o"),("ơ","o"),
                 ("ú","u"),("ù","u"),("ủ","u"),("ũ","u"),("ụ","u"),("ư","u"),
                 ("ý","y"),("ỳ","y"),("ỷ","y"),("ỹ","y"),("ỵ","y")]:
        s = s.replace(a, b)
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s)).strip("-")[:50]


def short(text, maxlen=MESSAGE_LABEL_MAX_LEN):
    """Rút gọn label nhưng cố giữ ý nghĩa."""
    text = str(text).strip()
    if len(text) <= maxlen:
        return text
    # cắt tại space gần cuối
    return text[: maxlen - 1].rsplit(" ", 1)[0] + "…"


def participant_spec(actors_dict, aid):
    """1 participant entry cho sequence spec."""
    a = actors_dict.get(aid, {})
    label = a.get("label_vi", aid.title())
    sublabel = a.get("label_ja", "")
    return {
        "id": aid, "type": TYPE_MAP.get(aid, "backend"),
        "label": label, "sublabel": sublabel,
    }


def build_sequence_spec(title, scenarios, actors_dict, out_filename, viewbox_w):
    """Build sequence spec từ N scenario (mỗi scenario là 1 nhóm messages với segment label).

    Return: spec dict (Archify sequence schema v1).
    """
    # Union all participants across scenarios, giữ thứ tự declared
    used_participants = []
    for sc in scenarios:
        for p in sc.get("participants", []):
            if p not in used_participants:
                used_participants.append(p)
    # Preserve order by actors_dict key order if possible
    ordered_actors = [a["id"] for a in actors_dict.values()]
    used_participants.sort(key=lambda p: ordered_actors.index(p) if p in ordered_actors else 99)

    participants = [participant_spec(actors_dict, p) for p in used_participants]

    # Messages: all scenarios back-to-back, with segment labels
    # Archify sequence yêu cầu from != to. Self-loop (vd system→system) bị skip,
    # nội dung chuyển vào label của message kế tiếp hoặc variant='emphasis'.
    messages = []
    segments = []
    y = MESSAGE_START_Y
    msg_id = 0
    skipped_self = 0
    for i, sc in enumerate(scenarios):
        segment_start_y = y
        pending_internal = None  # self-loop label pending để prefix vào message sau
        for j, m in enumerate(sc.get("messages", [])):
            if m["from"] == m["to"]:
                # Self-loop: gộp vào label của message sau
                pending_internal = short(m.get("label_vi", ""), 60)
                skipped_self += 1
                continue
            msg_id += 1
            variant = m.get("variant", "default")
            label = short(m.get("label_vi", ""), 48)
            if pending_internal:
                label = f"[{pending_internal}] → {label}"[:70]
                pending_internal = None
            messages.append({
                "id": f"m{msg_id}",
                "from": m["from"], "to": m["to"],
                "y": y, "label": label, "variant": variant,
            })
            y += MESSAGE_SPACING_Y
        segment_end_y = y
        segments.append({
            "from": max(segment_start_y - 15, 160),
            "to": max(segment_end_y - 15, 161),
            "label": f"{sc['id']} — {short(sc['title_vi'], 60)}"
        })
        y += MESSAGE_SPACING_Y  # gap giữa scenario

    total_height = max(y + 60, MIN_VIEWBOX_H)
    return {
        "schema_version": 1, "diagram_type": "sequence",
        "meta": {
            "title": title,
            "output": out_filename,
            "viewBox": [viewbox_w, total_height],
            "column_fit": "spread",
            "quality_profile": "showcase",
        },
        "participants": participants,
        "segments": segments,
        "messages": messages,
    }


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def archify_render(archify_bin, spec_json, out_html):
    rc, out, err = run(["node", str(archify_bin), "render", "sequence",
                        str(spec_json), str(out_html), "--quality", "showcase"])
    if rc != 0 or not Path(out_html).is_file():
        return False, (err or out)[:800]
    return True, ""


def find_playwright():
    for candidate in [
        Path.home() / ".agents/skills/archify/node_modules/playwright/package.json",
        Path("/Users/longtd/Desktop/WORK/Pre-Sale/node_modules/playwright/package.json"),
    ]:
        if candidate.is_file():
            return candidate.parent.parent.parent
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
  await page.waitForTimeout(800);
  // Target SVG của diagram, nếu không có thì full body
  const target = await page.$('svg.diagram, svg[class*="diagram"], main svg, svg') || await page.$('body');
  // Fit chiều cao thực: scroll + screenshot fullPage nếu cần
  const bbox = await target.boundingBox();
  if (bbox && bbox.height > vh * 0.95) {
    // SVG lớn hơn viewport → dùng screenshot fullPage
    await page.screenshot({ path: png, fullPage: true, omitBackground: false });
  } else {
    await target.screenshot({ path: png, omitBackground: false });
  }
  console.log('OK', png);
}
await browser.close();
"""


def screenshot_all(htmls, viewport):
    pw_root = find_playwright()
    if pw_root is None:
        return False, "Không tìm thấy Playwright. Cài: npm i -D playwright + npx playwright install chromium"
    script = Path(pw_root) / "__archify_screenshot.mjs"
    script.write_text(SCREENSHOT_MJS)
    try:
        rc, out, err = run(["node", str(script), viewport, *map(str, htmls)], cwd=pw_root)
        if rc != 0:
            return False, (err or out)[:500]
        return True, out
    finally:
        script.unlink(missing_ok=True)


def group_scenarios_by_actor(scenarios):
    """Trả về {actor_id: [scenario, ...]} — actor participates in these scenarios."""
    by_actor = defaultdict(list)
    for sc in scenarios:
        for p in sc.get("participants", []):
            # Skip system/external làm "primary actor" — chỉ main_actor làm center
            if p in ("system", "external"):
                continue
            by_actor[p].append(sc)
    return by_actor


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios_json", help="Đường dẫn scenarios.json")
    ap.add_argument("--out", required=True, help="Thư mục xuất (_internal/archify)")
    ap.add_argument("--business-json", help="Nếu có, update business.flows[].flow_image")
    ap.add_argument("--archify-bin", default=str(ARCHIFY_DEFAULT))
    ap.add_argument("--viewport", default="2400x1800",
                    help="Playwright viewport WxH (mặc định 2400x1800 cho không cắt chữ)")
    ap.add_argument("--viewbox-width", type=int, default=1600,
                    help="Archify viewBox width (sequence diagram)")
    a = ap.parse_args()

    scen_data = json.loads(Path(a.scenarios_json).read_text(encoding="utf-8"))
    actors_list = scen_data["actors"]
    actors_dict = {a["id"]: a for a in actors_list}
    scenarios = scen_data["scenarios"]

    out_dir = Path(a.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if not Path(a.archify_bin).is_file():
        print(f"ERROR: archify CLI không tồn tại: {a.archify_bin}", file=sys.stderr)
        return 2

    # [1/4] Build specs
    specs = []

    # Overview: hợp nhất TẤT CẢ scenario (chỉ messages có handoff chính)
    overview = build_sequence_spec(
        f"{scen_data.get('project','Hệ thống')} — Tổng quan luồng nghiệp vụ end-to-end",
        scenarios, actors_dict,
        out_filename="sequence-overview.html",
        viewbox_w=a.viewbox_width,
    )
    p_json = out_dir / "sequence-overview.json"
    p_html = out_dir / "sequence-overview.html"
    p_json.write_text(json.dumps(overview, ensure_ascii=False, indent=2))
    specs.append(("overview", p_json, p_html))

    # Per-scenario: 1 PNG / scenario — DÙNG LÀM flow_image trong business.json
    # (feedback 22/12: flow con của O1 không được gộp scenario khác → tránh duplicate)
    for sc in scenarios:
        sc_slug = slug(sc["id"])
        spec = build_sequence_spec(
            sc["title_vi"],
            [sc], actors_dict,
            out_filename=f"sequence-{sc_slug}.html",
            viewbox_w=a.viewbox_width,
        )
        p_json = out_dir / f"sequence-{sc_slug}.json"
        p_html = out_dir / f"sequence-{sc_slug}.html"
        p_json.write_text(json.dumps(spec, ensure_ascii=False, indent=2))
        specs.append((sc["id"], p_json, p_html))

    # Per-actor: context phụ (không map vào flow_image, chỉ để embed vào BUSINESS_FLOW overview tab)
    by_actor = group_scenarios_by_actor(scenarios)
    for actor_id, sc_list in sorted(by_actor.items()):
        actor_label = actors_dict.get(actor_id, {}).get("label_vi", actor_id)
        spec = build_sequence_spec(
            f"{actor_label} — {len(sc_list)} luồng nghiệp vụ liên quan",
            sc_list, actors_dict,
            out_filename=f"sequence-actor-{actor_id}.html",
            viewbox_w=a.viewbox_width,
        )
        p_json = out_dir / f"sequence-actor-{actor_id}.json"
        p_html = out_dir / f"sequence-actor-{actor_id}.html"
        p_json.write_text(json.dumps(spec, ensure_ascii=False, indent=2))
        specs.append((f"actor-{actor_id}", p_json, p_html))

    print(f"[1/4] Wrote {len(specs)} JSON specs (1 overview + {len(scenarios)} per-scenario + {len(by_actor)} per-actor)")

    # [2/4] Archify render → HTML
    html_paths = []
    failures = []
    for fid, p_json, p_html in specs:
        ok, err = archify_render(a.archify_bin, p_json, p_html)
        if ok:
            html_paths.append(p_html)
        else:
            failures.append((fid, err))

    if failures:
        print(f"[2/4] Archify render FAIL cho {len(failures)}:", file=sys.stderr)
        for fid, err in failures:
            print(f"  - {fid}: {err[:400]}", file=sys.stderr)
        return 3

    print(f"[2/4] Archify render OK: {len(html_paths)} HTML sequence")

    # [3/4] Screenshot → PNG
    ok, msg = screenshot_all(html_paths, a.viewport)
    if not ok:
        print(f"[3/4] Playwright FAIL: {msg}", file=sys.stderr)
        return 4
    png_count = len(list(out_dir.glob("sequence-*.png")))
    print(f"[3/4] Screenshot OK: {png_count} PNG")

    # [4/4] Update business.json (nếu có) — map từng flow → PNG của scenario tương ứng (1:1)
    # Match ưu tiên: (a) field `scenario_id` nếu có, (b) title khớp chính xác,
    # (c) fuzzy theo token chung ≥ 3 word (đồng nghĩa đủ overlap).
    if a.business_json and Path(a.business_json).is_file():
        biz = json.loads(Path(a.business_json).read_text(encoding="utf-8"))
        scen_by_id = {s["id"]: s for s in scenarios}
        scen_by_title = {s["title_vi"]: s for s in scenarios}

        def token_set(s):
            STOP = {"và","cơ","sở","một","của","có","cho","các","với","là","được","về","hệ","thống"}
            return {w.lower() for w in re.findall(r"\w+", s) if len(w) >= 3 and w.lower() not in STOP}

        n_updated = 0
        for f in biz.get("flows", []):
            sc = None
            if f.get("scenario_id"):
                sc = scen_by_id.get(f["scenario_id"])
            if not sc:
                sc = scen_by_title.get(f.get("title"))
            if not sc:
                # Fuzzy: chọn scenario có token overlap nhiều nhất
                ft = token_set(f.get("title", ""))
                best, best_score = None, 0
                for s in scenarios:
                    score = len(ft & token_set(s["title_vi"]))
                    if score > best_score:
                        best, best_score = s, score
                if best_score >= 2:
                    sc = best
            if not sc:
                f["flow_image"] = str(out_dir / "sequence-overview.png")
                n_updated += 1
                continue
            sc_png = out_dir / f"sequence-{slug(sc['id'])}.png"
            if sc_png.is_file():
                f["flow_image"] = str(sc_png)
                n_updated += 1
        Path(a.business_json).write_text(json.dumps(biz, ensure_ascii=False, indent=2))
        print(f"[4/4] business.json updated: {n_updated} flow_image (1 PNG / scenario)")

    print(json.dumps({
        "overview_png": str(out_dir / "sequence-overview.png"),
        "per_scenario_png": {
            sc["id"]: str(out_dir / f"sequence-{slug(sc['id'])}.png")
            for sc in scenarios
        },
        "per_actor_png": {
            aid: str(out_dir / f"sequence-actor-{aid}.png")
            for aid in by_actor
        },
        "html_count": len(html_paths),
        "png_count": png_count,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
