"""Bộ máy trạng thái: đọc/ghi theo tên cột chuẩn, áp quy tắc chuyển bước. Điểm duyệt ở gates.py."""
import json
import re

from .common import (SCHEMA, TABS, Blocked, SheetError, TEXT_FORMATS, WRITABLE_CT, REOPENABLE_CT, ROOT_CT,
                     guard_violations, load_config, norm_link, now, tab_of, today, yymm,
                     META_COLS, NOTE_COL, VALUE_ALIASES, tag_get, tag_set, tags_of, ver_parse, ver_fmt)
from .backends import AppsScriptBackend, LocalBackend

STATE_COLS = {tab: list(spec.get("transitions", {}).keys()) for tab, spec in TABS.items()}
WRITING_TYPES = TABS["Production"]["writing_types"]
TEXT_COLS = TABS["Production"]["text_cols"]
LIMIT = TABS["Production"]["max_auto_revisions"]
IMG_TYPES = ("Ảnh đơn", "Carousel", "Thumbnail", "Resize ảnh")
VID_TYPES = ("Dựng video", "Resize video")


class Engine:
    def __init__(self, ws, ky=None):
        self.ws = ws
        self.cfg = load_config(ws)
        self.ky = ky or self.cfg.get("ky_hien_tai")
        if not self.ky:
            raise SheetError("Workspace chưa có kỳ (file Sheets) nào. Chạy `sheet ky add <mã kỳ> --sheet-url <link>`.")
        if self.ky not in self.cfg.get("ky", {}):
            raise SheetError(f"Không có kỳ '{self.ky}'. Các kỳ: {', '.join(self.cfg.get('ky', {})) or '(chưa có)'}")
        m = self.cfg.get("anh_xa", {})
        self.tab_map = m.get("tabs", {})
        self.col_map = m.get("cols", {})
        self.val_map = m.get("values", {})
        if self.cfg.get("backend", "local") == "local":
            self.b = LocalBackend(ws, self.ky, self._canon_by_title)
        elif self.cfg.get("backend") == "google":
            from .connector import ConnectorBackend
            k = self.cfg["ky"][self.ky]
            self.b = ConnectorBackend(ws, self.ky, self._canon_by_title, k.get("spreadsheet_id"), k.get("sheet_url", ""))
        else:
            self.b = AppsScriptBackend(self.cfg.get("apps_script_url"), self.cfg.get("token"),
                                       self.cfg["ky"][self.ky].get("spreadsheet_id"))
        self.yymm = self.ky if re.fullmatch(r"\d{4}", self.ky) else yymm()
        self._cache, self._headers = {}, {}
        self._strategy = None
        self.warnings = []

    # ------------------------------------------------------------ ánh xạ tên chuẩn ↔ tên thực tế
    def title(self, tab):
        return self.tab_map.get(tab) or TABS[tab]["title"]

    def col(self, tab, c):
        return self.col_map.get(tab, {}).get(c, c)

    def _tab_by_title(self, title):
        for t in TABS:
            if self.title(t) == title:
                return t
        return None

    def _canon_by_title(self, title, actual):
        t = self._tab_by_title(title)
        if not t:
            return actual
        rev = {v: k for k, v in self.col_map.get(t, {}).items()}
        return rev.get(actual, actual)

    def to_actual(self, tab, d):
        out = {}
        for k, v in d.items():
            vm = self.val_map.get(k, {})
            if isinstance(v, str):
                v = VALUE_ALIASES.get(k, {}).get(v.strip(), v)
            out[self.col(tab, k)] = vm.get(v, v) if isinstance(v, str) else v
        return out

    def from_actual(self, tab, d):
        rev = {v: k for k, v in self.col_map.get(tab, {}).items()}
        out = {}
        for k, v in d.items():
            ck = rev.get(k, k)
            vr = {b: a for a, b in self.val_map.get(ck, {}).items()}
            out[ck] = vr.get(v, v) if isinstance(v, str) else v
        return out

    # ------------------------------------------------------------ đọc
    def idc(self, tab):
        return TABS[tab]["id_col"]

    def rows(self, tab):
        if tab not in self._cache:
            res = self.b.read(self.title(tab), self.col(tab, self.idc(tab)))
            self._headers[tab] = [self.from_actual(tab, {h: ""}).popitem()[0] for h in res["headers"]]
            self._cache[tab] = [self.from_actual(tab, r) for r in res["rows"]]
        return self._cache[tab]

    def headers(self, tab):
        self.rows(tab)
        return self._headers[tab]

    def invalidate(self, *tabs):
        for t in tabs or list(self._cache):
            self._cache.pop(t, None)
        if not tabs or "Strategy" in tabs:
            self._strategy = None

    def strategy(self):
        if self._strategy is None:
            s = TABS["Strategy"]
            res = self.b.form_read(self.title("Strategy"), s["label_col"], s["value_col"], self.col("Strategy", s["table_marker"]))
            fields = self.from_actual("Strategy", res["fields"])
            table = [self.from_actual("Strategy", r) for r in res["table"] if any(str(v).strip() for v in r.values())]
            fields.setdefault(s["status_col"], "")
            if not fields[s["status_col"]]:
                fields[s["status_col"]] = "Bản nháp"
            self._strategy = {"fields": fields, "table": table}
        return self._strategy

    def get_row(self, rid, tab=None):
        tab = tab or tab_of(rid)
        if tab == "Strategy":
            st = self.strategy()
            if st["fields"].get("Strategy ID") != rid:
                raise SheetError(f"Strategy của file kỳ {self.ky} là '{st['fields'].get('Strategy ID') or '(chưa đặt)'}', không phải {rid}.")
            return tab, st["fields"]
        for r in self.rows(tab):
            if r.get(self.idc(tab)) == rid:
                return tab, r
        raise SheetError(f"Không thấy {rid} trong tab {self.title(tab)} (kỳ {self.ky}).")

    def find(self, rid, tab=None):
        try:
            return self.get_row(rid, tab)[1]
        except SheetError:
            return None

    def tasks_of(self, ct, writing=None):
        out = [t for t in self.rows("Production") if t.get("Content ID") == ct]
        if writing is True:
            out = [t for t in out if t.get("Loại nhiệm vụ") in WRITING_TYPES]
        elif writing is False:
            out = [t for t in out if t.get("Loại nhiệm vụ") not in WRITING_TYPES]
        return out

    def text_only(self, ct_row):
        return not self.tasks_of(ct_row["Content ID"], writing=False) and ct_row.get("Format gốc") in TEXT_FORMATS

    # ------------------------------------------------------------ trường bổ sung (cột tuỳ chọn hoặc thẻ trong Ghi chú)
    def meta(self, tab, row, col):
        v = str(row.get(col, "") or "").strip()
        if v:
            return v
        key = META_COLS.get(tab, {}).get(col)
        return tag_get(row.get(NOTE_COL.get(tab, "Ghi chú"), ""), key) if key else ""

    def _fold_meta(self, tab, changes, cur_note=None):
        """Cột tuỳ chọn chưa có trong file Sheets → chuyển thành thẻ trong Ghi chú. Giữ thẻ cũ khi Ghi chú được ghi lại."""
        mc = META_COLS.get(tab)
        if not mc:
            return changes
        nc = NOTE_COL[tab]
        heads = set(self.headers(tab))
        note = changes.get(nc, cur_note or "") if nc in changes else (cur_note or "")
        touched = nc in changes
        if nc in changes and cur_note:
            for k, v in tags_of(cur_note):
                if k in mc.values() and not tag_get(note, k):
                    note = tag_set(note, k, v)
        for col, key in mc.items():
            if col in changes and col not in heads:
                note = tag_set(note, key, changes.pop(col))
                touched = True
        if touched:
            changes[nc] = note
        return changes

    def wver(self, ct):
        """Phiên bản bản viết của Content: (số, trạng thái, bản đã duyệt gần nhất, phiếu viết)."""
        w = self.tasks_of(ct, writing=True)
        if not w:
            return None
        v = ver_parse(self.meta("Production", w[0], "Phiên bản"))
        if not v:
            row = self.find(ct, "Calendar") or {}
            ok = row.get("Trạng thái Content") in REOPENABLE_CT + ("Đã đăng", "Đã đo")
            v = (1, "Đã duyệt" if ok else ("Chờ duyệt" if row.get("Trạng thái Content") == "Chờ duyệt chữ" else "Bản nháp"), 1 if ok else 0)
        return v + (w[0],)

    def _set_ver(self, task, value, ops=None):
        ch = self._fold_meta("Production", {"Phiên bản": value}, task.get("Ghi chú", ""))
        if ops is not None:
            return self.op("Production", task["Task ID"], ch)
        self._write("Production", task["Task ID"], ch)

    def _snapshot(self, task, v, st):
        return json.dumps({"v": v, "trang_thai": st, "task": task.get("Task ID"), "luc": now(),
                           **{c: task.get(c, "") for c in ("Hook / Caption / Kịch bản", "Brief ảnh / video", "Link bản viết / kịch bản", "Kích thước / tỷ lệ")}},
                          ensure_ascii=False)[:45000]

    # ------------------------------------------------------------ ghi cấp thấp
    def _write(self, tab, rid, changes):
        self.b.update(self.title(tab), self.col(tab, self.idc(tab)), rid, self.to_actual(tab, changes))
        self.invalidate(tab)

    def op(self, tab, rid, changes):
        """Một thao tác ghi trong lệnh duyệt / thao tác có nhật ký."""
        if tab == "Strategy":
            s = TABS["Strategy"]
            return {"title": self.title(tab), "form": {"labelCol": s["label_col"], "valueCol": s["value_col"],
                                                       "marker": self.col(tab, s["table_marker"])},
                    "set": self.to_actual(tab, changes)}
        return {"title": self.title(tab), "id_col": self.col(tab, self.idc(tab)), "id": rid, "set": self.to_actual(tab, changes)}

    def logged(self, ops, gate, obj, decision, before, after, confirm, note="", by="", snapshot=""):
        log = {"Thời điểm": now(), "Điểm duyệt": gate, "Đối tượng ID": obj, "Quyết định": decision,
               "Trạng thái trước": before, "Trạng thái sau": after, "Lời xác nhận của người dùng": confirm,
               "Người duyệt": by, "Ghi chú": note, "Bản lưu": snapshot}
        lid = self.b.approve(ops, self.title("Log"), self.col("Log", "Log ID"), self.to_actual("Log", log))
        self.invalidate()
        return lid

    # ------------------------------------------------------------ thêm dòng
    def add(self, tab, items, confirm_no_strategy="", new_round=False):
        self._new_round = new_round
        if tab not in ("Brief", "Research", "Calendar", "Production", "Distribution", "Performance"):
            raise SheetError(f"Không thêm dòng trực tiếp vào {tab}. Strategy dùng `sheet strategy …`.")
        spec = TABS[tab]
        known = set(spec["columns"]) | set(spec.get("optional_columns", [])) | set(self.headers(tab))
        prepared = []
        for it in items:
            it = {k: ("" if v is None else (", ".join(map(str, v)) if isinstance(v, list) else str(v))) for k, v in it.items()}
            unknown = [k for k in it if k not in known]
            if unknown:
                raise SheetError(f"Tab {self.title(tab)} không có cột: {', '.join(unknown)}. Xem `sheet schema {tab}`.")
            bad = guard_violations(it)
            if bad:
                raise Blocked(f"Không tự ghi {', '.join(bad)} — chỉ đạt được qua `sheet approve` sau khi người dùng xác nhận.")
            for c, v in spec.get("initial", {}).items():
                if tab != "Research" and c == spec.get("status_col") and it.get(c) not in (None, "", v):
                    raise Blocked(f"Dòng mới ở {tab} phải bắt đầu ở '{v or '(trống)'}'. Dùng `sheet move` để chuyển tiếp.")
                if not it.get(c):
                    it[c] = v
            for c in spec.get("formula_columns", []):
                if it.get(c):
                    raise Blocked(f"'{c}' là cột công thức — không ghi.")
            getattr(self, f"_prep_{tab.lower()}")(it, prepared, confirm_no_strategy)
            self._fold_meta(tab, it, None)
            prepared.append(it)
        prefix = self.prefix(tab)
        ids = self.b.append(self.title(tab), self.col(tab, self.idc(tab)), [self.to_actual(tab, x) for x in prepared],
                            prefix, spec.get("id_width", 0))
        self.invalidate(tab)
        if tab == "Calendar" and confirm_no_strategy:
            self.logged([], "Không qua Strategy", ", ".join(ids), "Người dùng xác nhận định hướng", "", "Bản nháp", confirm_no_strategy)
        return ids

    def prefix(self, tab):
        return TABS[tab].get("id_prefix", "").replace("{yymm}", self.yymm)

    def _prep_brief(self, it, batch, _):
        pass

    def _prep_research(self, it, batch, _):
        bid = it.get("Brief ID", "")
        b = self.find(bid, "Brief") if bid else None
        if not b:
            raise SheetError(f"Dòng Research cần 'Brief ID' có thật (không thấy '{bid}').")
        if b.get("Trạng thái brief") not in ("Đã chốt", "Đã chạy"):
            raise Blocked(f"{bid} đang '{b.get('Trạng thái brief')}' — chỉ ghi Research khi Brief đã chốt.")
        if not it.get("Nhóm kho"):
            raise SheetError("Cần 'Nhóm kho' = Insight khách hàng | Content tham khảo | Cơ hội & Idea")
        it.setdefault("Ngày thu thập", today())
        dup = self.find_source(it.get("Link nguồn", ""), self._fingerprint(it), it.get("Nhóm kho"), batch)
        if dup and getattr(self, "_new_round", False):
            # Lần nghiên cứu mới của cùng nguồn: cho ghi, đánh dấu phiên bản và nối với dòng cũ
            n = len(dup) + 1
            old = [d for d in dup if d.startswith("RS-")]
            it["Reference ID liên quan"] = ", ".join(x for x in [it.get("Reference ID liên quan", "")] + old if x)
            it["Ghi chú / giới hạn"] = (f"Lần phân tích {n} ({today()}), lần trước: {', '.join(old)}. " + it.get("Ghi chú / giới hạn", "")).strip()
            dup = []
        if dup:
            raise Blocked(f"Nguồn này đã có trong 01 Research: {', '.join(dup)} (cùng nhóm kho). Bổ sung dòng cũ bằng `sheet update {dup[0]} …`; "
                          f"nếu là lần nghiên cứu mới (thời điểm khác, số liệu mới) thì thêm --lan-moi để ghi phiên bản mới nối với dòng cũ.")

    @staticmethod
    def _fingerprint(it):
        m = re.search(r"Mã tệp:\s*(\S+)", it.get("Ghi chú / giới hạn", ""))
        return m.group(1).rstrip(".,;") if m else ""

    def find_source(self, link="", fp="", nhom=None, batch=()):
        """ID dòng Research có cùng nguồn (link chuẩn hoá hoặc mã tệp), cùng nhóm kho nếu có."""
        key = norm_link(link) if link and not link.startswith("[") else ""
        out = []
        for r in list(self.rows("Research")) + list(batch):
            if nhom and r.get("Nhóm kho") != nhom:
                continue
            same = (key and norm_link(r.get("Link nguồn", "")) == key) or (fp and self._fingerprint(r) == fp)
            if same:
                out.append(r.get("Research ID") or "(dòng cùng lô)")
        return out

    def _prep_calendar(self, it, batch, confirm_no_strategy):
        in_batch = {x.get("Content ID"): x for x in batch}
        parent = it.get("Parent Content ID", "").strip()
        if parent:
            prow = self.find(parent, "Calendar") or in_batch.get(parent)
            if not ROOT_CT.fullmatch(parent) or not prow:
                raise SheetError(f"Parent Content ID phải là Content gốc có thật dạng CT-2611-001 (không thấy '{parent}').")
            if not it.get("Content ID"):
                code = SCHEMA["channel_codes"].get(it.get("Kênh chính", ""))
                if not code:
                    raise SheetError("Phiên bản theo kênh cần 'Kênh chính' hợp lệ hoặc truyền Content ID dạng CT-2611-001-FB")
                it["Content ID"] = f"{parent}-{code}"
            if not it["Content ID"].startswith(parent + "-"):
                raise SheetError(f"Content ID phiên bản phải bắt đầu bằng {parent}-")
            for c in ("Strategy ID", "Content Pillar"):
                if not it.get(c):
                    it[c] = prow.get(c, "")
        if it.get("Content ID") and (self.find(it["Content ID"], "Calendar") or it["Content ID"] in in_batch):
            raise SheetError(f"{it['Content ID']} đã tồn tại")
        # Strategy hợp lệ và đã duyệt — hoặc người dùng xác nhận chạy không qua Strategy
        st = self.strategy()["fields"]
        sid, sst = st.get("Strategy ID", ""), st.get("Trạng thái duyệt Strategy", "")
        if confirm_no_strategy:
            it["Ghi chú"] = ("Không qua Strategy (người dùng xác nhận định hướng). " + it.get("Ghi chú", "")).strip()
        else:
            if not sid or sst != "Đã duyệt":
                raise Blocked(f"Chưa có Strategy đã duyệt trong file kỳ {self.ky} (Strategy ID '{sid or 'trống'}', '{sst}'). "
                              f"Lập & duyệt Strategy trước, hoặc nếu người dùng muốn chạy không qua Strategy: thêm "
                              f"--xac-nhan-dinh-huong \"<lời người dùng xác nhận định hướng>\".")
            if it.get("Strategy ID") and it["Strategy ID"] != sid:
                raise Blocked(f"Strategy ID '{it['Strategy ID']}' không khớp Strategy đã duyệt của kỳ ({sid}).")
            it["Strategy ID"] = sid
            if st.get("Phiên bản") and not it.get("Phiên bản Strategy"):
                it["Phiên bản Strategy"] = st["Phiên bản"]
            pillars = {r.get("Content Pillar") for r in self.strategy()["table"]}
            if not it.get("Content Pillar") or it["Content Pillar"] not in pillars:
                raise Blocked(f"Content Pillar '{it.get('Content Pillar', '')}' không có trong kế hoạch Strategy ({', '.join(sorted(p for p in pillars if p)) or 'trống'}).")
            pairs = {(r.get("Content Pillar"), r.get("Kênh")) for r in self.strategy()["table"]}
            if not parent and (it["Content Pillar"], it.get("Kênh chính")) not in pairs:
                self.warnings.append(f"{it.get('Content ID') or 'Content mới'}: kênh '{it.get('Kênh chính')}' chưa có trong kế hoạch Pillar × Kênh — cột 'Đã lên lịch' của Strategy sẽ không đếm bài này.")
        for ref in re.findall(r"RS-(?:\d{4}-)?\d+", it.get("Idea / Research ID", "")):
            r = self.find(ref, "Research")
            if not r:
                raise SheetError(f"Không thấy {ref} trong 01 Research")
            if r.get("Nhóm kho") == "Cơ hội & Idea" and r.get("Trạng thái Research") != "Idea ưu tiên":
                raise Blocked(f"{ref} đang '{r.get('Trạng thái Research')}'. Chỉ lập lịch Idea người dùng đã chọn ưu tiên (gate KHO).")

    def _prep_production(self, it, batch, _):
        ct = it.get("Content ID", "").strip()
        _, row = self.get_row(ct, "Calendar")
        if row.get("Trạng thái duyệt Calendar") != "Đã duyệt":
            raise Blocked(f"{ct} chưa qua Duyệt 02 (Calendar đang '{row.get('Trạng thái duyệt Calendar')}').")
        kind = it.get("Loại nhiệm vụ") or ("Reformat" if row.get("Parent Content ID") else "Writing")
        it["Loại nhiệm vụ"] = kind
        if not it.get("Parent Content ID"):
            it["Parent Content ID"] = row.get("Parent Content ID", "")
        for c, src in (("Kênh", "Kênh chính"), ("Format", "Format gốc")):
            if not it.get(c):
                it[c] = row.get(src, "")
        it["Ngày giao"] = it.get("Ngày giao") or today()
        if kind in WRITING_TYPES:
            if row.get("Trạng thái Content") not in WRITABLE_CT:
                raise Blocked(f"{ct} đang '{row.get('Trạng thái Content')}' — phiếu viết chỉ tạo khi Content ở {', '.join(WRITABLE_CT)}.")
            old = self.tasks_of(ct, writing=True) + [x for x in batch if x.get("Content ID") == ct and x.get("Loại nhiệm vụ") in WRITING_TYPES]
            if old:
                raise SheetError(f"{ct} đã có phiếu viết {old[0].get('Task ID', '')} — sửa phiếu đó thay vì tạo mới.")
            it["Agent phụ trách"] = it.get("Agent phụ trách") or "Agent 01 – Content"
            it["Phiên bản"] = ver_fmt(1, "Bản nháp")
            it["Trạng thái duyệt chữ"] = "Chưa gửi"
            it["Trạng thái duyệt cuối"] = "Không áp dụng"
        else:
            if row.get("Trạng thái Content") not in ("Đã duyệt chữ", "Chờ sản xuất", "Đang sản xuất", "QA"):
                raise Blocked(f"{ct} đang '{row.get('Trạng thái Content')}'. Chỉ giao sản xuất khi chữ & Brief đã qua Duyệt 03.")
            w = self.tasks_of(ct, writing=True)
            if w:
                for c in ("Hook / Caption / Kịch bản", "Brief ảnh / video", "Link bản viết / kịch bản"):
                    if not it.get(c):
                        it[c] = w[0].get(c, "")
                wv = self.wver(ct)
                it["Phiên bản"] = ver_fmt(wv[2] or 1, "Đã bàn giao sản xuất")
            if not it.get("Agent phụ trách"):
                it["Agent phụ trách"] = "Agent 02 – Ảnh" if kind in IMG_TYPES else ("Agent 03 – Video" if kind in VID_TYPES else "Con người")
            it["Trạng thái duyệt chữ"] = "Không áp dụng"
            it["Trạng thái duyệt cuối"] = "Chưa gửi"
            if not it.get("Kết quả QA"):
                it["Kết quả QA"] = "Chưa kiểm"

    def _prep_distribution(self, it, batch, _):
        ct = it.get("Content ID", "")
        _, row = self.get_row(ct, "Calendar")
        if row.get("Trạng thái duyệt Calendar") != "Đã duyệt":
            raise Blocked(f"{ct} chưa qua Duyệt 02 — chưa lập kế hoạch đăng.")
        if it.get("Link bài đã đăng") or it.get("Ngày đăng thực tế"):
            raise Blocked("Link bài đã đăng chỉ ghi sau khi đăng thành công — dùng `sheet posted`.")
        for c, src in (("Kênh đăng", "Kênh chính"), ("Format", "Format gốc"), ("Parent Content ID", "Parent Content ID"),
                       ("Campaign / Hoạt động", "Campaign / Hoạt động"), ("Ngày đăng dự kiến", "Ngày đăng dự kiến")):
            if not it.get(c):
                it[c] = row.get(src, "")

    def _prep_performance(self, it, batch, _):
        ct = it.get("Content ID", "")
        _, row = self.get_row(ct, "Calendar")
        if row.get("Trạng thái Content") not in ("Đã đăng", "Đã đo"):
            raise Blocked(f"{ct} đang '{row.get('Trạng thái Content')}' — chỉ ghi kết quả cho bài đã đăng.")
        dis = it.pop("Distribution ID", "") if "Distribution ID" not in self.headers("Performance") else it.get("Distribution ID", "")
        if dis:
            d = self.find(dis, "Distribution")
            if not d or d.get("Content ID") != ct or d.get("Trạng thái đăng") != "Đã đăng":
                raise SheetError(f"{dis} không phải lần đăng đã đăng của {ct}.")
            it["Kênh"] = it.get("Kênh") or d.get("Kênh đăng", "")
            it["Link bài đăng"] = it.get("Link bài đăng") or d.get("Link bài đã đăng", "")
            it["Ngày đăng"] = it.get("Ngày đăng") or d.get("Ngày đăng thực tế", "")
            it["Organic / Paid"] = it.get("Organic / Paid") or d.get("Organic / Paid", "")
            if "Distribution ID" not in self.headers("Performance"):
                it["Ghi chú"] = (f"{dis}. " + it.get("Ghi chú", "")).strip()
        if not it.get("Mốc đo"):
            raise SheetError("Cần 'Mốc đo' (48 giờ | 7 ngày | 30 ngày | Theo kỳ | Khác)")
        it["Ngày đo"] = it.get("Ngày đo") or today()
        it["Content Pillar"] = it.get("Content Pillar") or row.get("Content Pillar", "")
        it["Angle / Hook"] = it.get("Angle / Hook") or row.get("Angle", "")

    # ------------------------------------------------------------ sửa dòng
    def update(self, rid, changes):
        tab, row = self.get_row(rid)
        if tab == "Strategy":
            raise SheetError("Strategy sửa bằng `sheet strategy set` / `sheet strategy plan`.")
        changes = {k: ("" if v is None else str(v)) for k, v in changes.items()}
        if self.idc(tab) in changes:
            raise SheetError("Không đổi ID.")
        st_cols = [c for c in changes if c in STATE_COLS.get(tab, []) or c in ("Trạng thái duyệt chữ", "Trạng thái duyệt cuối", "Số lượt sửa")]
        if st_cols:
            raise SheetError(f"Không sửa trực tiếp {', '.join(st_cols)}. Dùng `sheet move` hoặc `sheet approve`.")
        bad = guard_violations(changes)
        if bad:
            raise Blocked(f"Chỉ ghi qua `sheet approve`: {', '.join(bad)}")
        for c in TABS[tab].get("formula_columns", []):
            if c in changes:
                raise Blocked(f"'{c}' là cột công thức.")
        if tab == "Brief" and row.get("Trạng thái brief") not in ("Bản nháp", "Chờ chốt") and any(c != "Ghi chú" for c in changes):
            raise Blocked(f"{rid} đã chốt — muốn đổi phạm vi: `sheet move {rid} \"Bản nháp\" --note \"lý do\"` rồi chốt lại.")
        if tab == "Research" and row.get("Trạng thái Research") == "Idea ưu tiên":
            if any(c in changes for c in ("Cơ hội / Idea", "Topic / Hook / Angle / Format", "Insight / giả thuyết")):
                raise Blocked(f"{rid} là Idea người dùng đã chọn — không sửa nội dung Idea. Tạo Idea mới nếu cần.")
        if tab == "Calendar":
            if row.get("Trạng thái duyệt Calendar") in ("Chờ duyệt", "Đã duyệt"):
                bad = [c for c in changes if c in TABS["Calendar"]["locked_after_approval"]]
                if bad:
                    raise Blocked(f"{rid} đang '{row.get('Trạng thái duyệt Calendar')}' ở Calendar — không sửa âm thầm {', '.join(bad)}. "
                                  f"Đã duyệt: `sheet move {rid} \"Cần xem xét lại\" --note \"lý do\"` (chỉ khi chưa bắt đầu viết), sửa, rồi trình Duyệt 02 lại.")
            if row.get("Trạng thái Content") in REOPENABLE_CT + ("Đã đăng", "Đã đo") and "Hook đề xuất" in changes:
                raise Blocked(f"{rid} đã duyệt chữ — Hook không sửa âm thầm. Mở lại: `sheet move {rid} \"Cần sửa chữ\" --note \"…\"`.")
        if tab == "Production":
            text = [c for c in changes if c in TEXT_COLS]
            ctrow = self.find(row.get("Content ID"), "Calendar") or {}
            if text and row.get("Loại nhiệm vụ") in WRITING_TYPES and ctrow.get("Trạng thái Content") not in WRITABLE_CT:
                raise Blocked(f"{row.get('Content ID')} đang '{ctrow.get('Trạng thái Content')}' — bản viết chỉ sửa khi Content ở "
                              f"{', '.join(WRITABLE_CT)}. Đã duyệt thì mở lại: `sheet move {row.get('Content ID')} \"Cần sửa chữ\" --note \"lý do\"`.")
            if text and row.get("Loại nhiệm vụ") not in WRITING_TYPES and row.get("Trạng thái sản xuất") not in ("Chờ nhận việc", "Thiếu tư liệu", "Tạm dừng"):
                raise Blocked(f"{rid} đang '{row.get('Trạng thái sản xuất')}' — không đổi chữ/Brief khi agent sản xuất đang làm. "
                              f"Muốn đổi chữ thì mở lại Content ({row.get('Content ID')}) để duyệt lại.")
            if row.get("Trạng thái sản xuất") == "Hoàn thành" and "Link file hoàn chỉnh" in changes:
                raise Blocked(f"{rid} đã Hoàn thành — sửa sản phẩm qua Duyệt 04 (--decision sua --task {rid}).")
        if tab == "Distribution":
            if "Link bài đã đăng" in changes or "Ngày đăng thực tế" in changes:
                raise Blocked("Link/ngày đăng thực tế ghi bằng `sheet posted`.")
        if tab == "Production" and ("Phiên bản" in changes or tag_get(changes.get("Ghi chú", ""), "Phiên bản") not in ("", tag_get(row.get("Ghi chú", ""), "Phiên bản"))):
            raise Blocked("Phiên bản do lệnh tự quản (viết, trình duyệt, Duyệt 03, mở lại, đổi bản) — không sửa tay.")
        self._fold_meta(tab, changes, row.get(NOTE_COL.get(tab, "Ghi chú"), ""))
        self._write(tab, rid, changes)

    # ------------------------------------------------------------ chuyển trạng thái (agent được phép)
    def _pick_col(self, tab, new, col):
        if col:
            return col
        cands = [c for c in STATE_COLS.get(tab, []) if new in TABS[tab]["enums"].get(c, [])]
        if not cands:
            raise SheetError(f"'{new}' không phải trạng thái của {tab}.")
        if len(cands) > 1:
            raise SheetError(f"'{new}' có ở nhiều cột ({', '.join(cands)}) — thêm --cot \"<tên cột>\".")
        return cands[0]

    def move(self, rid, new, note="", col=None, keep_version=False):
        self._keep_version = keep_version
        tab, row = self.get_row(rid)
        col = self._pick_col(tab, new, col)
        cur = row.get(col, "")
        if new == cur:
            return f"{rid} đã ở '{cur}'"
        if tab == "Calendar" and col == "Trạng thái Content" and new == "Cần sửa chữ" and cur in REOPENABLE_CT:
            return self._reopen_text(rid, row, note)
        allowed = TABS[tab]["transitions"][col].get(cur, [])
        if new not in allowed:
            gates = [k for k, g in SCHEMA["gates"].items() if g["tab"] == tab and g["col"] == col and new in (g["duyet"], g["sua"])]
            hint = f" Đây là kết quả của điểm duyệt {', '.join(gates)} — chỉ `sheet approve` sau khi người dùng xác nhận." if gates else ""
            raise Blocked(f"{rid}: không chuyển '{cur or '(trống)'}' → '{new}' ({col}). Được phép: {', '.join(allowed) or '(không)'}.{hint}")
        extra, msg = {}, ""
        handler = getattr(self, f"_move_{tab.lower()}", None)
        if handler:
            r = handler(rid, row, col, cur, new, note, extra)
            if r:
                msg = r
        extra[col] = new
        if tab == "Strategy":
            extra["Ngày cập nhật"] = today()
            s = TABS["Strategy"]
            self.b.form_write(self.title(tab), s["label_col"], s["value_col"], self.col(tab, s["table_marker"]), self.to_actual(tab, extra))
            self.invalidate("Strategy")
        else:
            self._write(tab, rid, extra)
        if note:
            self.logged([], "Ghi chú chuyển bước", rid, "—", cur, new, "(agent)", note)
        return f"{rid}: {cur or '(trống)'} → {new}{msg}"

    def _move_brief(self, rid, row, col, cur, new, note, extra):
        if cur == "Đã chốt" and new == "Bản nháp" and not note:
            raise SheetError("Mở lại Brief đã chốt phải có --note lý do.")

    def _move_strategy(self, rid, row, col, cur, new, note, extra):
        if new == "Chờ duyệt":
            need = ["Strategy ID", "Kỳ triển khai", "Mục tiêu Content & KPI", "Nhóm khách ưu tiên", "Thông điệp chính của kỳ", "Kênh chủ lực & vai trò"]
            miss = [c for c in need if not str(row.get(c, "")).strip()]
            if miss:
                raise Blocked(f"Strategy thiếu: {', '.join(miss)}.")
            if not self.strategy()["table"]:
                raise Blocked("Strategy chưa có kế hoạch Pillar × Kênh (`sheet strategy plan`).")
        if new == "Cần xem xét lại" and not note:
            raise SheetError("Cần --note lý do xem xét lại Strategy.")

    def _move_calendar(self, rid, row, col, cur, new, note, extra):
        if col == "Trạng thái duyệt Calendar":
            if new == "Cần xem xét lại":
                if not note:
                    raise SheetError("Cần --note lý do.")
                if row.get("Trạng thái Content") not in ("", "Đã lên lịch", "Tạm hoãn"):
                    raise Blocked(f"{rid} đã bắt đầu viết ('{row.get('Trạng thái Content')}') — không đổi kế hoạch bài này; tạo Content mới hoặc mở lại chữ.")
            return
        if new == "Đang viết" and row.get("Trạng thái duyệt Calendar") != "Đã duyệt":
            raise Blocked(f"{rid} chưa (hoặc không còn) được duyệt ở Calendar.")
        if new == "Đang viết":
            for t in self.tasks_of(rid, writing=True):
                if t.get("Trạng thái sản xuất") in ("Chờ nhận việc", "Cần sửa", "Tạm dừng"):
                    self._write("Production", t["Task ID"], {"Trạng thái sản xuất": "Đang thực hiện"})
        if new == "Chờ duyệt chữ":
            w = self.tasks_of(rid, writing=True)
            if not w or not any(w[0].get(c) for c in ("Hook / Caption / Kịch bản", "Link bản viết / kịch bản")):
                raise Blocked(f"{rid} chưa có bản viết. Tạo phiếu viết: `sheet add Production --json '{{\"Content ID\":\"{rid}\",\"Hook / Caption / Kịch bản\":\"…\"}}'`.")
            self._write("Production", w[0]["Task ID"], {"Trạng thái sản xuất": "Đã xuất file thử"})
            self._write("Production", w[0]["Task ID"], {"Trạng thái duyệt chữ": "Chờ duyệt"})
            n, _, ap, t = self.wver(rid)
            self._set_ver(self.find(t["Task ID"], "Production"), ver_fmt(n, "Chờ duyệt", ap))
        if new == "Chờ sản xuất":
            if self.text_only(row):
                raise Blocked(f"{rid} là bài chỉ có chữ — không qua sản xuất. Trình Duyệt 04 trực tiếp.")
            if not self.tasks_of(rid, writing=False):
                raise Blocked(f"{rid} chưa có phiếu sản xuất. `sheet add Production --json '{{\"Content ID\":\"{rid}\",\"Loại nhiệm vụ\":\"Carousel\"}}'`")
        if new == "QA":
            if not any(t.get("Trạng thái sản xuất") in ("Đã xuất file thử", "Đạt QA", "Hoàn thành") for t in self.tasks_of(rid, writing=False)):
                raise Blocked(f"{rid} chưa có file sản phẩm nào để QA.")
        if new == "Chờ duyệt cuối":
            pts = self.tasks_of(rid, writing=False)
            undone = [t["Task ID"] for t in pts if t.get("Trạng thái sản xuất") != "Hoàn thành" or t.get("Kết quả QA") != "Đạt"]
            if not pts or undone:
                raise Blocked(f"{rid} chưa đủ sản phẩm: phiếu chưa Hoàn thành/Đạt QA: {', '.join(undone) or '(chưa có phiếu)'}")
            for t in pts:
                self._write("Production", t["Task ID"], {"Trạng thái duyệt cuối": "Chờ duyệt"})
        if new == "Đã đo":
            if not any(p.get("Content ID") == rid for p in self.rows("Performance")):
                raise Blocked(f"{rid} chưa có kết quả đo nào trong 06 Performance.")

    def _move_production(self, rid, row, col, cur, new, note, extra):
        if row.get("Loại nhiệm vụ") in WRITING_TYPES and new in ("Hoàn thành", "Đạt QA", "Cần sửa"):
            raise Blocked(f"{rid} là phiếu viết — kết quả do Duyệt 03 quyết định.")
        if row.get("Loại nhiệm vụ") not in WRITING_TYPES and cur == "Tạm dừng" and new in ("Chờ nhận việc", "Đang thực hiện"):
            self._check_task_version(rid, row, note)
        if cur == "Tạm dừng" and int(row.get("Số lượt sửa") or 0) >= LIMIT:
            raise Blocked(f"{rid} đã quá {LIMIT} lượt sửa — người phụ trách quyết định: `sheet approve {rid} --gate SX --decision duyet|sua --xac-nhan \"…\"`.")
        if new == "Cần sửa":
            if not note:
                raise SheetError("Cần --note nêu cụ thể phần phải sửa.")
            n = int(row.get("Số lượt sửa") or 0)
            if n >= LIMIT:
                self.logged([self.op("Production", rid, {"Trạng thái sản xuất": "Tạm dừng",
                                                         "Ghi chú": f"Quá {LIMIT} lượt sửa — chờ người phụ trách quyết định. {row.get('Ghi chú', '')}".strip()})],
                            "Giới hạn sửa", rid, "Dừng", cur, "Tạm dừng", "(agent)", note)
                raise Blocked(f"{rid} đã sửa {n} lượt (tối đa {LIMIT}). Đã chuyển 'Tạm dừng' — hỏi người phụ trách, rồi "
                              f"`sheet approve {rid} --gate SX --decision duyet|sua --xac-nhan \"…\"`.")
            extra["Số lượt sửa"] = str(n + 1)
            extra["Phản hồi sửa"] = note
            return f" (lượt sửa {n + 1}/{LIMIT})"
        if new == "Hoàn thành":
            if not row.get("Link file hoàn chỉnh"):
                raise Blocked(f"{rid} chưa có 'Link file hoàn chỉnh'.")
            if row.get("Kết quả QA") != "Đạt":
                raise Blocked(f"{rid}: 'Kết quả QA' phải là Đạt trước khi Hoàn thành (`sheet update {rid} \"Kết quả QA=Đạt\"`).")

    def _check_task_version(self, rid, row, note):
        """Phiếu ảnh/video tạm dừng vì chữ đang sửa: không tự chạy tiếp với bản cũ, không tự nhận bản mới."""
        wv = self.wver(row.get("Content ID"))
        if not wv:
            return
        n, st, ap, _ = wv
        tv = ver_parse(self.meta("Production", row, "Phiên bản"))
        k = tv[0] if tv else 1
        ct = self.find(row.get("Content ID"), "Calendar") or {}
        keep = getattr(self, "_keep_version", False)
        if ct.get("Trạng thái Content") in ("Đang viết", "Cần sửa chữ", "Chờ duyệt chữ") and not keep:
            raise Blocked(f"{rid} đang giữ bản V{k}; {row.get('Content ID')} đang sửa bản V{n} (chưa duyệt). Chờ Duyệt 03 bản mới rồi `sheet doi-ban {rid}`, "
                          f"hoặc nếu người dùng muốn làm tiếp bằng bản V{k}: thêm --giu-ban --note \"<lời người dùng>\".")
        if ap > k and not keep:
            raise Blocked(f"{rid} đang giữ bản V{k}, đã có bản duyệt mới V{ap}. Nhận bản mới: `sheet doi-ban {rid}` — "
                          f"hoặc giữ V{k} (người dùng quyết): thêm --giu-ban --note \"<lời người dùng>\".")
        if keep:
            if not note:
                raise SheetError("--giu-ban cần --note ghi lời người dùng cho phép làm tiếp bằng bản cũ.")
            self.logged([], "Phiên bản", rid, f"Tiếp tục sản xuất bằng V{k}", "Tạm dừng", "", "(agent)", note)

    def _reopen_text(self, rid, row, note):
        if not note:
            raise SheetError("Mở lại nội dung đã duyệt phải có --note lý do.")
        ops, touched, snap = [], [], ""
        wv = self.wver(rid)
        for t in self.tasks_of(rid):
            if t.get("Loại nhiệm vụ") in WRITING_TYPES:
                n, _, ap, _ = wv
                ch = {"Trạng thái duyệt chữ": "Cần sửa", "Trạng thái sản xuất": "Cần sửa",
                      "Phản hồi sửa": note, "Số lượt sửa": str(int(t.get("Số lượt sửa") or 0) + 1)}
                ch.update(self._fold_meta("Production", {"Phiên bản": ver_fmt(n + 1, "Đang chỉnh sửa", ap or n)}, t.get("Ghi chú", "")))
                ops.append(self.op("Production", t["Task ID"], ch))
                snap = self._snapshot(t, ap or n, "Đã duyệt")
            else:
                ops.append(self.op("Production", t["Task ID"], {"Trạng thái sản xuất": "Tạm dừng", "Trạng thái duyệt cuối": "Chưa gửi",
                                                                 "Ghi chú": f"Chữ đang sửa — chờ bản duyệt mới. {t.get('Ghi chú', '')}".strip()}))
                touched.append(t["Task ID"])
        ops.append(self.op("Calendar", rid, {"Trạng thái Content": "Cần sửa chữ"}))
        self.logged(ops, "Mở lại", rid, "Quay lại sửa chữ", row.get("Trạng thái Content"), "Cần sửa chữ", "(agent)", note, snapshot=snap)
        extra = f" Phiếu sản xuất tạm dừng (vẫn giữ bản V{wv[2] or wv[0]}): {', '.join(touched)}." if touched else ""
        return (f"{rid}: {row.get('Trạng thái Content')} → Cần sửa chữ. Bản đã duyệt V{wv[2] or wv[0]} đã lưu ở _Log duyệt; đang soạn V{wv[0] + 1}.{extra} "
                f"Sửa xong phải trình Duyệt 03 lại.")
