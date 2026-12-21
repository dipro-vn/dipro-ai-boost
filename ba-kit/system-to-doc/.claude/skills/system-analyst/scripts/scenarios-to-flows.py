#!/usr/bin/env python3
"""Convert scenarios.json (end-to-end multi-actor) → N flow.json (HongDT schema).

Mỗi scenario trở thành 1 flow.json để `flow-file/render.py` render thành HTML
swimlane (có tab Luồng chính + Bất thường).

Khác extract-flows-from-code.py:
    - Input là scenarios.json (human-curated end-to-end), không phải api-seed.csv
    - Output trung thành với cross-actor handoff
"""
import argparse, json, re, sys
from pathlib import Path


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


def convert_scenario(sc, actors_dict):
    """Scenario end-to-end → HongDT flow.json."""
    # Actors: lấy tất cả participants
    actors = []
    for pid in sc.get("participants", []):
        a = actors_dict.get(pid, {})
        actors.append({
            "id": pid,
            "name": [a.get("label_ja", pid), a.get("label_vi", pid)],
        })

    # Steps: convert messages → steps. Mỗi message = 1 step của `from` actor.
    steps = []
    msg_to_step_id = {}  # index message → step id
    for i, m in enumerate(sc.get("messages", [])):
        step_id = f"s{i+1}"
        msg_to_step_id[i] = step_id
        step = {
            "id": step_id,
            "actor": m["from"],
            "text": [
                m.get("label_ja") or m.get("label_vi", ""),
                m.get("label_vi", ""),
            ],
            # Fallback: nhiều scenario step là UX thật của người dùng (vd "khách
            # tới cổng") không có file code. Dùng scenarios.json làm ref.
            "ref": m.get("ref") or "scenarios.json",
        }
        # Khi from == to: thêm data note
        if m["from"] == m["to"]:
            step["data"] = [f"内部処理 → {m['to']}", f"Xử lý nội bộ → {m['to']}"]
        steps.append(step)

    # Exceptions: map at_message → step id
    exceptions = []
    for i, e in enumerate(sc.get("exceptions", [])):
        at_msg = e.get("at_message", 0)
        at_step = msg_to_step_id.get(at_msg, f"s{at_msg+1}")
        trigger_vi = e.get("trigger_vi", "Lỗi")
        trigger_ja = e.get("trigger_ja", trigger_vi)
        handler_vi = e.get("handler_vi", "Hệ thống xử lý lỗi")
        exceptions.append({
            "id": f"e{i+1}",
            "at": at_step,
            "kind": e.get("kind", "error"),
            "trigger": [trigger_ja, trigger_vi],
            "trigger_actor": "system",
            "steps": [{"actor": "system", "text": [handler_vi, handler_vi]}],
            "result": "end",
            "result_text": ["処理終了", "Kết thúc xử lý"],
            "ref": e.get("ref") or "scenarios.json",
        })

    return {
        "id": sc["id"].lower().replace("sc-", "").strip("-"),
        "title": [sc.get("title_ja", sc["title_vi"]), sc["title_vi"]],
        "goal": [
            sc.get("title_ja", "") + " (end-to-end)",
            sc["title_vi"] + " — luồng end-to-end multi-actor",
        ],
        "source": f"scenarios.json ({sc['id']}, {len(steps)} steps, {len(exceptions)} exc)",
        "actors": actors,
        "main": {"steps": steps},
        "exceptions": exceptions,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios_json")
    ap.add_argument("--out", required=True, help="Thư mục _internal/flows/")
    a = ap.parse_args()

    data = json.loads(Path(a.scenarios_json).read_text(encoding="utf-8"))
    actors_dict = {a_["id"]: a_ for a_ in data["actors"]}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    written = 0
    for sc in data["scenarios"]:
        flow = convert_scenario(sc, actors_dict)
        out_file = out / f"{flow['id']}.json"
        out_file.write_text(json.dumps(flow, ensure_ascii=False, indent=2))
        written += 1

    print(json.dumps({
        "flows_written": written,
        "out": str(out),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main() or 0)
