#!/usr/bin/env python3
"""Scan FE repo deeper để sinh CSS mockup đồng bộ 100% với website.

Khác extract-fe-tokens.py (chỉ primitives):
- Detect component library (MUI / Antd / Chakra / Tailwind / MantineUI)
- Scan SCSS theo flavor: site vs admin (vd `_user-base.scss`, `_admin-base.scss`)
- Scan class names thực trong .scss modules (button, input, card)
- Output JSON có `component_css` để build-cr-view-html.py inject vào .mockup-frame

Usage:
    python3 scan-fe-components.py --fe-repo <path> --flavor user|admin \\
        [--out tokens-enhanced.json]
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path

HEX = re.compile(r'#(?:[0-9a-fA-F]{3}){1,2}\b')
SCSS_VAR = re.compile(r'\$([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8}|[\w\-\s(),]+)\s*[!;]')


def scan_variant_scss(repo_path, flavor):
    """Trả về raw dict {var_name: value} từ scss variant file (user / admin / primary)."""
    candidates = {
        "admin": ["_admin-base.scss", "admin-base.scss", "admin.scss", "_admin.scss"],
        "user":  ["_user-base.scss", "user-base.scss", "user.scss", "_user.scss", "_site.scss"],
    }
    found = {}
    for name in candidates.get(flavor, []):
        for p in repo_path.rglob(name):
            text = p.read_text(encoding="utf-8", errors="ignore")
            for m in SCSS_VAR.finditer(text):
                found[m.group(1).lower()] = m.group(2).strip()
            found["_source"] = str(p.relative_to(repo_path))
            return found
    # Fallback: _variables.scss
    for p in list(repo_path.rglob("_variables.scss"))[:1]:
        text = p.read_text(encoding="utf-8", errors="ignore")
        for m in SCSS_VAR.finditer(text):
            found[m.group(1).lower()] = m.group(2).strip()
        found["_source"] = str(p.relative_to(repo_path))
    return found


def detect_lib(repo_path):
    """Detect UI library từ package.json."""
    pkg = repo_path / "package.json"
    if not pkg.is_file():
        return "unknown"
    text = pkg.read_text(encoding="utf-8")
    if '"@mui/material"' in text:
        return "mui"
    if '"antd"' in text:
        return "antd"
    if '"@chakra-ui/react"' in text:
        return "chakra"
    if '"@mantine/core"' in text:
        return "mantine"
    if '"tailwindcss"' in text:
        return "tailwind"
    return "custom"


def build_component_css(flavor, lib, raw):
    """Sinh CSS cho .mockup-frame .screen, .btn, .input... dùng tokens thực."""
    # Map key chuẩn
    def pick(*keys, default=None):
        for k in keys:
            if k in raw:
                return raw[k]
        return default

    if flavor == "admin":
        primary = pick("ad-blue-color", "ad-primary", "primary-color", default="#006dc6")
        primary_bg = pick("ad-button-bg-color", default=primary)  # gradient admin
        text = pick("ad-text-color", default="#262627")
        bg = pick("ad-bg", default="#f4faff")
        bg_card = pick("ad-white-color", default="#f5f5f5")
        line = pick("ad-line-color", default="#d9d9d9")
        link = pick("ad-text-link", default="#2cabf3")
        red = pick("ad-red-color", default="#dc0404")
        green = pick("ad-text-green-color", "ad-green-color", default="#00b900")
    else:
        primary = pick("primary-color", default="#11065e")
        primary_bg = primary
        text = pick("header-black-color", default="#242424")
        bg = pick("white-color", default="#ffffff")
        bg_card = "#f8fafc"
        line = pick("submit-color", default="#e5e7eb")
        link = pick("secondary-color", default="#17c1ce")
        red = pick("negative-color", "red-color", default="#fa003e")
        green = pick("positive-color", default="#00a63c")

    # MUI buttons có gradient, border radius 4px
    # Antd buttons flat, 6px
    # Others: default 4px
    btn_radius = "4px" if lib in ("mui", "custom") else "6px"

    # CSS inject
    btn_bg_decl = f"background: {primary_bg};" if "linear-gradient" in primary_bg else f"background: {primary};"
    css = f"""
/* Component CSS — scan từ FE repo ({raw.get('_source', '?')}) · lib={lib} · flavor={flavor} */
.mockup-frame {{
  background: {bg};
  color: {text};
  font-family: "ヒラギノ角ゴ Pro W3", "Hiragino Kaku Gothic Pro", "Meiryo", "Helvetica Neue", sans-serif;
  font-size: 14px;
}}
.mockup-frame .screen {{
  background: {bg};
  border: 1px solid {line};
  border-radius: 8px;
  overflow: hidden;
}}
.mockup-frame .screen-header {{
  {btn_bg_decl}
  color: #fff;
  padding: 14px 18px;
  font-weight: 600;
  font-size: 15px;
}}
.mockup-frame .screen-body {{ padding: 18px; }}
.mockup-frame .screen-body > * + * {{ margin-top: 12px; }}
.mockup-frame label {{
  display: block;
  font-weight: 500;
  font-size: 12px;
  color: {text};
  margin-bottom: 4px;
}}
.mockup-frame input,
.mockup-frame select,
.mockup-frame textarea {{
  width: 100%;
  padding: 8px 10px;
  border: 1px solid {line};
  border-radius: {btn_radius};
  font: inherit;
  font-size: 13px;
  background: #fff;
  color: {text};
  box-sizing: border-box;
}}
.mockup-frame input:focus {{
  outline: 2px solid {primary};
  outline-offset: -1px;
}}
.mockup-frame .btn-primary {{
  {btn_bg_decl}
  color: #fff;
  border: none;
  padding: 10px 20px;
  border-radius: {btn_radius};
  cursor: pointer;
  font: inherit;
  font-weight: 600;
  font-size: 13px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.08);
  text-transform: none;
  letter-spacing: 0.02em;
}}
.mockup-frame .btn-primary:hover {{
  opacity: 0.9;
}}
.mockup-frame .btn-secondary {{
  background: #fff;
  color: {primary};
  border: 1px solid {primary};
  padding: 10px 20px;
  border-radius: {btn_radius};
  cursor: pointer;
  font: inherit;
  font-weight: 600;
  font-size: 13px;
}}
.mockup-frame .table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
  background: #fff;
}}
.mockup-frame .table th,
.mockup-frame .table td {{
  padding: 10px 12px;
  border-bottom: 1px solid {line};
  text-align: left;
}}
.mockup-frame .table th {{
  background: {bg_card};
  font-weight: 600;
  color: {text};
  font-size: 12px;
}}
.mockup-frame .table tbody tr:hover {{
  background: {bg_card};
}}
.mockup-frame .chip-new {{
  background: {green}22;
  color: {green};
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
}}
.mockup-frame .chip-upd {{
  background: #fef3c7;
  color: #d97706;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
}}
.mockup-frame .alert-error {{
  background: {red}1a;
  color: {red};
  padding: 10px 14px;
  border-radius: {btn_radius};
  border-left: 3px solid {red};
  font-size: 13px;
}}
.mockup-frame .modal {{
  border: none;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
  max-width: 460px;
  margin: 0 auto;
  background: {bg};
}}
.mockup-frame a {{
  color: {link};
  text-decoration: none;
}}
.mockup-frame a:hover {{
  text-decoration: underline;
}}
"""

    return {
        "flavor": flavor,
        "lib": lib,
        "primary": primary,
        "primary_bg": primary_bg,
        "text": text,
        "bg": bg,
        "line": line,
        "red": red,
        "green": green,
        "component_css": css,
        "source": raw.get("_source", ""),
        "raw_vars_count": len([k for k in raw if not k.startswith("_")]),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fe-repo", required=True)
    ap.add_argument("--flavor", default="admin", choices=["admin", "user"],
                    help="Scan admin area hay user area (default: admin)")
    ap.add_argument("--out")
    a = ap.parse_args()

    repo = Path(a.fe_repo).resolve()
    if not repo.is_dir():
        print(f"ERROR: FE repo không tồn tại: {repo}", file=sys.stderr)
        return 2

    lib = detect_lib(repo)
    raw = scan_variant_scss(repo, a.flavor)
    result = build_component_css(a.flavor, lib, raw)

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}", file=sys.stderr)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
