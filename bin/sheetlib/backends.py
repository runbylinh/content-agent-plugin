"""Hai nơi lưu: local (file JSON mô phỏng đúng file Sheets mẫu) và apps-script (Google Sheets thật).

Cả hai cùng một giao diện, làm việc với TÊN TAB và TÊN CỘT THỰC TẾ (đã qua ánh xạ):
  ping, list_sheets, inspect, read, append, update, form_read, form_write, approve, ensure_hidden, create_doc
Cả hai đều tự kiểm tra: cột có tồn tại, giá trị nằm trong dropdown, không ghi đè ô công thức,
và chặn ghi cột/giá trị duyệt nếu không đi qua approve.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from .common import SCHEMA, TABS, SheetError, Blocked, guard_violations, today


def _next_id(existing, prefix, width):
    n = 0
    for rid in existing:
        if rid.startswith(prefix):
            m = re.match(r"(\d+)$", rid[len(prefix):])
            if m:
                n = max(n, int(m.group(1)))
    return f"{prefix}{str(n + 1).zfill(width)}" if width else f"{prefix}{n + 1}"


# ================================================================ local

class LocalBackend:
    name = "local"

    def __init__(self, ws, ky, canon):
        self.dir = ws / "data" / ky
        self.ky = ky
        self.canon = canon  # canon(title, actual_col) -> tên cột chuẩn
        self.lockfile = ws / "data" / ".lock"

    # --- file helpers
    def _path(self, title):
        return self.dir / (re.sub(r"[/\\:]", "-", title) + ".json")

    def _load(self, title):
        p = self._path(title)
        if not p.exists():
            raise SheetError(f"Không có tab '{title}' trong file kỳ {self.ky}.")
        return json.loads(p.read_text(encoding="utf-8"))

    def _save(self, title, data):
        self.dir.mkdir(parents=True, exist_ok=True)
        p = self._path(title)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(p)

    def _lock(self):
        deadline = time.time() + 20
        self.lockfile.parent.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                os.close(os.open(str(self.lockfile), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                return
            except FileExistsError:
                try:
                    if time.time() - self.lockfile.stat().st_mtime > 60:
                        self.lockfile.unlink()
                        continue
                except FileNotFoundError:
                    continue
                if time.time() > deadline:
                    raise SheetError("Kho đang bị khoá quá lâu (data/.lock).")
                time.sleep(0.1)

    def _unlock(self):
        try:
            self.lockfile.unlink()
        except FileNotFoundError:
            pass

    def _locked(self, fn):
        self._lock()
        try:
            return fn()
        finally:
            self._unlock()

    # --- template (chỉ local): tạo đúng cấu trúc file Sheets mẫu
    def create_template(self):
        for key, spec in TABS.items():
            if spec.get("hidden") or self._path(spec["title"]).exists():
                continue
            if spec.get("kind") == "form":
                fields = {f: "" for f in spec["fields"]}
                fields["Phiên bản"] = "v1.0"
                fields[spec["status_col"]] = "Bản nháp"
                data = {"kind": "form", "fields": fields, "formula_fields": spec["formula_fields"],
                        "dropdowns": {spec["status_col"]: spec["enums"][spec["status_col"]]},
                        "table_headers": spec["table_columns"], "table_formula_cols": spec["table_formula_columns"],
                        "table_dropdowns": {c: v for c, v in spec["enums"].items() if c in spec["table_columns"]},
                        "table": [], "table_rows": spec["table_rows"], "hidden": False}
            else:
                data = {"kind": "table", "header_row": 3, "headers": list(spec["columns"]),
                        "dropdowns": dict(spec.get("enums", {})), "formula_cols": spec.get("formula_columns", []),
                        "rows": [], "hidden": False}
            self._save(spec["title"], data)

    # --- giao diện chung
    def ping(self):
        return {"ok": True, "backend": "local", "sheet": f"local kỳ {self.ky}", "where": str(self.dir)}

    def list_sheets(self):
        out = []
        if self.dir.exists():
            for p in sorted(self.dir.glob("*.json")):
                d = json.loads(p.read_text(encoding="utf-8"))
                out.append({"title": d.get("title") or self._title_from_path(p), "hidden": d.get("hidden", False)})
        return out

    def _title_from_path(self, p):
        for spec in TABS.values():
            if self._path(spec["title"]) == p:
                return spec["title"]
        return p.stem

    def inspect(self, title, n=10):
        d = self._load(title)
        if d["kind"] == "form":
            return [[k, "", v] for k, v in d["fields"].items()]
        return [[], [], d["headers"]]

    def read(self, title, id_col):
        d = self._load(title)
        if d["kind"] != "table":
            raise SheetError(f"Tab '{title}' là biểu mẫu, không đọc theo dòng.")
        if id_col not in d["headers"]:
            raise SheetError(f"Tab '{title}': không thấy cột '{id_col}' ở dòng tiêu đề.")
        rows = []
        for i, r in enumerate(d["rows"]):
            if r.get(id_col):
                rows.append(dict(r, _row=d["header_row"] + 1 + i))
        return {"header_row": d["header_row"], "headers": d["headers"], "dropdowns": d.get("dropdowns", {}), "rows": rows}

    def _check_cells(self, title, d, values, headers, dropdowns, formulas, guarded=True):
        for c, v in values.items():
            if c not in headers:
                raise SheetError(f"Tab '{title}' không có cột '{c}'.")
            if c in formulas:
                raise Blocked(f"'{c}' là ô công thức trong tab '{title}' — không ghi đè.")
            lst = dropdowns.get(c)
            if lst and v not in ("", None) and v not in lst:
                raise SheetError(f"'{v}' không có trong dropdown cột '{c}' ({title}). Chỉ nhận: {' | '.join(lst)}")
        if guarded:
            bad = guard_violations({self.canon(title, c): v for c, v in values.items()})
            if bad:
                raise Blocked(f"Chỉ ghi được qua lệnh duyệt: {', '.join(bad)}")

    def _append(self, title, id_col, rows, prefix, width, guarded=True):
        d = self._load(title)
        existing = [r.get(id_col, "") for r in d["rows"]]
        ids = []
        for r in rows:
            r = dict(r)
            if not r.get(id_col):
                if not prefix:
                    raise SheetError(f"Thiếu {id_col}")
                r[id_col] = _next_id(existing, prefix, width)
            if r[id_col] in existing:
                raise SheetError(f"{r[id_col]} đã tồn tại trong '{title}'")
            self._check_cells(title, d, r, d["headers"], d.get("dropdowns", {}), d.get("formula_cols", []), guarded)
            full = {h: r.get(h, "") for h in d["headers"]}
            slot = next((i for i, x in enumerate(d["rows"]) if not x.get(id_col)), None)
            if slot is None:
                d["rows"].append(full)
            else:
                d["rows"][slot] = full
            existing.append(r[id_col])
            ids.append(r[id_col])
        self._save(title, d)
        return ids

    def append(self, title, id_col, rows, prefix, width):
        return self._locked(lambda: self._append(title, id_col, rows, prefix, width))

    def _update(self, title, id_col, rid, values, guarded=True):
        d = self._load(title)
        for r in d["rows"]:
            if r.get(id_col) == rid:
                self._check_cells(title, d, values, d["headers"], d.get("dropdowns", {}), d.get("formula_cols", []), guarded)
                r.update(values)
                self._save(title, d)
                return
        raise SheetError(f"Không thấy {rid} trong '{title}'")

    def update(self, title, id_col, rid, values):
        return self._locked(lambda: self._update(title, id_col, rid, values))

    def form_read(self, title, label_col, value_col, marker):
        d = self._load(title)
        if d["kind"] != "form":
            raise SheetError(f"Tab '{title}' không phải biểu mẫu.")
        return {"fields": dict(d["fields"]), "dropdowns": d.get("dropdowns", {}),
                "table_headers": d["table_headers"], "table": [dict(r) for r in d["table"]]}

    def _form_write(self, title, values, table, guarded=True):
        d = self._load(title)
        if values:
            self._check_cells(title, d, values, list(d["fields"]), d.get("dropdowns", {}), d.get("formula_fields", []), guarded)
            d["fields"].update(values)
        if table is not None:
            if len(table) > d.get("table_rows", 50):
                raise SheetError(f"Bảng kế hoạch tối đa {d.get('table_rows', 50)} dòng.")
            for r in table:
                self._check_cells(title, d, r, d["table_headers"], d.get("table_dropdowns", {}), d.get("table_formula_cols", []), guarded)
            d["table"] = [{h: r.get(h, "") for h in d["table_headers"]} for r in table]
        self._save(title, d)

    def form_write(self, title, label_col, value_col, marker, values, table=None):
        return self._locked(lambda: self._form_write(title, values, table))

    def approve(self, ops, log_title, log_id_col, log_row):
        def run():
            if not self._path(log_title).exists():
                raise SheetError(f"Chưa có tab '{log_title}' — chạy `sheet init` để tạo tab nhật ký duyệt.")
            if not (log_row.get("Lời xác nhận của người dùng") or "").strip():
                raise Blocked("Thiếu lời xác nhận.")
            for op in ops:
                if op.get("append"):
                    self._append(op["title"], op["id_col"], op["append"], "", 0, guarded=False)
                elif op.get("form"):
                    self._form_write(op["title"], op.get("set") or {}, op.get("table"), guarded=False)
                else:
                    self._update(op["title"], op["id_col"], op["id"], op["set"], guarded=False)
            return self._append(log_title, log_id_col, [log_row], "LOG-", 4, guarded=False)[0]
        return self._locked(run)

    def ensure_hidden(self, specs):
        created = []
        for s in specs:
            if not self._path(s["title"]).exists():
                self._save(s["title"], {"kind": "table", "header_row": 1, "headers": s["headers"], "dropdowns": {},
                                        "formula_cols": [], "rows": [], "hidden": True, "title": s["title"]})
                created.append(s["title"])
        return created

    def config_set(self, title, key, value):
        def run():
            d = self._load(title)
            for r in d["rows"]:
                if r.get("Khoá") == key:
                    r["Giá trị"] = value
                    break
            else:
                d["rows"].append({"Khoá": key, "Giá trị": value, "Ghi chú": ""})
            self._save(title, d)
        return self._locked(run)

    def upload(self, path, folder):
        import shutil
        dst = self.dir / "files" / folder / Path(path).name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)
        return str(dst)

    def create_doc(self, name, text):
        p = self.dir / "docs" / (re.sub(r"[^\w\-. ]", "_", name) + ".md")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return str(p)


# ================================================================ Google Sheets qua Apps Script

class AppsScriptBackend:
    name = "apps-script"

    def __init__(self, url, token, spreadsheet_id):
        if not url or not token:
            raise SheetError("content-studio.json thiếu kết nối Google Sheets. Chạy lại `sheet connect`.")
        self.url, self.token, self.sid = url, token, spreadsheet_id

    def _call(self, action, **payload):
        body = dict(payload, action=action, token=self.token)
        if self.sid:
            body["spreadsheetId"] = self.sid
        req = urllib.request.Request(self.url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        last = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    raw = resp.read().decode("utf-8")
                break
            except urllib.error.HTTPError as e:
                raise SheetError(f"Google Sheets trả lỗi HTTP {e.code}. Kiểm tra Web App đã triển khai với quyền 'Bất kỳ ai'.")
            except urllib.error.URLError as e:
                last = e
                time.sleep(1.5 * (attempt + 1))
        else:
            raise SheetError(f"Không kết nối được Google Sheets (mất mạng?): {last}. Chưa có gì được ghi — chạy lại lệnh.")
        try:
            out = json.loads(raw)
        except ValueError:
            raise SheetError("Google Sheets trả về trang HTML thay vì dữ liệu. Thường do link Web App sai hoặc chưa cấp quyền. "
                             "Mở menu Content Agent → Kết nối Claude trong file Sheets.")
        if not out.get("ok"):
            err = out.get("error", "")
            if err.startswith("CHẶN:"):
                raise Blocked(err[5:].strip())
            raise SheetError(f"Google Sheets báo lỗi: {err}")
        return out

    def ping(self):
        out = self._call("ping")
        return {"ok": True, "backend": "apps-script", "sheet": out.get("sheetName", ""), "version": out.get("version", "")}

    def list_sheets(self):
        return self._call("listSheets")["sheets"]

    def inspect(self, title, n=10):
        return self._call("inspect", tab=title, rows=n)["values"]

    def read(self, title, id_col):
        return self._call("getRows", tab=title, idCol=id_col, searchRows=SCHEMA["header_search_rows"])

    def append(self, title, id_col, rows, prefix, width):
        return self._call("appendRows", tab=title, idCol=id_col, rows=rows, idPrefix=prefix or "", idWidth=width or 0,
                          searchRows=SCHEMA["header_search_rows"])["ids"]

    def update(self, title, id_col, rid, values):
        self._call("updateRow", tab=title, idCol=id_col, id=rid, set=values, searchRows=SCHEMA["header_search_rows"])

    def form_read(self, title, label_col, value_col, marker):
        return self._call("formRead", tab=title, labelCol=label_col, valueCol=value_col, marker=marker)

    def form_write(self, title, label_col, value_col, marker, values, table=None):
        self._call("formWrite", tab=title, labelCol=label_col, valueCol=value_col, marker=marker, set=values or {},
                   table=table, tableRows=TABS["Strategy"]["table_rows"])

    def approve(self, ops, log_title, log_id_col, log_row):
        return self._call("approve", ops=ops, logTab=log_title, logIdCol=log_id_col, log=log_row,
                          searchRows=SCHEMA["header_search_rows"], tableRows=TABS["Strategy"]["table_rows"])["logId"]

    def ensure_hidden(self, specs):
        return self._call("ensureHidden", specs=specs)["created"]

    def config_set(self, title, key, value):
        self._call("configSet", tab=title, key=key, value=value)

    def create_doc(self, name, text):
        return self._call("createDoc", name=name, text=text)["url"]

    def upload(self, path, folder):
        import base64
        import mimetypes
        p = Path(path)
        size = p.stat().st_size
        if size > 30 * 1024 * 1024:
            raise SheetError(f"File {p.name} {size // (1024 * 1024)}MB — quá 30MB, không gửi qua kết nối được. Người dùng tự kéo file vào thư mục "
                             f"Drive '{folder}' rồi gửi link.")
        data = base64.b64encode(p.read_bytes()).decode("ascii")
        mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        return self._call("uploadFile", name=p.name, mime=mime, data=data, folder=folder)["url"]
