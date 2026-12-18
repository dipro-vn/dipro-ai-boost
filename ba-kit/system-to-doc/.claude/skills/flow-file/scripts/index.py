#!/usr/bin/env python3
"""Tạo index.html liệt kê các flow đã render. Dùng: python3 index.py <thư mục chứa flow JSON> <thư mục HTML>"""
import json, sys, html
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = []
for f in sorted(src.glob("*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    if "main" not in d: continue
    t = d["title"][0] if isinstance(d["title"], list) else d["title"]
    rows.append(f'<li><a href="{d["id"]}.html">{html.escape(t)}</a> ({len(d.get("exceptions", []))})</li>')
(out / "index.html").write_text('<!doctype html><meta charset="utf-8"><title>Flows</title><h1>Flows</h1><ul>' + "".join(rows) + "</ul>", encoding="utf-8")
print(out / "index.html", len(rows), "flows")
