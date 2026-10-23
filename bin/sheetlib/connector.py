"""Chế độ kết nối Google Sheets của Claude (không cần Apps Script).

Python không gọi được kết nối của Claude, nên làm theo 3 nhịp:
  1. `sheet pull-plan [Tab…]` → Claude đọc các vùng đó bằng kết nối Google Sheets (get_values) → lưu kết quả vào một file JSON
     → `sheet pull --file <file>`: lưu bản đọc vào bộ nhớ đệm trên máy (data/<kỳ>/), đúng định dạng kho local.
  2. Mọi lệnh `sheet` chạy trên bản đệm, vẫn đủ luật: cột đúng tên, không ghi ô công thức, đúng chuyển trạng thái, điểm duyệt.
     Mỗi thay đổi được ghi thành danh sách ô cần ghi (data/<kỳ>/_pending.json); nhiều lệnh dồn chung một hàng chờ.
  3. `sheet push` → chia hàng chờ thành các ĐỢT nhỏ (≤15 yêu cầu, ~8KB — chép nguyên văn được), in đợt đầu chưa ghi
     → Claude gửi bằng kết nối → `sheet push --xong --dot N` (chỉ xoá khỏi hàng chờ các ô của đợt đó) → `sheet push` lấy đợt tiếp.
     Còn hàng chờ thì không cho đọc lại, trừ `sheet pull --gop`: ô người dùng đã đổi trên Sheets kể từ lần đọc trước thì GIỮ giá trị
     trên Sheets và bỏ thay đổi chờ ghi của ô đó (hàng chờ nhớ giá trị gốc từng ô). Ô duyệt có giá trị cũ → đợt ghi kèm `kiem_tra_truoc`.
"""
import json
import re

from .backends import LocalBackend
from .common import GUARD, SCHEMA, TABS, Blocked, SheetError

READ_COLS = "A1:BZ2000"
MAX_REQ = 15       # tối đa yêu cầu / lệnh trong một đợt ghi
MAX_CHARS = 8000   # ~8KB một đợt — đủ nhỏ để chép nguyên văn
SEG_CHARS = 3000   # một dải ô liền nhau dài hơn mức này thì tách từng ô
GUARD_COLS = set(GUARD["columns"]) | set(GUARD["values"])  # ô duyệt: người dùng chọn trên Sheets, agent không được ghi đè

NUM_RE = re.compile(r"(-?)(\d+)(?:([.,])(\d+))?(%?)")


def as_number(v):
    """'0.2', '0,15', '-3', '1.5', '20%' → số (20% → 0.2). Giữ chữ: số 0 đứng đầu ('0912…', mã), số dài hơn 15 chữ số (ID video),
    '1.000' / '1,000' (dễ là dấu hàng nghìn)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    m = NUM_RE.fullmatch(str(v).strip())
    if not m:
        return None
    sign, whole, sep, frac, pct = m.groups()
    if (len(whole) > 1 and whole.startswith("0")) or len(whole) > 15 or (sep and whole != "0" and len(frac) == 3):
        return None
    n = float(f"{sign}{whole}.{frac}" if sep else f"{sign}{whole}")
    return round(n / 100, 12) if pct else n


def cell_value(v):
    """→ (userEnteredValue, numberFormat hoặc None). Mọi số ghi numberValue để ô công thức (vd Tổng tỷ trọng Pillar) tính được."""
    n = as_number(v)
    if n is None:
        return {"stringValue": str(v)}, None
    sv = str(v).strip()
    if sv.endswith("%"):
        dec = len(re.split(r"[.,]", sv[:-1])[1]) if re.search(r"[.,]", sv) else 0
        return {"numberValue": n}, {"type": "PERCENT", "pattern": "0" + ("." + "0" * dec if dec else "") + "%"}
    return {"numberValue": n}, None


def same_value(a, b):
    a, b = str(a), str(b)
    if a == b:
        return True
    na, nb = as_number(a), as_number(b)
    return na is not None and nb is not None and abs(na - nb) < 1e-9


def a1(cell):
    m = re.match(r"([A-Z]+)(\d+)$", cell)
    c = 0
    for ch in m.group(1):
        c = c * 26 + ord(ch) - 64
    return int(m.group(2)) - 1, c - 1


def col_letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def q(title):
    return "'" + title.replace("'", "''") + "'"


class ConnectorBackend(LocalBackend):
    name = "google"

    def __init__(self, ws, ky, canon, spreadsheet_id, sheet_url=""):
        super().__init__(ws, ky, canon)
        self.sid, self.url = spreadsheet_id, sheet_url
        self.pending_path = self.dir / "_pending.json"
        self._raw = False

    # ------------------------------------------------------------ hàng chờ ghi
    def pending(self):
        if not self.pending_path.exists():
            return []
        return json.loads(self.pending_path.read_text(encoding="utf-8"))

    def _set_pending(self, items):
        self.dir.mkdir(parents=True, exist_ok=True)
        if items:
            self.pending_path.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        elif self.pending_path.exists():
            self.pending_path.unlink()

    def _queue(self, op):
        """Ô đã chờ ghi giữ giá trị gốc (base) của lần đọc Sheets trước — để biết người dùng có đổi ô đó trên Sheets không."""
        items = self.pending()
        if op.get("cells"):
            for it in items:
                if it.get("tab") == op["tab"] and "cells" in it:
                    base = it.setdefault("base", {})
                    for c, v in op["cells"].items():
                        if c not in it["cells"]:
                            base[c] = op.get("base", {}).get(c, "")
                        it["cells"][c] = v
                        if c in base and str(v) == str(base[c]):  # quay về đúng giá trị trên Sheets → không cần ghi
                            del it["cells"][c], base[c]
                    it["guard"] = sorted((set(it.get("guard", [])) | set(op.get("guard", []))) & set(it["cells"]))
                    break
            else:
                items.append(op)
            items = [it for it in items if it.get("add_sheet") or it.get("cells")]
        elif op.get("add_sheet"):
            items.insert(0, op)
        self._set_pending(items)

    # ------------------------------------------------------------ đọc bản đệm
    def _load(self, title):
        p = self._path(title)
        if not p.exists():
            raise SheetError(f"Chưa đọc tab '{title}' từ Google Sheets (kỳ {self.ky}). Chạy `sheet pull-plan`, đọc các vùng đó bằng "
                             f"kết nối Google Sheets, rồi `sheet pull --file <file>`.")
        return json.loads(p.read_text(encoding="utf-8"))

    def list_sheets(self):
        meta = self.dir / "_meta.json"
        if meta.exists():
            m = json.loads(meta.read_text(encoding="utf-8"))
            return [{"title": t, "hidden": t in m.get("hidden", [])} for t in m.get("titles", [])]
        return super().list_sheets()

    def ping(self):
        n = len(self.pending())
        return {"ok": True, "backend": "google", "sheet": self.url or self.sid, "where": str(self.dir),
                "cho_ghi": n, "ghi_chu": "Đọc ghi qua kết nối Google Sheets của Claude (pull → lệnh → push)."}

    # ------------------------------------------------------------ ghi: so bản cũ/mới → danh sách ô
    def _save(self, title, data):
        old = None
        p = self._path(title)
        if p.exists() and not self._raw:
            old = json.loads(p.read_text(encoding="utf-8"))
        if not self._raw:
            if data.get("kind") == "table":
                rn = data.setdefault("row_numbers", [])
                last = max(rn + [data.get("header_row", 1)])
                while len(rn) < len(data["rows"]):
                    last += 1
                    rn.append(last)
            cells, base, names = self._diff(old, data)
            if cells:
                guard = sorted(c for c in cells if self.canon(title, names[c]) in GUARD_COLS)
                self._queue({"tab": title, "cells": cells, "base": base, "guard": guard})
        super()._save(title, data)

    def _diff(self, old, new):
        """→ (ô cần ghi {A1: giá trị mới}, giá trị cũ của các ô đó, tên cột/nhãn của từng ô)."""
        cells, base, names = {}, {}, {}

        def put(cell, v, ov, name):
            cells[cell], base[cell], names[cell] = v, ov, name
        if new.get("kind") == "table":
            letters = new.get("col_letters") or [col_letter(i) for i in range(len(new["headers"]))]
            orows = (old or {}).get("rows", [])
            if old is None:  # tab mới: ghi dòng tiêu đề
                for h, L in zip(new["headers"], letters):
                    put(f"{L}{new.get('header_row', 1)}", h, "", h)
            for i, r in enumerate(new["rows"]):
                o = orows[i] if i < len(orows) else {}
                rn = new["row_numbers"][i]
                for h, L in zip(new["headers"], letters):
                    if h in new.get("formula_cols", []):
                        continue
                    v, ov = r.get(h, ""), o.get(h, "")
                    if str(v) != str(ov):
                        put(f"{L}{rn}", v, ov, h)
        elif new.get("kind") == "form":
            fc = new.get("field_cells", {})
            of = (old or {}).get("fields", {})
            for k, v in new["fields"].items():
                if k in fc and str(v) != str(of.get(k, "")) and k not in new.get("formula_fields", []):
                    put(fc[k], v, of.get(k, ""), k)
            letters = new.get("table_col_letters") or []
            hr = new.get("table_header_row")
            if hr and letters:
                ot = (old or {}).get("table", [])
                for i in range(max(len(ot), len(new["table"]))):
                    r = new["table"][i] if i < len(new["table"]) else {}
                    o = ot[i] if i < len(ot) else {}
                    for h, L in zip(new["table_headers"], letters):
                        if h in new.get("table_formula_cols", []):
                            continue
                        v, ov = r.get(h, ""), o.get(h, "")
                        if str(v) != str(ov):
                            put(f"{L}{hr + 1 + i}", v, ov, h)
        return cells, base, names

    def _append(self, title, id_col, rows, prefix, width, guarded=True):
        """Như kho local, nhưng chỉ dùng lại dòng trống thật (không ID, mọi ô trống hoặc chỉ là giá trị mặc định của dropdown)."""
        d = self._load(title)
        dd = d.get("dropdowns", {})

        def blank(r):
            return not r.get(id_col) and all((not str(v).strip()) or v in dd.get(h, []) for h, v in r.items())
        busy = [i for i, r in enumerate(d["rows"]) if not blank(r) and not r.get(id_col)]
        for i in busy:  # dòng có chữ nhưng thiếu ID: tạm gắn dấu để kho local không ghi đè
            d["rows"][i][id_col] = f"__giu_{i}"
        super()._save(title, d)
        try:
            return super()._append(title, id_col, rows, prefix, width, guarded)
        finally:
            d2 = json.loads(self._path(title).read_text(encoding="utf-8"))
            for i in busy:
                if d2["rows"][i].get(id_col) == f"__giu_{i}":
                    d2["rows"][i][id_col] = ""
            super()._save(title, d2)

    # ------------------------------------------------------------ các lệnh ghi: chặn khi còn hàng chờ
    def append(self, title, id_col, rows, prefix, width):
        return super().append(title, id_col, rows, prefix, width)

    def update(self, title, id_col, rid, values):
        return super().update(title, id_col, rid, values)

    def form_write(self, title, label_col, value_col, marker, values, table=None):
        return super().form_write(title, label_col, value_col, marker, values, table)

    def approve(self, ops, log_title, log_id_col, log_row):
        return super().approve(ops, log_title, log_id_col, log_row)

    def ensure_hidden(self, specs):
        created = []
        for s in specs:
            if not self._path(s["title"]).exists():
                self._queue({"add_sheet": True, "tab": s["title"], "hidden": True})
                self._save(s["title"], {"kind": "table", "header_row": 1, "headers": s["headers"], "dropdowns": {}, "formula_cols": [],
                                        "rows": [], "row_numbers": [], "hidden": True, "title": s["title"],
                                        "col_letters": [col_letter(i) for i in range(len(s["headers"]))]})
                meta = self.dir / "_meta.json"
                m = json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {"titles": [], "hidden": []}
                m["titles"].append(s["title"])
                m["hidden"].append(s["title"])
                meta.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
                created.append(s["title"])
        return created

    def create_doc(self, name, text):
        p = super().create_doc(name, text)
        return p + " (lưu trên máy — chế độ kết nối Google Sheets không tự tạo Google Doc; dùng kết nối Google Drive nếu có, hoặc giữ bản viết trong ô)"

    def upload(self, path, folder):
        raise SheetError("Chế độ kết nối Google Sheets không tải file lên Drive được. Người dùng tự kéo file vào thư mục Drive rồi gửi link "
                         "(hoặc dùng kết nối Google Drive của Claude nếu có).")

    # ------------------------------------------------------------ lệnh cho Claude
    def _meta(self):
        meta = self.dir / "_meta.json"
        return json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {"titles": [], "hidden": [], "sheet_ids": {}}

    def _units(self):
        """Hàng chờ → các đơn vị ghi theo thứ tự (tạo tab trước). Mỗi đơn vị: (yêu cầu/lệnh, {tab: {ô: giá trị}} nó phủ, tab tạo mới).
        Có sheetId của mọi tab (từ `sheet pull`) → yêu cầu của update_spreadsheet; thiếu → lệnh update_values theo vùng."""
        items = self.pending()
        ids = dict(self._meta().get("sheet_ids", {}))
        batch = all(it["tab"] in ids or any(x.get("add_sheet") and x["tab"] == it["tab"] for x in items)
                    for it in items if it.get("cells"))
        units = []
        for it in items:
            if it.get("add_sheet"):
                props = {"title": it["tab"], "hidden": True}
                if batch:
                    props["sheetId"] = ids.get(it["tab"]) or (abs(hash(it["tab"] + (self.sid or ""))) % 900000000 + 100000000)
                    ids[it["tab"]] = props["sheetId"]
                rq = {"addSheet": {"properties": props}}
                units.append((rq if batch else {"cong_cu": "update_spreadsheet", "requests": [rq], "ghi_chu": f"Tạo tab ẩn {it['tab']}"},
                              {}, it["tab"]))
        for it in items:
            if not it.get("cells"):
                continue
            tab, grid = it["tab"], {}
            for cell, v in it["cells"].items():
                r, c = a1(cell)
                grid.setdefault(r, {})[c] = (cell, v)
            for r in sorted(grid):  # ô liền nhau trên một dòng gộp thành một yêu cầu
                for seg in self._segments(grid[r]):
                    cover = {tab: {grid[r][x][0]: grid[r][x][1] for x in seg}}
                    if batch:
                        vals = [cell_value(grid[r][x][1]) for x in seg]
                        rq = {"updateCells": {"start": {"sheetId": ids[tab], "rowIndex": r, "columnIndex": seg[0]},
                                              "rows": [{"values": [dict({"userEnteredValue": uv}, **({"userEnteredFormat": {"numberFormat": nf}} if nf else {}))
                                                                   for uv, nf in vals]}],
                                              "fields": "userEnteredValue" + (",userEnteredFormat.numberFormat" if vals[0][1] else "")}}
                        units.append((rq, cover, None))
                    else:
                        cells = [grid[r][x][0] for x in seg]
                        rng = f"{q(tab)}!{cells[0]}" + (f":{cells[-1]}" if len(cells) > 1 else "")
                        vals = [grid[r][x][1] for x in seg]
                        vals = [v if str(v).strip().endswith("%") or as_number(v) is None else as_number(v) for v in vals]
                        units.append(({"cong_cu": "update_values", "range": rng, "values": [vals]}, cover, None))
        if batch and units:
            m = self._meta()
            m["sheet_ids"] = ids
            (self.dir / "_meta.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
        return batch, units

    @staticmethod
    def _segments(row):
        """Cột liền nhau → một dải; ô phần trăm (cần định dạng riêng) đứng riêng; dải quá dài thì tách từng ô."""
        out, seg = [], []
        for c in sorted(row):
            pct = cell_value(row[c][1])[1] is not None
            if seg and c == seg[-1] + 1 and not pct and not seg_pct:
                seg.append(c)
            else:
                if seg:
                    out.append(seg)
                seg, seg_pct = [c], pct
        if seg:
            out.append(seg)
        res = []
        for sg in out:
            if len(sg) > 1 and len(json.dumps([row[c][1] for c in sg], ensure_ascii=False)) > SEG_CHARS:
                res.extend([c] for c in sg)
            else:
                res.append(sg)
        return res

    def _build_plan(self):
        batch, units = self._units()
        if not units:
            return None
        guard = {}
        for it in self.pending():
            for c in it.get("guard", []):
                if c in it.get("cells", {}) and str(it.get("base", {}).get(c, "")).strip():
                    guard[(it["tab"], c)] = it["base"][c]
        dots, cur, size = [], [], 0
        for u in units:
            n = len(json.dumps(u[0], ensure_ascii=False))
            if cur and (len(cur) >= MAX_REQ or size + n > MAX_CHARS):
                dots.append(cur)
                cur, size = [], 0
            cur.append(u)
            size += n
        dots.append(cur)
        out = []
        for i, d in enumerate(dots, 1):
            cover, add = {}, [u[2] for u in d if u[2]]
            for u in d:
                for t, cs in u[1].items():
                    cover.setdefault(t, {}).update(cs)
            lenh = ([{"cong_cu": "update_spreadsheet", "requests": [u[0] for u in d],
                      "ghi_chu": f"Đợt {i}/{len(dots)}: {len(d)} thay đổi"}] if batch else [u[0] for u in d])
            check = [{"range": f"{q(t)}!{c}", "phai_la": guard[(t, c)]} for t, cs in cover.items() for c in cs if (t, c) in guard]
            out.append({"lenh": lenh, "cover": cover, "add": add, "kiem_tra_truoc": check})
        return {"dots": out, "xong": []}

    def _plan_path(self):
        return self.dir / "_push_plan.json"

    def _plan_ok(self, plan):
        """Kế hoạch đã in còn đúng hàng chờ: mọi ô của các đợt chưa ghi vẫn chờ đúng giá trị đó, và không có ô chờ nào nằm ngoài kế hoạch."""
        want, adds = {}, set()
        for it in self.pending():
            if it.get("add_sheet"):
                adds.add(it["tab"])
            for c, v in (it.get("cells") or {}).items():
                want[(it["tab"], c)] = str(v)
        got, gadds = {}, set()
        for i, d in enumerate(plan["dots"], 1):
            if i not in plan["xong"]:
                gadds |= set(d["add"])
                for t, cs in d["cover"].items():
                    for c, v in cs.items():
                        got[(t, c)] = str(v)
        return got == want and gadds == adds

    def push_show(self, k=None):
        """In một đợt ghi (mặc định: đợt đầu chưa ghi). Hàng chờ đổi so với kế hoạch đã in → lập lại kế hoạch."""
        pp = self._plan_path()
        plan = json.loads(pp.read_text(encoding="utf-8")) if pp.exists() else None
        if not plan or len(plan["xong"]) >= len(plan["dots"]) or not self._plan_ok(plan):
            plan = self._build_plan()
            if not plan:
                if pp.exists():
                    pp.unlink()
                return None
            pp.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        n = len(plan["dots"])
        left = [i for i in range(1, n + 1) if i not in plan["xong"]]
        if k is None:
            k = left[0]
        if not 1 <= k <= n:
            raise SheetError(f"Không có đợt {k} — hàng chờ đang có {n} đợt.")
        if k in plan["xong"]:
            raise Blocked(f"Đợt {k} đã ghi xong. Còn đợt: {', '.join(map(str, left))}.")
        d = plan["dots"][k - 1]
        return {"dot": k, "so_dot": n, "con_lai": left, "lenh": d["lenh"], "kiem_tra_truoc": d["kiem_tra_truoc"]}

    def push_done(self, k=None):
        """Đánh dấu đã gửi đợt k (không ghi k = mọi đợt còn lại của kế hoạch đã in): chỉ xoá khỏi hàng chờ đúng các ô đợt đó đã ghi."""
        pp = self._plan_path()
        if not pp.exists():
            if self.pending():
                raise Blocked("Chưa in lệnh ghi nào — chạy `sheet push`, gửi đợt đó, rồi mới `sheet push --xong --dot N`. Hàng chờ giữ nguyên.")
            return "Không có gì chờ ghi."
        plan = json.loads(pp.read_text(encoding="utf-8"))
        n = len(plan["dots"])
        todo = [k] if k is not None else [i for i in range(1, n + 1) if i not in plan["xong"]]
        for i in todo:
            if not 1 <= i <= n:
                raise SheetError(f"Không có đợt {i} — kế hoạch ghi có {n} đợt.")
            if i in plan["xong"]:
                raise Blocked(f"Đợt {i} đã đánh dấu ghi xong rồi.")
        items = self.pending()
        for i in todo:
            d = plan["dots"][i - 1]
            for it in items:
                cs = it.get("cells")
                if not cs:
                    continue
                for c, v in d["cover"].get(it["tab"], {}).items():
                    if c in cs and str(cs[c]) == str(v):  # ô đổi tiếp sau khi in đợt → vẫn chờ ghi giá trị mới
                        del cs[c]
                        it.get("base", {}).pop(c, None)
                it["guard"] = [c for c in it.get("guard", []) if c in cs]
            items = [it for it in items if not (it.get("add_sheet") and it["tab"] in d["add"])]
            plan["xong"].append(i)
        items = [it for it in items if it.get("add_sheet") or it.get("cells")]
        self._set_pending(items)
        left = [i for i in range(1, n + 1) if i not in plan["xong"]]
        if left:
            pp.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
            return f"Đã ghi xong đợt {', '.join(map(str, todo))}/{n}. Còn đợt {', '.join(map(str, left))} → `sheet push --dot {left[0]}`."
        pp.unlink()
        rest = sum(len(it.get("cells") or {}) + (1 if it.get("add_sheet") else 0) for it in items)
        return (f"Đã ghi xong đợt {', '.join(map(str, todo))}/{n}." +
                (f" Còn {rest} ô mới đổi sau khi in lệnh — chạy `sheet push` lần nữa." if rest else " Hàng chờ trống."))


# ================================================================ đọc kết quả get_values vào bản đệm

def pull_plan(engine, tabs=None):
    keys = tabs or [t for t in TABS]
    out = []
    for t in keys:
        if t not in TABS:
            raise SheetError(f"Không có tab chuẩn '{t}'. Có: {', '.join(TABS)}")
        out.append({"tab": t, "range": f"{q(engine.title(t))}!{READ_COLS}"})
    return out


def pull(engine, payload, force=False):
    b = engine.b
    if not isinstance(b, ConnectorBackend):
        raise SheetError("`sheet pull` chỉ dùng ở chế độ kết nối Google Sheets (`sheet connect --google`).")
    if b.pending() and not force:
        raise Blocked("Còn thay đổi chưa ghi lên Google Sheets (`sheet push`). Ghi trước, hoặc `sheet pull --file … --gop` để đọc lại mà vẫn "
                      "giữ thay đổi chưa ghi (ô người dùng vừa đổi trên Sheets thì giữ giá trị trên Sheets).")
    values = payload.get("values", payload)
    titles = payload.get("sheets")
    hidden = payload.get("hidden", [])
    done, warn = [], _merge_pending(b, values)
    if titles:  # tab ẩn đã có trên file → không tạo lại
        b._set_pending([it for it in b.pending() if not (it.get("add_sheet") and it["tab"] in titles)])
    b._raw = True
    try:
        for t, spec in TABS.items():
            title = engine.title(t)
            if title not in values:
                continue
            grid = values[title]
            if isinstance(grid, dict):
                grid = grid.get("values", [])
            grid = [[("" if c is None else str(c)) for c in row] for row in (grid or [])]
            if spec.get("kind") == "form":
                b._save(title, _parse_form(engine, t, spec, grid))
            else:
                d, w = _parse_table(engine, t, spec, title, grid)
                if d is None:
                    warn.append(w)
                    continue
                b._save(title, d)
            done.append(title)
    finally:
        b._raw = False
    meta = b.dir / "_meta.json"
    m = json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {"titles": [], "hidden": []}
    if payload.get("sheet_ids"):
        m["sheet_ids"] = dict(payload["sheet_ids"])
    if titles:
        m["titles"] = list(titles)
        m["hidden"] = list(hidden)
    else:
        m["titles"] = sorted(set(m["titles"]) | set(done))
    b.dir.mkdir(parents=True, exist_ok=True)
    meta.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    engine.invalidate()
    return done, warn


def _merge_pending(b, values):
    """Đọc lại khi còn hàng chờ: so từng ô chờ ghi với giá trị vừa đọc.
    - Trên Sheets vẫn là giá trị gốc → giữ thay đổi chờ ghi (đè vào bản đọc để bản đệm khớp hàng chờ).
    - Trên Sheets đã là đúng giá trị chờ ghi (đợt trước đã gửi) → bỏ khỏi hàng chờ.
    - Trên Sheets khác cả hai (người dùng vừa sửa/duyệt) → GIỮ giá trị trên Sheets, bỏ thay đổi chờ ghi của ô đó."""
    items = b.pending()
    if not items:
        return []
    warn = []
    for it in items:
        cs = it.get("cells")
        if not cs or it["tab"] not in values:
            continue
        grid = values[it["tab"]]
        if isinstance(grid, dict):
            grid = grid.get("values", [])
        grid = [[("" if c is None else str(c)) for c in row] for row in (grid or [])]
        values[it["tab"]] = grid
        base = it.setdefault("base", {})
        for cell in list(cs):
            r, c = a1(cell)
            remote = grid[r][c] if r < len(grid) and c < len(grid[r]) else ""
            if same_value(remote, cs[cell]):
                del cs[cell]
                base.pop(cell, None)
            elif cell in base and same_value(remote, base[cell]):
                while len(grid) <= r:
                    grid.append([])
                while len(grid[r]) <= c:
                    grid[r].append("")
                grid[r][c] = str(cs[cell])
            else:
                warn.append(f"{it['tab']}!{cell}: trên Sheets đang là '{remote}' (người dùng đã đổi) — giữ giá trị trên Sheets, "
                            f"bỏ thay đổi chờ ghi '{cs[cell]}'.")
                del cs[cell]
                base.pop(cell, None)
        it["guard"] = [c for c in it.get("guard", []) if c in cs]
    b._set_pending([it for it in items if it.get("add_sheet") or it.get("cells")])
    return warn


def _parse_table(engine, t, spec, title, grid):
    idcol = engine.col(t, spec["id_col"])
    hr = None
    for i, row in enumerate(grid[:SCHEMA["header_search_rows"]]):
        if idcol in [c.strip() for c in row]:
            hr = i
            break
    if hr is None:
        return None, f"{title}: không thấy cột '{idcol}' trong {SCHEMA['header_search_rows']} dòng đầu."
    heads_raw = [c.strip() for c in grid[hr]]
    keep = [i for i, h in enumerate(heads_raw) if h]
    headers = [heads_raw[i] for i in keep]
    canon = [engine._canon_by_title(title, h) for h in headers]
    formula = [h for h, c in zip(headers, canon) if c in spec.get("formula_columns", [])]
    dropdowns = {}
    for h, c in zip(headers, canon):
        if c in spec.get("enums", {}):
            dropdowns[h] = [engine.val_map.get(c, {}).get(v, v) for v in spec["enums"][c]]
    rows, nums = [], []
    body = grid[hr + 1:]
    last = max([i for i, r in enumerate(body) if any(x.strip() for x in r)] + [-1])
    for i, r in enumerate(body[:last + 1]):
        rows.append({h: (r[j] if j < len(r) else "") for h, j in zip(headers, keep)})
        nums.append(hr + 2 + i)
    return {"kind": "table", "header_row": hr + 1, "headers": headers, "col_letters": [col_letter(i) for i in keep],
            "dropdowns": dropdowns, "formula_cols": formula, "rows": rows, "row_numbers": nums,
            "hidden": bool(spec.get("hidden")), "title": title}, ""


FORM_ALIASES = {"Kỳ triển khai": ["Tháng triển khai"],
                "Căn cứ Brief ID / Research ID": ["Căn cứ: Brief ID, Research ID, kết quả tháng trước", "Căn cứ Brief ID, Research ID"]}


def _parse_form(engine, t, spec, grid):
    lc, vc = spec["label_col"] - 1, spec["value_col"] - 1
    present = {(r[lc].strip() if lc < len(r) else "") for r in grid}
    for f, alts in FORM_ALIASES.items():  # nhãn file mẫu khác tên chuẩn → tự ghi nhớ ánh xạ (như `sheet map`)
        if engine.col(t, f) not in present:
            hit = next((a for a in alts if a in present), None)
            if hit:
                from .common import save_config
                engine.cfg.setdefault("anh_xa", {}).setdefault("cols", {}).setdefault(t, {})[f] = hit
                engine.col_map = engine.cfg["anh_xa"]["cols"]
                save_config(engine.ws, engine.cfg)
    marker = engine.col(t, spec["table_marker"])
    labels = {engine.col(t, f): f for f in spec["fields"]}
    fields, cells = {}, {}
    thr, tstart = None, None
    for i, row in enumerate(grid):
        cells_row = [c.strip() for c in row]
        if thr is None and marker in cells_row:
            thr, tstart = i, cells_row.index(marker)
            continue
        lab = cells_row[lc] if lc < len(cells_row) else ""
        if thr is None and lab in labels:
            actual = lab
            fields[actual] = row[vc] if vc < len(row) else ""
            cells[actual] = f"{col_letter(vc)}{i + 1}"
    for f in spec["fields"]:
        fields.setdefault(engine.col(t, f), "")
    table, theads, tletters = [], [], []
    if thr is not None:
        hrow = grid[thr]
        idxs = [j for j in range(tstart, len(hrow)) if hrow[j].strip()]
        theads = [hrow[j].strip() for j in idxs]
        tletters = [col_letter(j) for j in idxs]
        for row in grid[thr + 1: thr + 1 + spec["table_rows"]]:
            rec = {h: (row[j] if j < len(row) else "") for h, j in zip(theads, idxs)}
            table.append(rec)
    tcanon = [engine._canon_by_title(engine.title(t), h) for h in theads]
    tformula = [h for h, c in zip(theads, tcanon) if c in spec.get("table_formula_columns", [])]
    while table and not any(str(v).strip() for k, v in table[-1].items() if k not in tformula):
        table.pop()
    return {"kind": "form", "fields": fields, "field_cells": cells,
            "formula_fields": [engine.col(t, f) for f in spec.get("formula_fields", [])],
            "dropdowns": {engine.col(t, spec["status_col"]): spec["enums"][spec["status_col"]]},
            "table_headers": theads, "table_col_letters": tletters, "table_header_row": (thr + 1) if thr is not None else None,
            "table_formula_cols": tformula,
            "table_dropdowns": {}, "table": table, "table_rows": spec["table_rows"], "hidden": False}
