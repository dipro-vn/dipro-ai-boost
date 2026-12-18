#!/usr/bin/env python3
"""Gate V-O4: kiểm chất lượng flow.json sinh từ code (feedback 17/12/2026).

Usage: python3 verify-flows.py <flows-dir> [--out <gate-file>]

Check:
    1. ≥ 3 flow.json tồn tại
    2. Mỗi flow có schema hợp lệ (title, actors, main.steps, exceptions)
    3. Mỗi step có `ref` (file:line hoặc mô tả nguồn)
    4. Mỗi exception có `ref` trỏ code (file:line)
    5. Text không chứa thuật ngữ technical cấm (API-, /api/..., prisma., throw, res.status)
    6. Mỗi flow có ≥ 2 steps + ≥ 1 exception hoặc note
    7. Actor id trong steps phải có trong actors[]
"""
import argparse, json, re, sys
from pathlib import Path

TECH_WORDS = [
    r'\bAPI-\d+\b', r'\b/api/\S+', r'\bprisma\.\w+',
    r'\bthrow\s+new\s+\w+Error', r'\bres\.status\(\s*\d+',
    r'\b[A-Z][a-zA-Z]+Controller\b', r'\bforeign key\b', r'\bmigration\b',
]

def check_flow(path):
    errs = []
    d = json.loads(path.read_text(encoding="utf-8"))
    # schema
    for k in ("id", "title", "actors", "main"):
        if k not in d:
            errs.append(f"[SCHEMA] thiếu field `{k}`")
    if "main" in d and "steps" not in d["main"]:
        errs.append("[SCHEMA] thiếu main.steps")
    steps = d.get("main", {}).get("steps", [])
    exceptions = d.get("exceptions", [])
    actor_ids = {a["id"] for a in d.get("actors", [])}

    if len(steps) < 2:
        errs.append(f"[STEPS] cần ≥ 2, có {len(steps)}")
    if len(exceptions) < 1:
        errs.append("[EXC] cần ≥ 1 exception (hoặc note rõ 'không có error path trong code')")

    # steps have ref
    for s in steps:
        if not s.get("ref"):
            errs.append(f"[REF] step `{s.get('id')}` thiếu `ref`")
        if s.get("actor") not in actor_ids:
            errs.append(f"[ACTOR] step `{s.get('id')}` actor `{s.get('actor')}` không có trong actors[]")
        for lang_text in s.get("text", []):
            for pat in TECH_WORDS:
                if re.search(pat, str(lang_text)):
                    errs.append(f"[TECH] step `{s.get('id')}` còn thuật ngữ: {re.search(pat, str(lang_text)).group(0)}")

    # exceptions have ref + no tech words
    for e in exceptions:
        if not e.get("ref"):
            errs.append(f"[REF] exception `{e.get('id')}` thiếu `ref`")
        for lang_text in e.get("trigger", []) + [s.get("text", [""])[-1] for s in e.get("steps", [])]:
            for pat in TECH_WORDS:
                if re.search(pat, str(lang_text)):
                    errs.append(f"[TECH] exc `{e.get('id')}` còn: {re.search(pat, str(lang_text)).group(0)}")

    return errs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flows_dir")
    ap.add_argument("--out")
    a = ap.parse_args()

    flows = list(Path(a.flows_dir).glob("*.json"))
    if len(flows) < 3:
        print(f"FAIL: cần ≥ 3 flow.json, có {len(flows)}", file=sys.stderr)
        return 1

    lines = ["# V-O4 — flow-from-code gates\n"]
    lines.append(f"Số flow: **{len(flows)}**\n")
    lines.append("| # | Flow | PASS/FAIL | Lỗi |")
    lines.append("|---|---|---|---|")
    total_err = 0
    for i, f in enumerate(sorted(flows), 1):
        errs = check_flow(f)
        if errs:
            total_err += 1
            lines.append(f"| {i} | `{f.name}` | **FAIL** | " + "; ".join(errs[:3]) + " |")
        else:
            lines.append(f"| {i} | `{f.name}` | PASS |  |")
    pass_n = len(flows) - total_err
    lines.append(f"\n**{len(flows)} flow · {pass_n} PASS · {total_err} FAIL**")

    out_text = "\n".join(lines)
    print(out_text)
    if a.out:
        Path(a.out).write_text(out_text, encoding="utf-8")
    return 0 if total_err == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
