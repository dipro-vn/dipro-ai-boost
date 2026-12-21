#!/usr/bin/env python3
"""Gate V-STYLE: quét output khách đọc có vi phạm writing-style.md không.

Áp dụng cho:
    - cr-view.json (text trong flow/screen_flow/proposals, không strict với mockup_html)
    - Impact.xlsx sheet Summary, Q&A
    - CR_View.html (text ngoài <style> và <script>)

Usage:
    python3 verify-writing-style.py --files <file1> <file2> ... [--out <gate.md>]

Exit 0 = PASS, exit 1 = FAIL.
"""
import argparse, json, re, sys
from pathlib import Path

# Patterns cấm
CODE_PATTERNS = [
    (r"\bCR-\d+(?:\.\d+)?\b", "Mã CR nội bộ"),
    (r"\bIMP-\d+\b", "Mã Impact nội bộ"),
    (r"\bSC-\d+\b", "Mã Screen nội bộ"),
    (r"\bAPI-\d+\b", "Mã API nội bộ"),
    (r"\bCQ-\d+\b", "Mã Open Question nội bộ"),
    (r"\bEV-\d+\b", "Mã Evidence nội bộ"),
    (r"\bROLE-\d+\b", "Mã Role nội bộ"),
    (r"\bFL-\d+\b", "Mã Function Lane nội bộ"),
    (r"\bFR-\d+\b", "Mã Function Requirement nội bộ"),
    (r"\bOQ-\d+\b", "Mã Open Question nội bộ"),
]

ABBREV_PATTERNS = [
    (r"\bPM phía KH\b", "Dùng 'Khách' thay 'PM phía KH'"),
    (r"\bPM phía khách\b", "Dùng 'Khách'"),
    (r"\bBrSE\b", "Dùng 'Kỹ sư cầu nối' hoặc 'đội phát triển'"),
    (r"(?<![a-zA-Z])KH(?![a-zA-Z])", "Dùng 'khách hàng' thay 'KH'"),
    (r"(?<![a-zA-Z])MD(?![a-zA-Z])", "Dùng 'ngày công' thay 'MD'"),
    (r"(?<![a-zA-Z0-9])UPD(?![a-zA-Z0-9])", "Dùng 'Cập nhật' / 'Sửa' thay 'UPD'"),
    (r"(?<![a-zA-Z0-9])NEW(?![a-zA-Z0-9])", "Dùng 'Mới' / 'Thêm' thay 'NEW'"),
    (r"(?<![a-zA-Z0-9])DEL(?![a-zA-Z0-9])", "Dùng 'Bỏ' / 'Xoá' thay 'DEL'"),
    (r"(?<![a-zA-Z0-9])IMPACT(?![a-zA-Z0-9])", "Dùng 'Ảnh hưởng gián tiếp' thay 'IMPACT'"),
]

AI_WORDS = [
    (r"\bdelve\b", "AI word"),
    (r"\btestament\b", "AI word"),
    (r"\bpivotal\b", "AI word"),
    (r"\bcrucial\b", "AI word"),
    (r"\bgame-changer\b", "AI word"),
    (r"\btransformative\b", "AI word"),
    (r"\bit is worth noting\b", "AI word"),
    (r"\bit is important to note\b", "AI word"),
    (r"\blet'?s dive in\b", "AI word"),
    (r"\bshowcas(?:e|ing)\b", "AI word"),
    (r"đáng chú ý", "AI word VI"),
    (r"điều quan trọng cần lưu ý", "AI word VI"),
    (r"bước ngoặt", "AI word VI"),
    (r"không phải chỉ.{0,20}, mà còn", "Cấu trúc 'không phải X mà Y'"),
    (r"không chỉ.{0,20}, mà.{0,20}còn", "Cấu trúc 'không chỉ X mà Y'"),
]

ALL_PATTERNS = (
    [(p, "CODE", desc) for p, desc in CODE_PATTERNS]
    + [(p, "ABBREV", desc) for p, desc in ABBREV_PATTERNS]
    + [(p, "AI", desc) for p, desc in AI_WORDS]
)


def strip_html(text):
    """Bỏ <style>, <script>, <code>, attributes."""
    text = re.sub(r'<style[^>]*>.*?</style>', ' ', text, flags=re.S)
    text = re.sub(r'<script[^>]*>.*?</script>', ' ', text, flags=re.S)
    text = re.sub(r'<code[^>]*>.*?</code>', ' ', text, flags=re.S)
    # attributes (class="...", data-*="...") không phải text khách đọc
    text = re.sub(r'<[^>]+>', ' ', text)
    return text


def scan_text(text, context=""):
    """Trả về list các vi phạm.

    CODE + ABBREV: case-sensitive (viết tắt luôn uppercase).
    AI words: case-insensitive.
    """
    violations = []
    for pat, kind, desc in ALL_PATTERNS:
        flags = re.IGNORECASE if kind == "AI" else 0
        for m in re.finditer(pat, text, flags):
            violations.append({
                "kind": kind,
                "match": m.group(0),
                "desc": desc,
                "context": context,
                "snippet": text[max(0, m.start()-30):min(len(text), m.end()+30)].strip(),
            })
    return violations


def scan_file(path):
    p = Path(path)
    if not p.is_file():
        return [{"kind": "ERROR", "match": "", "desc": f"File không tồn tại: {path}", "context": path, "snippet": ""}]
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".json":
        try:
            data = json.loads(text)
            text = extract_text_from_json(data)
        except Exception as e:
            return [{"kind": "ERROR", "match": "", "desc": f"JSON parse lỗi: {e}", "context": path, "snippet": ""}]
    elif p.suffix.lower() in (".html", ".htm"):
        text = strip_html(text)
    return scan_text(text, str(path))


SKIP_JSON_KEYS = {"id", "ref", "evidence", "scenario_id", "cr_id", "cr_version",
                  "baseline_version", "source_ref", "rate_code", "mockup_html",
                  "actor", "lane", "from", "to", "at", "kind", "icon", "type",
                  "change_type", "axis", "cr_item", "baseline_ref", "criteria",
                  "status", "owner", "tokens_source", "_source", "fe_repo"}


def extract_text_from_json(obj, parent_key=""):
    """Chỉ lấy text field người đọc. Skip ID / ref / mockup_html / schema fields."""
    parts = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP_JSON_KEYS:
                continue
            parts.append(extract_text_from_json(v, k))
    elif isinstance(obj, list):
        for item in obj:
            parts.append(extract_text_from_json(item, parent_key))
    elif isinstance(obj, str):
        # Skip paths and short technical strings
        if "/" in obj and obj.endswith((".json", ".png", ".html", ".xlsx", ".md", ".ts", ".tsx", ".js", ".py")):
            return ""
        if re.match(r"^[a-z][\w-]*$", obj) and len(obj) < 20:
            return ""  # likely id/slug
        parts.append(obj)
    return " || ".join(p for p in parts if p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", nargs="+", required=True)
    ap.add_argument("--out")
    ap.add_argument("--allow-codes", action="store_true",
                    help="Bỏ qua mã nội bộ (dùng cho file nội bộ như cr.json)")
    a = ap.parse_args()

    all_violations = []
    for f in a.files:
        v = scan_file(f)
        if a.allow_codes:
            v = [x for x in v if x["kind"] != "CODE"]
        all_violations.extend(v)

    # Group by kind
    by_kind = {}
    for v in all_violations:
        by_kind.setdefault(v["kind"], []).append(v)

    lines = ["# V-STYLE — gate văn phong"]
    lines.append(f"\nFiles: {', '.join(a.files)}\n")

    total = len(all_violations)
    if total == 0:
        lines.append("**0 vi phạm · PASS**")
        rc = 0
    else:
        for kind in ("CODE", "ABBREV", "AI", "ERROR"):
            vs = by_kind.get(kind, [])
            if not vs:
                continue
            kind_name = {"CODE": "Mã nội bộ", "ABBREV": "Viết tắt", "AI": "Từ AI", "ERROR": "Lỗi file"}[kind]
            lines.append(f"\n## {kind_name} — {len(vs)} vi phạm")
            lines.append("| # | Match | Gợi ý sửa | Context |")
            lines.append("|---|---|---|---|")
            for i, v in enumerate(vs[:20], 1):
                snippet = v["snippet"][:60].replace("|", "\\|")
                lines.append(f"| {i} | `{v['match']}` | {v['desc']} | …{snippet}… |")
            if len(vs) > 20:
                lines.append(f"| ... | | | +{len(vs) - 20} vi phạm nữa |")
        lines.append(f"\n**{total} vi phạm · FAIL**")
        rc = 1

    out_text = "\n".join(lines)
    print(out_text)
    if a.out:
        Path(a.out).write_text(out_text, encoding="utf-8")
    return rc


if __name__ == "__main__":
    sys.exit(main())
