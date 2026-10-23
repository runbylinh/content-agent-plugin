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



# ---------------------------------------------------------------- trường bổ sung (Sprint 02)
# Cột tuỳ chọn: file Sheets có cột này thì ghi vào cột; chưa có thì ghi thành thẻ "[Khoá: giá trị]" trong cột Ghi chú
# (không tự thêm cột, không đổi cấu trúc file người dùng).
META_COLS = {
    "Calendar": {"Chuỗi / Series": "Chuỗi", "Thứ tự trong chuỗi": "Thứ tự", "Ưu tiên": "Ưu tiên",
                 "Loại chuyển đổi": "Chuyển đổi", "Loại viết": "Loại viết",
                 "Tuyến Content": "Tuyến", "Việc Content cần làm": "Việc", "Loại phân phối": "Phân phối", "Nguồn Content": "Nguồn",
                 "Giờ đăng dự kiến": "Giờ", "Múi giờ": "Múi giờ", "Căn cứ giờ đăng": "Căn cứ giờ", "Phiên bản Strategy": "Strategy v"},
    "Research": {"Loại cơ hội": "Loại", "Nhiệm vụ Content": "Nhiệm vụ", "Hướng Content": "Hướng", "Lý do ưu tiên": "Lý do ưu tiên"},
    "Production": {"Phiên bản": "Phiên bản"},
}
NOTE_COL = {"Calendar": "Ghi chú", "Production": "Ghi chú", "Research": "Ghi chú / giới hạn"}
# Ô tuỳ chọn của 02 Strategy: file chưa có nhãn này → ghi thành khối "[Hành trình] …" trong ô dự phòng.
FORM_OPTIONAL = {"Hành trình khách hàng & điểm nghẽn": ("Vấn đề / Insight trọng tâm", "[Hành trình]")}
# Tên gọi khác người dùng/agent hay dùng → giá trị chuẩn trong schema (rồi mới ánh xạ sang giá trị thật của file qua map-value).
VALUE_ALIASES = {"Giai đoạn phễu": {"Giữ chân / Tái mua": "Sau mua", "Giữ chân/Tái mua": "Sau mua", "Giữ chân": "Sau mua",
                                     "Tái mua": "Sau mua", "Nhận biết": "Biết", "Awareness": "Biết", "Consideration": "Cân nhắc",
                                     "Conversion": "Chuyển đổi", "Retention": "Sau mua"}}


def tag_get(note, key):
    m = re.search(r"\[" + re.escape(key) + r":\s*([^\]]*)\]", note or "")
    return m.group(1).strip() if m else ""


def tag_set(note, key, value):
    note = re.sub(r"\s*\[" + re.escape(key) + r":\s*[^\]]*\]", "", note or "").strip()
    return (f"[{key}: {value}] " + note).strip() if value else note


def tags_of(note):
    return re.findall(r"\[([^\]:]+):\s*([^\]]*)\]", note or "")


# Phiên bản bản viết: "V2 · Đang chỉnh sửa · đã duyệt V1"
VER_STATES = ("Bản nháp", "Đang chỉnh sửa", "Chờ duyệt", "Đã duyệt", "Đã bàn giao sản xuất")


def ver_parse(s):
    m = re.match(r"\s*V(\d+)\s*(?:·\s*([^·]+?))?\s*(?:·\s*đã duyệt V(\d+))?\s*$", s or "")
    if not m:
        return None
    n = int(m.group(1))
    st = (m.group(2) or "").strip()
    ap = int(m.group(3)) if m.group(3) else (n if st in ("Đã duyệt", "Đã bàn giao sản xuất") else 0)
    return n, st, ap


def ver_fmt(n, st, ap=0):
    s = f"V{n} · {st}"
    return s + (f" · đã duyệt V{ap}" if ap and ap != n else "")


# Tách bản viết theo nhãn phần: "HOOK:", "CAPTION:", "[Cảnh 2]", "[Trang 3]", "[Chương 1]"…
SECTION_RX = re.compile(r"^\s*(\[[^\]\n]{1,40}\]|[A-ZĐÀ-Ỹ][A-ZĐÀ-Ỹ0-9 /&()–-]{1,40}:)", re.M)


def split_sections(text):
    text = text or ""
    marks = [(m.start(), m.group(1).strip()) for m in SECTION_RX.finditer(text)]
    out = []
    if not marks or marks[0][0] > 0:
        head = text[:marks[0][0]] if marks else text
        if head.strip():
            out.append(("(mở đầu)", head.strip()))
    for i, (pos, label) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        body = text[pos:end].strip()
        out.append((label.rstrip(":").strip(), body))
    return out


def norm_label(s):
    return re.sub(r"\s+", " ", s.strip().strip("[]").rstrip(":")).lower()
