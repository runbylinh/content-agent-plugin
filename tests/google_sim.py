"""Giả lập Google Sheets cho test chế độ kết nối: lưới ô theo từng tab, đọc như get_values, ghi như update_values / addSheet.
  python3 google_sim.py init <grid.json>                      tạo lưới giống file mẫu RBL (tiêu đề dòng 3, dòng 4 có mặc định, Strategy dạng biểu mẫu)
  python3 google_sim.py read <grid.json> <out.json> [tab…]    xuất như kết quả get_values (+ danh sách tab)
  python3 google_sim.py apply <grid.json> <push.json>         chạy các lệnh trong `sheet push` lên lưới (làm đúng `kiem_tra_truoc`:
                                                              ô duyệt khác `phai_la` → không gửi, thoát mã 3)
  python3 google_sim.py cell <grid.json> <tab> <A1>           in giá trị một ô
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
from sheetlib.common import TABS


def L2i(L):
    n = 0
    for ch in L:
        n = n * 26 + ord(ch) - 64
    return n - 1


def setc(g, tab, a1, v):
    m = re.match(r"([A-Z]+)(\d+)$", a1)
    c, r = L2i(m.group(1)), int(m.group(2)) - 1
    grid = g["tabs"].setdefault(tab, [])
    while len(grid) <= r:
        grid.append([])
    while len(grid[r]) <= c:
        grid[r].append("")
    grid[r][c] = v


def init(path):
    g = {"tabs": {}, "hidden": []}
    for t, spec in TABS.items():
        if spec.get("hidden"):
            continue
        title = spec["title"]
        if spec.get("kind") == "form":
            rows = [[title], []]
            for f in spec["fields"]:
                v = "Bản nháp" if f == spec["status_col"] else ("v1.0" if f == "Phiên bản" else "")
                rows.append([f, "", v])
            rows.append([])
            rows.append(list(spec["table_columns"]))
            for _ in range(spec["table_rows"]):
                rows.append(["0" if c in spec["table_formula_columns"] else "" for c in spec["table_columns"]])
            g["tabs"][title] = rows
        else:
            hdr = list(spec["columns"])
            dflt = {"Calendar": {"Trạng thái duyệt Calendar": "Bản nháp"},
                    "Production": {"Trạng thái duyệt chữ": "Chưa gửi", "Trạng thái sản xuất": "Chờ nhận việc", "Trạng thái duyệt cuối": "Chưa gửi"}}.get(t, {})
            d4 = [dflt.get(h, "") for h in hdr]
            g["tabs"][title] = [[title + " — mẫu"], ["mô tả"], hdr, d4]
    Path(path).write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")


def read(path, out, tabs):
    g = json.loads(Path(path).read_text(encoding="utf-8"))
    vals = {t: v for t, v in g["tabs"].items() if not tabs or t in tabs}
    ids = g.setdefault("ids", {})
    for i, t in enumerate(g["tabs"]):
        ids.setdefault(t, 1000 + i)
    Path(path).write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    Path(out).write_text(json.dumps({"sheets": list(g["tabs"]), "hidden": g["hidden"], "sheet_ids": ids, "values": vals}, ensure_ascii=False), encoding="utf-8")


def apply(path, push):
    g = json.loads(Path(path).read_text(encoding="utf-8"))
    raw = Path(push).read_text(encoding="utf-8")
    doc = json.loads(raw) if raw.strip().startswith("{") else {}
    plan = doc.get("lenh", [])
    for chk in doc.get("kiem_tra_truoc", []):
        m = re.match(r"'(.*)'!([A-Z]+\d+)$", chk["range"])
        now = get(g, m.group(1).replace("''", "'"), m.group(2))
        if now != chk["phai_la"]:
            print(f"KHONG GUI: {chk['range']} đang là '{now}', khác '{chk['phai_la']}'")
            sys.exit(3)
    for op in plan:
        if op["cong_cu"] == "update_spreadsheet":
            for rq in op["requests"]:
                if "addSheet" in rq:
                    p = rq["addSheet"]["properties"]
                    g["tabs"].setdefault(p["title"], [])
                    g.setdefault("ids", {})[p["title"]] = p.get("sheetId", 9999)
                    if p.get("hidden"):
                        g["hidden"].append(p["title"])
                else:
                    u = rq["updateCells"]
                    tab = next(t for t, i in g["ids"].items() if i == u["start"]["sheetId"])
                    for k, cellv in enumerate(u["rows"][0]["values"]):
                        v = cellv["userEnteredValue"]
                        v = v.get("stringValue", v.get("numberValue"))
                        if isinstance(v, float) and v.is_integer():
                            v = str(int(v))
                        c = u["start"]["columnIndex"] + k
                        L = chr(65 + c) if c < 26 else "A" + chr(65 + c - 26)
                        setc(g, tab, f"{L}{u['start']['rowIndex'] + 1}", str(v))
        else:
            m = re.match(r"'(.*)'!([A-Z]+)(\d+)(?::([A-Z]+)\d+)?$", op["range"])
            tab, c0, r = m.group(1).replace("''", "'"), m.group(2), m.group(3)
            for k, v in enumerate(op["values"][0]):
                setc(g, tab, f"{chr(65 + L2i(c0) + k) if L2i(c0) + k < 26 else 'A' + chr(65 + L2i(c0) + k - 26)}{r}", v)
    Path(path).write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    print(len(plan))


def get(g, tab, a1):
    m = re.match(r"([A-Z]+)(\d+)$", a1)
    c, r = L2i(m.group(1)), int(m.group(2)) - 1
    grid = g["tabs"].get(tab, [])
    return grid[r][c] if r < len(grid) and c < len(grid[r]) else ""


def cell(path, tab, a1):
    print(get(json.loads(Path(path).read_text(encoding="utf-8")), tab, a1))


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    {"init": lambda: init(a[0]), "read": lambda: read(a[0], a[1], a[2:]), "apply": lambda: apply(a[0], a[1]),
     "cell": lambda: cell(a[0], a[1], a[2])}[cmd]()
