#!/usr/bin/env python3
"""Extract design tokens từ FE code để CR view HTML dùng (feedback 22/12/2026).

Đọc theo thứ tự ưu tiên:
    1. tailwind.config.ts / tailwind.config.js → theme.colors + fontFamily
    2. src/styles/_variables.scss → SCSS variables ($primary-color: #xxx;)
    3. theme.ts / theme.js → object export
    4. inventory.md ## 05_UI_Structure (baseline) → fallback

Output: JSON theo schema cr-view.json `tokens` block:
    {"color": {...}, "font": {...}, "radius": "...", "spacing": "..."}

Usage:
    python3 extract-fe-tokens.py --fe-repo <path> [--inventory <md>] [--out <json>]
"""
import argparse, json, re, sys
from pathlib import Path

# ---------- Patterns ----------
HEX_COLOR = re.compile(r'#(?:[0-9a-fA-F]{3}){1,2}\b')
# Tailwind theme.colors: `primary: '#006DC6'` or `primary: { DEFAULT: '#...' }`
TW_COLOR_SIMPLE = re.compile(r'[\'"]?(\w[\w-]*)[\'"]?\s*:\s*[\'"](#[0-9a-fA-F]{3,8})[\'"]')
# SCSS: $primary: #006DC6;
SCSS_VAR = re.compile(r'\$([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8}|[\w-]+)\s*[!;]')
# CSS custom property: --primary: #006DC6;
CSS_VAR = re.compile(r'--([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8}|rgba?\([^)]+\))\s*;')


# Mapping từ tên biến FE → key chuẩn trong cr-view tokens.color
# Agent sẽ ưu tiên match nhiều candidate, chọn cái đầu tiên
KEY_CANDIDATES = {
    "primary":       ["primary", "primary-color", "brand", "main-color", "site-main", "admin-main"],
    "primary_hover": ["primary-hover", "primary-dark", "brand-hover"],
    "text":          ["text", "text-primary", "text-base", "foreground", "font-color", "fg"],
    "text_mut":      ["text-muted", "text-secondary", "mut", "text-sub"],
    "bg":            ["bg", "background", "bg-primary", "surface"],
    "bg_alt":        ["bg-alt", "bg-secondary", "surface-alt", "panel"],
    "border":        ["border", "border-color", "divider"],
    "success":       ["success", "green", "ok"],
    "warning":       ["warning", "orange", "amber"],
    "error":         ["error", "red", "danger"],
    "accent":        ["accent", "accent-color", "secondary"],
}

DEFAULT_TOKENS = {
    "color": {
        "primary":       "#006DC6",
        "primary_hover": "#0055a3",
        "text":          "#242424",
        "text_mut":      "#6b7280",
        "bg":            "#ffffff",
        "bg_alt":        "#f8fafc",
        "border":        "#e2e8f0",
        "success":       "#00A63C",
        "warning":       "#F4860C",
        "error":         "#dc2626",
        "accent":        "#17C1CE",
    },
    "font": {
        "family":   '"Hiragino Kaku Gothic Pro", "Noto Sans JP", sans-serif',
        "size_base": "14px",
        "size_h1":   "20px",
        "size_h2":   "16px",
    },
    "radius":  "6px",
    "spacing": "16px",
}


def scan_tailwind(repo_path):
    """Scan tailwind.config.* → dict[name] = hex."""
    tokens = {}
    for name in ("tailwind.config.ts", "tailwind.config.js", "tailwind.config.mjs"):
        p = repo_path / name
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            continue
        # Simple extract: bất kỳ key: '#hex'
        for m in TW_COLOR_SIMPLE.finditer(text):
            key, val = m.group(1).lower(), m.group(2)
            tokens[key] = val
        # FontFamily: `sans: ['"Noto Sans JP"', ...]`
        m = re.search(r'fontFamily\s*:\s*\{[^}]*sans\s*:\s*\[([^\]]+)\]', text, re.S)
        if m:
            fonts = re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))
            if fonts:
                tokens["_font_family"] = ", ".join(fonts)
        return tokens
    return tokens


def scan_scss(repo_path):
    tokens = {}
    for scss in list(repo_path.rglob("*variables*.scss"))[:3] + list(repo_path.rglob("theme*.scss"))[:2]:
        try:
            text = scss.read_text(encoding="utf-8")
        except Exception:
            continue
        for m in SCSS_VAR.finditer(text):
            key, val = m.group(1).lower(), m.group(2)
            if val.startswith("#"):
                tokens.setdefault(key, val)
    return tokens


def scan_css_vars(repo_path):
    tokens = {}
    for css in list(repo_path.rglob("*.css"))[:30] + list(repo_path.rglob("*.scss"))[:30]:
        try:
            text = css.read_text(encoding="utf-8")
        except Exception:
            continue
        for m in CSS_VAR.finditer(text):
            key, val = m.group(1).lower(), m.group(2)
            if val.startswith("#"):
                tokens.setdefault(key, val)
    return tokens


def scan_inventory(inv_path):
    """Đọc inventory.md ## 05_UI_Structure → extract hex."""
    tokens = {}
    if not inv_path or not Path(inv_path).is_file():
        return tokens
    text = Path(inv_path).read_text(encoding="utf-8")
    m = re.search(r'##\s*05_UI_Structure\s*\n(.+?)(?=\n##\s|$)', text, re.S)
    if not m:
        return tokens
    ui_section = m.group(1)
    # Match "Primary: #hex" or "`#hex`"
    for line in ui_section.splitlines():
        kv = re.match(r'[-*\s]*(\w[\w\s]*?):\s*[`]?(#[0-9a-fA-F]{3,8})', line)
        if kv:
            key = kv.group(1).strip().lower().replace(" ", "-")
            tokens[key] = kv.group(2)
    return tokens


def map_candidates(raw_tokens):
    """Map raw FE tokens → chuẩn cr-view keys bằng KEY_CANDIDATES."""
    result = dict(DEFAULT_TOKENS["color"])  # copy defaults as fallback
    for key, candidates in KEY_CANDIDATES.items():
        for cand in candidates:
            if cand in raw_tokens:
                result[key] = raw_tokens[cand]
                break
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fe-repo", required=True, help="Đường dẫn FE repo (có tailwind.config)")
    ap.add_argument("--inventory", help="Baseline inventory.md")
    ap.add_argument("--out", help="Ghi JSON vào file (mặc định stdout)")
    a = ap.parse_args()

    repo = Path(a.fe_repo).resolve()
    if not repo.is_dir():
        print(f"ERROR: FE repo không tồn tại: {repo}", file=sys.stderr)
        return 2

    # Merge sources: tailwind > scss > css > inventory
    raw = {}
    raw.update(scan_inventory(a.inventory) if a.inventory else {})
    raw.update(scan_css_vars(repo))
    raw.update(scan_scss(repo))
    tw = scan_tailwind(repo)
    raw.update({k: v for k, v in tw.items() if not k.startswith("_")})

    # Build result
    tokens = {
        "color": map_candidates(raw),
        "font": dict(DEFAULT_TOKENS["font"]),
        "radius":  DEFAULT_TOKENS["radius"],
        "spacing": DEFAULT_TOKENS["spacing"],
    }
    if "_font_family" in tw:
        tokens["font"]["family"] = tw["_font_family"]

    tokens["_source"] = {
        "fe_repo": str(repo),
        "inventory": a.inventory or None,
        "raw_token_count": len(raw),
        "matched_keys": [k for k in tokens["color"]
                         if tokens["color"][k] != DEFAULT_TOKENS["color"][k]],
    }

    text = json.dumps(tokens, ensure_ascii=False, indent=2)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}", file=sys.stderr)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
