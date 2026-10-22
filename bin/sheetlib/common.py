"""Phần dùng chung: schema, lỗi, workspace, ngày giờ, quy tắc chặn ghi."""
import json
import os
import re
from datetime import date, datetime
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent.parent
SCHEMA = json.loads((PLUGIN_ROOT / "references" / "schema.json").read_text(encoding="utf-8"))
TABS = SCHEMA["tabs"]
GATES = SCHEMA["gates"]
GUARD = SCHEMA["guarded"]
CONFIG_NAME = "content-studio.json"
TEXT_FORMATS = ("Bài chữ", "Email", "Bài blog")
WRITABLE_CT = ("Đã lên lịch", "Đang viết", "Cần sửa chữ")
REOPENABLE_CT = ("Đã duyệt chữ", "Chờ sản xuất", "Đang sản xuất", "QA", "Chờ duyệt cuối", "Chờ đăng")

ID_PATTERNS = [
    (r"RB-\d{4}-\d+", "Brief"),
    (r"RS-(?:\d{4}-)?\d+", "Research"),
    (r"ST-\d{4}", "Strategy"),
    (r"CT-(?:\d{4}-)?\d{3}(?:-[A-Z]{2,3})?", "Calendar"),
    (r"TASK-(?:\d{4}-)?\d+", "Production"),
    (r"DIS-(?:\d{4}-)?\d+", "Distribution"),
    (r"PER-(?:\d{4}-)?\d+", "Performance"),
    (r"LOG-\d+", "Log"),
]
ID_FIND = re.compile("(" + "|".join(p for p, _ in ID_PATTERNS) + ")")


class SheetError(Exception):
    code = 1
    label = "LỖI"


class Blocked(SheetError):
    code = 2
    label = "CHẶN"


def today():
    return date.today().isoformat()


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def yymm():
    return date.today().strftime("%y%m")


def tab_of(rid):
    for pat, tab in ID_PATTERNS:
        if re.fullmatch(pat, rid or ""):
            return tab
    raise SheetError(f"Không nhận ra loại ID: '{rid}'")


def guard_violations(changes):
    """Cột/giá trị chỉ được ghi qua lệnh duyệt (tên cột chuẩn)."""
    bad = []
    for c, v in changes.items():
        if c in GUARD["columns"]:
            bad.append(c)
        elif v in GUARD["values"].get(c, []):
            bad.append(f"{c} = {v}")
    return bad


ROOT_CT = re.compile(r"CT-(?:\d{4}-)?\d{3}")


def norm_link(url):
    """So khớp nguồn trùng: bỏ http(s), www, tham số theo dõi, dấu / cuối, viết thường."""
    u = (url or "").strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^(www|m|vt|vm)\.", "", u)
    u = u.split("#")[0]
    u = re.sub(r"[?&](is_from_webapp|sender_device|utm_[a-z]+|_r|_t|t|igsh|si|fbclid|mibextid)=[^&]*", "", u)
    return u.rstrip("/?&")


def sheet_id_from_url(url):
    m = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]{20,})", url or "")
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{20,}", url or ""):
        return url
    raise SheetError("Link Google Sheets không đúng dạng https://docs.google.com/spreadsheets/d/<ID>/…")


# ---------------------------------------------------------------- workspace

def find_workspace(explicit=None):
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if (p / CONFIG_NAME).exists():
            return p
        raise SheetError(f"Không thấy {CONFIG_NAME} trong {p}")
    env = os.environ.get("CONTENT_STUDIO")
    if env and (Path(env).expanduser() / CONFIG_NAME).exists():
        return Path(env).expanduser().resolve()
    cur = Path.cwd().resolve()
    for p in [cur] + list(cur.parents):
        if (p / CONFIG_NAME).exists():
            return p
    raise SheetError("Chưa ở trong workspace nào (không thấy content-studio.json). "
                     "Chạy /content-agent:setup để tạo, hoặc cd vào thư mục workspace của brand.")


def load_config(ws):
    return json.loads((ws / CONFIG_NAME).read_text(encoding="utf-8"))


def save_config(ws, cfg):
    (ws / CONFIG_NAME).write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

