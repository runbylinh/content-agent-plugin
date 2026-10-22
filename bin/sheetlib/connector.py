"""Chế độ kết nối Google Sheets của Claude (không cần Apps Script).

Python không gọi được kết nối của Claude, nên làm theo 3 nhịp:
  1. `sheet pull-plan [Tab…]` → Claude đọc các vùng đó bằng kết nối Google Sheets (get_values) → lưu kết quả vào một file JSON
     → `sheet pull --file <file>`: lưu bản đọc vào bộ nhớ đệm trên máy (data/<kỳ>/), đúng định dạng kho local.
  2. Mọi lệnh `sheet` chạy trên bản đệm, vẫn đủ luật: cột đúng tên, không ghi ô công thức, đúng chuyển trạng thái, điểm duyệt.
     Mỗi thay đổi được ghi thành danh sách ô cần ghi (data/<kỳ>/_pending.json); nhiều lệnh dồn chung một hàng chờ.
  3. `sheet push` → in đúng các lệnh ghi (update_values theo vùng, update_spreadsheet để thêm tab ẩn) → Claude chạy bằng kết nối
     → `sheet push --xong`. Còn hàng chờ thì không cho đọc lại (tránh mất thay đổi); push trước khi trình duyệt và trước khi kết thúc phiên.
"""
import json
import re

from .backends import LocalBackend
from .common import SCHEMA, TABS, Blocked, SheetError

READ_COLS = "A1:BZ2000"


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
        items = self.pending()
        if op.get("cells"):
            for it in items:
                if it.get("tab") == op["tab"] and "cells" in it:
                    it["cells"].update(op["cells"])
                    break
            else:
                items.append(op)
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
            cells = self._diff(old, data)
            if cells:
                self._queue({"tab": title, "cells": cells})
        super()._save(title, data)

    def _diff(self, old, new):
        cells = {}
        if new.get("kind") == "table":
            letters = new.get("col_letters") or [col_letter(i) for i in range(len(new["headers"]))]
            orows = (old or {}).get("rows", [])
            if old is None:  # tab mới: ghi dòng tiêu đề
                for h, L in zip(new["headers"], letters):
                    cells[f"{L}{new.get('header_row', 1)}"] = h
            for i, r in enumerate(new["rows"]):
                o = orows[i] if i < len(orows) else {}
                rn = new["row_numbers"][i]
                for h, L in zip(new["headers"], letters):
                    if h in new.get("formula_cols", []):
                        continue
                    v, ov = r.get(h, ""), o.get(h, "")
                    if str(v) != str(ov):
                        cells[f"{L}{rn}"] = v
        elif new.get("kind") == "form":
            fc = new.get("field_cells", {})
            of = (old or {}).get("fields", {})
            for k, v in new["fields"].items():
                if k in fc and str(v) != str(of.get(k, "")) and k not in new.get("formula_fields", []):
                    cells[fc[k]] = v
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
                            cells[f"{L}{hr + 1 + i}"] = v
        return cells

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

    def push_batch(self):
        """Một lệnh update_spreadsheet duy nhất (cần sheetId của từng tab — có khi `sheet pull` nhận được "sheet_ids")."""
        ids = dict(self._meta().get("sheet_ids", {}))
        reqs = []
        for it in self.pending():
            if it.get("add_sheet"):
                sid = ids.get(it["tab"]) or (abs(hash(it["tab"] + (self.sid or ""))) % 900000000 + 100000000)
                ids[it["tab"]] = sid
                reqs.append({"addSheet": {"properties": {"title": it["tab"], "hidden": True, "sheetId": sid}}})
        def val(v):
            sv = str(v)
            return {"numberValue": float(sv)} if (re.fullmatch(r"-?\d+(\.\d+)?", sv) and not sv.startswith("0")) or sv == "0" else {"stringValue": sv}
        for it in self.pending():
            if not it.get("cells"):
                continue
            if it["tab"] not in ids:
                return None
            grid = {}
            for cell, v in it["cells"].items():
                m = re.match(r"([A-Z]+)(\d+)$", cell)
                c = 0
                for ch in m.group(1):
                    c = c * 26 + ord(ch) - 64
                grid.setdefault(int(m.group(2)) - 1, {})[c - 1] = v
            for r in sorted(grid):  # ô liền nhau trên một dòng gộp thành một yêu cầu
                cols = sorted(grid[r])
                seg = [cols[0]]
                for c in cols[1:] + [None]:
                    if c is not None and c == seg[-1] + 1:
                        seg.append(c)
                        continue
                    reqs.append({"updateCells": {"start": {"sheetId": ids[it["tab"]], "rowIndex": r, "columnIndex": seg[0]},
                                                 "rows": [{"values": [{"userEnteredValue": val(grid[r][x])} for x in seg]}],
                                                 "fields": "userEnteredValue"}})
                    if c is not None:
                        seg = [c]
        if reqs:
            m = self._meta()
            m["sheet_ids"] = ids
            (self.dir / "_meta.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
        return [{"cong_cu": "update_spreadsheet", "requests": reqs, "ghi_chu": f"Một lệnh: {len(reqs)} thay đổi"}] if reqs else []

    def push_plan(self):
        batch = self.push_batch()
        if batch is not None:
            return batch
        out = []
        for it in self.pending():
            if it.get("add_sheet"):
                out.append({"cong_cu": "update_spreadsheet", "requests": [{"addSheet": {"properties": {"title": it["tab"], "hidden": True}}}],
                            "ghi_chu": f"Tạo tab ẩn {it['tab']}"})
                continue
            rows = {}
            for cell, v in it["cells"].items():
                m = re.match(r"([A-Z]+)(\d+)$", cell)
                rows.setdefault(int(m.group(2)), {})[m.group(1)] = v

            def idx(L):
                n = 0
                for ch in L:
                    n = n * 26 + ord(ch) - 64
                return n
            for rn in sorted(rows):
                cols = sorted(rows[rn], key=idx)
                seg = [cols[0]]
                for L in cols[1:] + [None]:
                    if L is not None and idx(L) == idx(seg[-1]) + 1:
                        seg.append(L)
                        continue
                    rng = f"{q(it['tab'])}!{seg[0]}{rn}" + (f":{seg[-1]}{rn}" if len(seg) > 1 else "")
                    out.append({"cong_cu": "update_values", "range": rng, "values": [[rows[rn][c] for c in seg]]})
                    if L is not None:
                        seg = [L]
        return out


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
        raise Blocked("Còn thay đổi chưa ghi lên Google Sheets (`sheet push`). Đọc lại lúc này sẽ làm mất các thay đổi đó.")
    values = payload.get("values", payload)
    titles = payload.get("sheets")
    hidden = payload.get("hidden", [])
    done, warn = [], []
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
