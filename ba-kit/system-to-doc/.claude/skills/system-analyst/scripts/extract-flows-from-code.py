#!/usr/bin/env python3
"""Extract use-case flow JSON files từ source code Next.js (pages router).

Usage:
    python3 extract-flows-from-code.py <repo-path> \
        --fe-api-calls <recon>/fe-api-calls.csv \
        --api-seed <recon>/api-seed.csv \
        --fe-routes <recon>/fe-routes.json \
        --out <_internal>/flows

Output: nhiều flow.json theo schema HongDT (flow-file skill):
    _internal/flows/<usecase-id>.json

Nguyên tắc (feedback 17/12/2026):
- Mỗi "business flow" = 1 use-case có ít nhất 1 FE route trigger + chain API handler.
- Steps lấy từ: route → component handler → API chain → DB call → response.
- Exceptions lấy từ: `throw new Error`, `res.status(4xx|5xx)`, yup `.required()`/`.min()`,
  middleware auth check, prisma unique constraint, etc.
- Mỗi step/exception phải có `ref` trỏ về code (file:line).

Heuristic (không dùng AST, dùng regex — đủ cho 80% handler Next.js):
- Handler default export → body text → trích chain
- Prisma call: `prisma.X.create/update/delete/findMany/findUnique`
- Validation: `yup.object(...)`, `req.body`, `schema.validate(...)`
- Errors: `throw new Error("...")`, `return res.status(4xx).json({...})`
- Response: `res.status(2xx).json(...)` → data state change
"""
import argparse, csv, json, re, sys
from collections import defaultdict
from pathlib import Path

# ---------- Patterns ----------
P_HANDLER_DEFAULT = re.compile(
    r"export\s+default\s+(?:async\s+)?(?:function\s+)?(\w+)?\s*(?:=\s*)?\(?\s*(?:async\s*)?\(",
    re.M)
P_THROW = re.compile(r'throw\s+new\s+(?:\w+)Error\s*\(\s*(["\'`])([^"\'`\n]{3,120})\1')
P_RES_ERR = re.compile(
    r'res\.status\s*\(\s*(4\d{2}|5\d{2})\s*\)\.(?:json|send)\s*\(\s*\{([^}]{0,200})\}', re.S)
P_RES_OK = re.compile(r'res\.status\s*\(\s*(2\d{2})\s*\)')
P_PRISMA = re.compile(
    r'(?:await\s+)?(?:db\.|prisma\.)(\w+)\.(create|update|delete|updateMany|deleteMany|'
    r'findMany|findUnique|findFirst|upsert|count|aggregate)\s*\(', re.M)
P_YUP = re.compile(r'(\w+)\s*:\s*yup\.\w+\(\)[^,\n]*', re.M)
P_YUP_REQUIRED = re.compile(r'(\w+)[^:,\n]*:\s*yup\.\w+\(\)(?:[^,\n]*)?\.required')
P_SET_ERROR = re.compile(r"setError\s*\(\s*['\"]([^'\"]+)['\"]")
P_AUTH_CHECK = re.compile(r"(?:verifyAuth|checkAuth|requireAuth|withAuth|checkPOSAuth|getSession|unstable_getServerSession)")
P_METHOD_CHECK = re.compile(r"req\.method\s*(?:==|===|!==?)\s*['\"](GET|POST|PUT|DELETE|PATCH)['\"]")

# ---------- Module → nghiệp vụ mapping ----------
MODULE_TO_BIZ = {
    "admin/tenants": ("B", "Quản lý cơ sở", "Quản trị cơ sở"),
    "admin/facilities": ("B", "Quản lý cơ sở", "Quản trị cơ sở"),
    "admin/tickets": ("C", "Quản lý loại vé và lịch bán", "Quản trị cơ sở"),
    "admin/ticket-booking-schedules": ("C", "Quản lý loại vé và lịch bán", "Quản trị cơ sở"),
    "admin/bookings": ("D", "Soát vé tại cơ sở", "Nhân viên quầy"),
    "admin/booking-queue": ("D", "Soát vé tại cơ sở", "Nhân viên quầy"),
    "admin/partial-checkouts": ("D", "Check-out một phần", "Nhân viên quầy"),
    "admin/users": ("G", "Quản lý nhân sự", "Quản trị trung tâm"),
    "admin/staffs": ("G", "Quản lý nhân sự", "Quản trị trung tâm"),
    "admin/activity-logs": ("G", "Quản lý nhân sự", "Quản trị trung tâm"),
    "admin/news": ("H", "Thông báo và nội dung", "Quản trị trung tâm"),
    "admin/coupons": ("H", "Phát mã giảm giá", "Quản trị trung tâm"),
    "admin/discounts": ("H", "Phát mã giảm giá", "Quản trị trung tâm"),
    "admin/app-settings": ("G", "Cấu hình hệ thống", "Quản trị trung tâm"),
    "admin/email-settings": ("G", "Cấu hình hệ thống", "Quản trị trung tâm"),
    "admin/gmo": ("G", "Cấu hình hệ thống", "Quản trị trung tâm"),
    "auth": ("E", "Đăng ký và đăng nhập", "Khách đi tham quan"),
    "bookings": ("A", "Đặt vé tham quan cơ sở", "Khách đi tham quan"),
    "user/bookings": ("A", "Đặt vé tham quan cơ sở", "Khách đi tham quan"),
    "user/tickets": ("A", "Đặt vé tham quan cơ sở", "Khách đi tham quan"),
    "user/tenants": ("A", "Đặt vé tham quan cơ sở", "Khách đi tham quan"),
    "user/my-page": ("F", "Quản lý thông tin cá nhân", "Khách đi tham quan"),
    "user/favorites": ("F", "Quản lý thông tin cá nhân", "Khách đi tham quan"),
    "gmo": ("A", "Thanh toán GMO", "Dịch vụ ngoài"),
}

ACTOR_IDS = {
    "Khách đi tham quan": "guest",
    "Nhân viên quầy": "staff",
    "Quản trị cơ sở": "tenant",
    "Quản trị trung tâm": "center",
    "Dịch vụ ngoài": "external",
    "Hệ thống": "system",
}
ACTOR_NAMES = {
    "guest": ["観光客", "Khách đi tham quan"],
    "staff": ["受付スタッフ", "Nhân viên quầy"],
    "tenant": ["施設管理者", "Quản trị cơ sở"],
    "center": ["中央管理者", "Quản trị trung tâm"],
    "external": ["外部サービス", "Dịch vụ ngoài"],
    "system": ["システム", "Hệ thống"],
}

PRISMA_TO_VERB = {
    "create": ("追加", "Tạo mới"), "update": ("更新", "Cập nhật"),
    "updateMany": ("一括更新", "Cập nhật hàng loạt"),
    "delete": ("削除", "Xóa"), "deleteMany": ("一括削除", "Xóa hàng loạt"),
    "findMany": ("一覧取得", "Lấy danh sách"), "findUnique": ("詳細取得", "Lấy chi tiết"),
    "findFirst": ("検索", "Tìm bản ghi"),
    "upsert": ("追加または更新", "Thêm hoặc cập nhật"),
    "count": ("件数集計", "Đếm số lượng"),
    "aggregate": ("集計", "Tổng hợp"),
}

EXC_KIND_MAP = {
    400: "error", 401: "permission", 403: "permission", 404: "data",
    409: "duplicate", 422: "data", 429: "timeout", 500: "external", 503: "external",
}

# ---------- Helpers ----------
def read_text_safe(p):
    try:
        return p.read_text(encoding="utf-8")
    except Exception:
        return ""

def line_of(src, idx):
    return src.count("\n", 0, idx) + 1

def classify_module(api_path):
    """`/api/admin/tenants/[code]` → `admin/tenants`."""
    parts = api_path.strip("/").split("/")
    if parts[0] != "api":
        return None
    seg = []
    for p in parts[1:]:
        if p.startswith("["):
            break
        seg.append(p)
    if len(seg) >= 2:
        return "/".join(seg[:2])
    return seg[0] if seg else None

def table_name(prisma_model):
    # camelCase → snake (rough)
    return re.sub(r"(?<!^)(?=[A-Z])", "_", prisma_model).lower()

# Feedback 18/12/2026: entity VI/JA cho các module phổ biến.
ENTITY_LABELS = {
    "tenants": ("施設", "cơ sở"), "facilities": ("施設", "cơ sở"),
    "tickets": ("チケット", "vé"), "ticket-booking-schedules": ("販売スケジュール", "lịch bán vé"),
    "bookings": ("予約", "đơn đặt vé"), "booking-queue": ("チェックイン待ち", "hàng đợi check-in"),
    "partial-checkouts": ("一時退出", "check-out tạm"),
    "users": ("ユーザー", "người dùng"), "staffs": ("スタッフ", "nhân viên"),
    "activity-logs": ("操作履歴", "lịch sử thao tác"),
    "news": ("お知らせ", "tin tức"), "coupons": ("クーポン", "mã giảm giá"),
    "discounts": ("割引", "khuyến mãi"),
    "app-settings": ("アプリ設定", "cấu hình chung"),
    "email-settings": ("メール設定", "cấu hình email"),
    "gmo": ("GMO決済", "thanh toán GMO"),
    "auth": ("認証", "đăng nhập"),
    "my-page": ("マイページ", "trang cá nhân"),
    "favorites": ("お気に入り", "cơ sở yêu thích"),
    "disclaimers": ("免責事項", "điều khoản"),
}

def entity_from_path(api_path):
    """`/api/admin/tenants/[code]` → ('施設', 'cơ sở'). None nếu không mapped."""
    parts = [p for p in api_path.strip("/").split("/") if p and not p.startswith("[")]
    for p in reversed(parts):
        if p in ENTITY_LABELS:
            return ENTITY_LABELS[p]
    return None

# Verb group dùng để dedup: chỉ cần 1 step / verb group
VERB_GROUP = {
    "list": "list", "find-many": "list", "count": "list",
    "detail": "detail", "get": "detail",
    "create": "write", "new": "write", "upsert": "write",
    "update": "write", "edit": "write", "patch": "write",
    "delete": "write", "remove": "write",
}

def op_to_verb_group(method, api_path, prisma_op):
    """Trả về 1 trong: 'list' / 'detail' / 'write' / 'action'."""
    path = api_path.lower()
    if method in ("DELETE",): return "delete"
    if method in ("POST", "PUT", "PATCH"):
        if any(k in path for k in ("/create", "/new", "-new")): return "create"
        if any(k in path for k in ("/update", "/edit", "/change", "-update")): return "update"
        if any(k in path for k in ("/delete", "/remove")): return "delete"
        return "update" if method in ("PUT", "PATCH") else "create"
    # GET / ANY
    if prisma_op in ("findUnique", "findFirst") or "[" in api_path.split("?")[0]:
        return "detail"
    if prisma_op in ("findMany", "count", "aggregate"):
        return "list"
    return "action"

# Verb → text VI/JA
VERB_TEXT = {
    "list":    ("{e_ja}一覧を表示",            "Xem danh sách {e_vi}"),
    "detail":  ("{e_ja}の詳細を開く",          "Xem chi tiết {e_vi}"),
    "create":  ("{e_ja}を新規作成",            "Tạo {e_vi} mới"),
    "update":  ("{e_ja}の情報を更新",          "Cập nhật thông tin {e_vi}"),
    "delete":  ("{e_ja}を削除",                "Xoá {e_vi}"),
    "action":  ("{e_ja}を処理",                "Thao tác với {e_vi}"),
}

# ---------- Handler analyzer ----------
def analyze_handler(file_path, repo_path):
    """Trích steps + exceptions từ 1 handler file.

    Returns: {
        "method_branches": {"POST": {"validations":[...],"actions":[...],"errors":[...]}},
        "auth_required": bool,
        "prisma_calls": [(model, verb, line)],
        "errors": [(code, msg, line)],
        "throws": [(msg, line)],
    }
    """
    src = read_text_safe(file_path)
    if not src:
        return None
    result = {
        "auth_required": bool(P_AUTH_CHECK.search(src)),
        "prisma_calls": [],
        "errors": [],
        "throws": [],
        "methods": set(),
        "yup_required": [],
    }
    for m in P_PRISMA.finditer(src):
        result["prisma_calls"].append((m.group(1), m.group(2), line_of(src, m.start())))
    for m in P_RES_ERR.finditer(src):
        code = int(m.group(1))
        body = m.group(2)
        msg_m = re.search(r'message\s*:\s*[\'"`]([^\'"`]+)[\'"`]', body) or \
                re.search(r'error\s*:\s*[\'"`]([^\'"`]+)[\'"`]', body)
        msg = msg_m.group(1) if msg_m else "Lỗi " + str(code)
        result["errors"].append((code, msg, line_of(src, m.start())))
    for m in P_THROW.finditer(src):
        result["throws"].append((m.group(2), line_of(src, m.start())))
    for m in P_METHOD_CHECK.finditer(src):
        result["methods"].add(m.group(1))
    for m in P_YUP_REQUIRED.finditer(src):
        result["yup_required"].append(m.group(1))
    return result

# ---------- Build steps from handler + FE call ----------
# Feedback 18/12/2026:
# - DEDUP: nhiều API cùng verb_group chỉ ra 1 step (vd 5 API GET list → 1 "Xem danh sách")
# - MERGE: bỏ "System processes" step rỗng — gộp data state vào step của actor
# - ENTITY: lấy từ API path (tenants/bookings/…) thay vì verb generic "lấy danh sách"
# - CAP: tối đa 5 step / use-case (1 open + 3 verb + 1 close), vượt → ghi ở `data`
# - Exceptions: dedup theo (code, msg[:30]) trên TOÀN use-case
VERB_ORDER = ["list", "detail", "create", "update", "delete", "action"]
VERB_PRIO = {v: i for i, v in enumerate(VERB_ORDER)}


def build_steps_for_usecase(uc, apis_in_module, repo_path, actor_id):
    uc_actor = actor_id
    exceptions = []
    ex_seen = set()  # (code, msg_prefix) dedup
    ex_counter = 0

    def add_exc(code, msg, kind, at_step, ref, trigger_j=None, trigger_v=None):
        nonlocal ex_counter
        key = (code, (msg or "")[:40])
        if key in ex_seen:
            return
        ex_seen.add(key)
        ex_counter += 1
        exceptions.append({
            "id": f"e{ex_counter}",
            "at": at_step,
            "kind": kind,
            "trigger": [trigger_j or f"エラー {code}: {msg}",
                        trigger_v or f"Lỗi {code}: {msg}"],
            "trigger_actor": "system",
            "steps": [{
                "actor": "system",
                "text": [f"エラー {code} を返す", f"Trả về lỗi {code}"],
            }],
            "result": "end",
            "result_text": ["処理失敗、データ変更なし",
                            "Thao tác thất bại, không thay đổi dữ liệu"],
            "ref": ref,
        })

    # Group APIs by verb_group → giữ 1 API đại diện / group (ưu tiên handler có prisma + exceptions)
    groups = {}  # verb_group → {apis, entity, handler_infos}
    auth_required_any = False
    for api in apis_in_module:
        handler_loc = api.get("Handler", "")
        m = re.match(r"REPO-\d+:(.+?)#L(\d+)", handler_loc)
        if not m:
            continue
        rel_path, start_line = m.group(1), m.group(2)
        handler_file = repo_path / rel_path
        if not handler_file.is_file():
            continue
        info = analyze_handler(handler_file, repo_path)
        if not info:
            continue
        if info["auth_required"]:
            auth_required_any = True

        method = api.get("Method", "ANY")
        api_path = api.get("Path / Schedule", "")
        prisma_op = info["prisma_calls"][0][1] if info["prisma_calls"] else None
        vg = op_to_verb_group(method, api_path, prisma_op)
        ent = entity_from_path(api_path) or (
            ENTITY_LABELS.get(uc["module_key"].split("/")[-1])
            if "module_key" in uc else None
        )
        if ent is None:
            # Fallback: dùng title của use-case
            ent = (uc["title"], uc["title"].lower())

        groups.setdefault(vg, {
            "apis": [], "ent": ent, "ref": f"{rel_path}#L{start_line}",
            "prisma": info["prisma_calls"], "errors": info["errors"],
            "throws": info["throws"],
        })["apis"].append(api)

    # Build steps: 1 open + 1 per verb group + 1 close, max 5
    steps = [{
        "id": "s1", "actor": uc_actor,
        "text": [f"「{uc['title']}」画面を開く", f"Mở màn hình 「{uc['title']}」"],
        "data": None,
        "ref": "fe-routes.json",
    }]

    # Sort verb groups by priority
    sorted_groups = sorted(groups.items(), key=lambda kv: VERB_PRIO.get(kv[0], 99))
    MAX_VERB_STEPS = 3  # tối đa 3 step verb → cộng open/close = 5 step total

    for vg, g in sorted_groups[:MAX_VERB_STEPS]:
        ent_j, ent_v = g["ent"]
        tpl_j, tpl_v = VERB_TEXT.get(vg, VERB_TEXT["action"])
        text_j = tpl_j.format(e_ja=ent_j)
        text_v = tpl_v.format(e_vi=ent_v)

        # Data state nếu có prisma op
        data = None
        if g["prisma"]:
            model, op, _ = g["prisma"][0]
            if vg in ("create", "update", "delete"):
                verb_vi = PRISMA_TO_VERB.get(op, ("", ""))[1].lower()
                data = [f"状態: {table_name(model)} {op}",
                        f"Trạng thái: bảng `{table_name(model)}` {verb_vi}"]

        # N API count note nếu gộp nhiều
        n_apis = len(g["apis"])
        if n_apis > 1:
            note_v = f" ({n_apis} API cùng loại)"
            note_j = f" ({n_apis} 件のAPI)"
            text_v += note_v; text_j += note_j

        step_id = f"s{len(steps) + 1}"
        steps.append({
            "id": step_id, "actor": uc_actor,
            "text": [text_j, text_v],
            "data": data,
            "ref": g["ref"],
        })

        # Exceptions từ group (dedup)
        for code, msg, line in g["errors"][:3]:
            kind = EXC_KIND_MAP.get(code, "error")
            add_exc(code, msg, kind, step_id, g["ref"].split("#")[0] + f"#L{line}")
        for msg, line in g["throws"][:2]:
            add_exc(500, msg[:60], "external", step_id,
                    g["ref"].split("#")[0] + f"#L{line}",
                    trigger_j=f"例外: {msg[:50]}",
                    trigger_v=f"Ngoại lệ: {msg[:50]}")

    # Nếu còn verb group bị cắt, ghi ở step cuối
    skipped = sorted_groups[MAX_VERB_STEPS:]
    close_text_v = "Hoàn tất"
    close_text_j = "完了"
    if skipped:
        verb_summary = ", ".join(f"{len(g['apis'])} {vg}" for vg, g in skipped)
        close_text_v = f"Hoàn tất ({len(skipped)} nhóm thao tác khác được gom)"
        close_text_j = f"完了（他 {len(skipped)} 操作グループ）"

    steps.append({
        "id": f"s{len(steps) + 1}", "actor": uc_actor,
        "text": [close_text_j, close_text_v],
        "data": None,
        "ref": "fe-routes.json",
    })

    # Auth exception (toàn use-case, tại s1)
    if auth_required_any:
        add_exc(401, "Chưa đăng nhập hoặc không có quyền", "permission",
                "s1", "auth middleware",
                trigger_j="未ログインまたは権限なし",
                trigger_v="Chưa đăng nhập hoặc không có quyền")

    return steps, exceptions

# ---------- Main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--fe-api-calls")
    ap.add_argument("--api-seed", required=True)
    ap.add_argument("--fe-routes")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    repo = Path(a.repo).resolve()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    with open(a.api_seed, encoding="utf-8") as f:
        apis = list(csv.DictReader(f))

    # Group APIs by module → use-case
    by_biz = defaultdict(list)  # biz_id → [api...]
    for api in apis:
        mod = classify_module(api.get("Path / Schedule", ""))
        if mod is None:
            continue
        biz = MODULE_TO_BIZ.get(mod)
        if biz is None:
            # Try shorter module
            top = mod.split("/")[0]
            biz = MODULE_TO_BIZ.get(top)
        if biz is None:
            continue
        by_biz[biz].append(api)

    written = 0
    index_rows = []
    for biz, biz_apis in sorted(by_biz.items()):
        biz_id, biz_title, actor_name = biz
        if len(biz_apis) < 1:
            continue
        actor_id = ACTOR_IDS[actor_name]

        # Pick actors used
        used_actors = {actor_id, "system"}
        # Add external if GMO module in this biz
        if any("gmo" in (api.get("Path / Schedule", "") or "").lower() for api in biz_apis):
            used_actors.add("external")

        # Build use-case id
        uc_slug = re.sub(r"[^a-z0-9]+", "-", biz_title.lower()
                         .replace("á","a").replace("à","a").replace("ả","a").replace("ã","a").replace("ạ","a")
                         .replace("â","a").replace("ă","a").replace("đ","d").replace("é","e").replace("ê","e")
                         .replace("ệ","e").replace("ế","e").replace("ề","e").replace("ể","e")
                         .replace("í","i").replace("ị","i").replace("ì","i")
                         .replace("ô","o").replace("ơ","o").replace("ó","o").replace("ò","o").replace("ọ","o").replace("ồ","o").replace("ộ","o")
                         .replace("ú","u").replace("ù","u").replace("ụ","u").replace("ư","u").replace("ứ","u").replace("ử","u")
                         .replace("ý","y").replace("ỳ","y"))
        uc_slug = re.sub(r"-+", "-", uc_slug).strip("-")[:40]
        uc_id = f"{biz_id.lower()}-{uc_slug}"

        # module_key (dùng fallback cho entity) — lấy module phổ biến nhất trong group
        from collections import Counter
        mods = [classify_module(api.get("Path / Schedule", "")) for api in biz_apis]
        module_key = Counter([m for m in mods if m]).most_common(1)[0][0] if mods else ""
        uc = {"title": biz_title, "actor": actor_name, "module_key": module_key}
        steps, exceptions = build_steps_for_usecase(uc, biz_apis, repo, actor_id)

        if len(steps) < 2:
            continue

        flow = {
            "id": uc_id,
            "title": [biz_title, biz_title],
            "goal": [f"{biz_title} (code-derived)",
                     f"{biz_title} — trích từ handler code"],
            "source": f"source code REPO-01 ({len(biz_apis)} API)",
            "actors": [{"id": aid, "name": ACTOR_NAMES[aid]}
                       for aid in ["guest", "staff", "tenant", "center", "external", "system"]
                       if aid in used_actors],
            "main": {"steps": steps},
            "exceptions": exceptions,
        }
        (out / f"{uc_id}.json").write_text(
            json.dumps(flow, ensure_ascii=False, indent=2), encoding="utf-8")
        written += 1
        index_rows.append({"id": uc_id, "title": biz_title, "actor": actor_name,
                           "n_steps": len(steps), "n_exceptions": len(exceptions),
                           "n_apis": len(biz_apis)})

    print(json.dumps({
        "flows_written": written,
        "out": str(out),
        "index": index_rows,
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    sys.exit(main() or 0)
