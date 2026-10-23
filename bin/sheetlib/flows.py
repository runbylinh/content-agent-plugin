"""Điểm duyệt, Strategy, đăng bài, trạng thái tổng, truy vết, kiểm tra cấu trúc."""
import difflib
import json
import re
from datetime import date, timedelta

from .common import SCHEMA, TABS, GATES, FORM_OPTIONAL, Blocked, SheetError, ID_FIND, today, tab_of, now, ver_fmt
from .engine import Engine, WRITING_TYPES, LIMIT
from .planning import PlanningMixin
from .ke_hoach import KeHoachMixin
from .writing import WritingMixin


class Flows(KeHoachMixin, PlanningMixin, WritingMixin, Engine):
    # ============================================================ điểm duyệt
    def approve(self, rid, gate, decision, confirm, note="", by="", tasks=None, items=None):
        if gate not in GATES:
            raise SheetError(f"Điểm duyệt không hợp lệ: {gate}. Có: {', '.join(GATES)}")
        decision = {"khong-chon": "sua"}.get(decision, decision)
        if decision not in ("duyet", "sua"):
            raise SheetError("--decision phải là duyet | sua (KHO: duyet | khong-chon)")
        if not confirm or len(confirm.strip()) < 2:
            raise Blocked("Thiếu --xac-nhan: chép lại lời xác nhận của người dùng trong chat. Không có xác nhận thì KHÔNG duyệt.")
        g = GATES[gate]
        if self.cfg.get("che_do_duyet") == "tren-sheet" and gate in ("01", "02", "03", "04"):
            col = {"01": "Trạng thái duyệt Strategy (02 Strategy)", "02": "Trạng thái duyệt Calendar (03 Calendar)",
                   "03": "Trạng thái duyệt chữ (phiếu viết, 04 Production)", "04": "Trạng thái duyệt cuối (04 Production)"}[gate]
            if decision == "duyet":
                raise Blocked(f"Workspace đang ở chế độ DUYỆT TRÊN SHEETS: agent không được ghi duyệt. Nhờ người dùng tự chọn 'Đã duyệt' ở cột {col} "
                              f"trong Google Sheets, rồi chạy `sheet sync`.")
        by = by or self.cfg.get("nguoi_duyet", "")
        if gate == "02":
            return self._approve_calendar(rid, decision, confirm, note, by, items or [])
        tab, row = self.get_row(rid)
        if tab != g["tab"]:
            raise SheetError(f"{g['label']} áp dụng cho tab {self.title(g['tab'])}, không phải {rid}.")
        cur = row.get(g["col"], "")
        allowed = list(g["from"])
        if gate == "04" and self.text_only(row):
            allowed += g["from_text_only"]
        if cur not in allowed:
            raise Blocked(f"{rid} đang '{cur}' — {g['label']} chỉ áp dụng khi ở: {', '.join(allowed)}")
        new = g[decision]
        main = {g["col"]: new}
        if g.get("who"):
            main[g["who"]] = by or "(người dùng)"
            main[g["when"]] = today()
        ops, msgs = [], [f"{g['label']}: {rid} {cur} → {new}"]

        if gate == "KHO" and row.get("Nhóm kho") != "Cơ hội & Idea":
            raise SheetError(f"{rid} thuộc '{row.get('Nhóm kho')}' — gate KHO chỉ chọn dòng 'Cơ hội & Idea'.")
        if gate == "BRIEF" and decision == "sua" and note:
            main["Ghi chú"] = note
        if gate == "01":
            main["Ngày cập nhật"] = today()
        if gate == "03":
            ws = self.tasks_of(rid, writing=True)
            if not ws:
                raise SheetError(f"{rid} không có phiếu viết.")
            n, _, ap, _ = self.wver(rid)
            for t in ws:
                if decision == "duyet":
                    ch = {"Trạng thái duyệt chữ": "Đã duyệt", "Người duyệt chữ": by or "(người dùng)",
                          "Ngày duyệt chữ": today(), "Trạng thái sản xuất": "Hoàn thành"}
                    ch.update(self._fold_meta("Production", {"Phiên bản": ver_fmt(n, "Đã duyệt")}, t.get("Ghi chú", "")))
                    snap = self._snapshot(t, n, "Đã duyệt")
                    msgs.append(f"Bản viết V{n} đã duyệt và lưu ở _Log duyệt." + (f" Phiếu sản xuất đang giữ bản cũ: chạy `sheet doi-ban <TASK>` để nhận V{n}." if ap and ap < n and self.tasks_of(rid, writing=False) else ""))
                else:
                    if not note:
                        raise SheetError("Duyệt 03 – sửa: cần --note nêu phần phải sửa.")
                    ch = {"Trạng thái duyệt chữ": "Cần sửa", "Trạng thái sản xuất": "Cần sửa",
                          "Phản hồi sửa": note, "Số lượt sửa": str(int(t.get("Số lượt sửa") or 0) + 1)}
                    ch.update(self._fold_meta("Production", {"Phiên bản": ver_fmt(n + 1, "Đang chỉnh sửa", ap)}, t.get("Ghi chú", "")))
                    snap = self._snapshot(t, n, "Cần sửa")
                    msgs.append(f"Bản V{n} (bị yêu cầu sửa) đã lưu; đang soạn V{n + 1}.")
                ops.append(self.op("Production", t["Task ID"], ch))
        if gate == "04":
            pts = self.tasks_of(rid, writing=False)
            if decision == "duyet":
                for t in (pts or self.tasks_of(rid, writing=True)):
                    ops.append(self.op("Production", t["Task ID"], {"Trạng thái duyệt cuối": "Đã duyệt", "Người duyệt cuối": by or "(người dùng)",
                                                                     "Ngày duyệt cuối": today()}))
            else:
                if not pts:
                    raise SheetError("Bài chỉ chữ cần sửa: `sheet move <CT> \"Cần sửa chữ\" --note \"…\"` (mở lại chữ).")
                if not tasks:
                    raise SheetError("Duyệt 04 – sửa: cần --task TASK-… chỉ rõ phiếu phải sửa.")
                ids = {t["Task ID"]: t for t in pts}
                for tid in tasks:
                    if tid not in ids:
                        raise SheetError(f"{tid} không phải phiếu sản xuất của {rid}.")
                    t = ids[tid]
                    n = int(t.get("Số lượt sửa") or 0)
                    stop = n >= LIMIT
                    ops.append(self.op("Production", tid, {"Trạng thái duyệt cuối": "Cần sửa", "Phản hồi sửa": note,
                                                           "Trạng thái sản xuất": "Tạm dừng" if stop else "Cần sửa",
                                                           "Số lượt sửa": str(n if stop else n + 1)}))
                    msgs.append(f"{tid}: " + (f"đã {n} lượt sửa — Tạm dừng, cần người phụ trách quyết định (gate SX)" if stop else f"Cần sửa (lượt {n + 1}/{LIMIT})"))
        if gate == "SX":
            if int(row.get("Số lượt sửa") or 0) < LIMIT:
                raise Blocked(f"{rid} chưa chạm giới hạn {LIMIT} lượt sửa — không cần gate SX.")
            if decision == "duyet":
                if not row.get("Link file hoàn chỉnh"):
                    raise Blocked(f"{rid} chưa có 'Link file hoàn chỉnh'.")
                main["Kết quả QA"] = "Đạt"
            else:
                main["Số lượt sửa"] = "0"
        ops.insert(0, self.op(tab, rid, main))
        verdict = "Duyệt" if decision == "duyet" else ("Không chọn" if gate == "KHO" else "Yêu cầu sửa")
        self.logged(ops, gate, rid, verdict, cur, new, confirm.strip(), note, by, snapshot=snap if gate == "03" else "")
        return "\n".join(msgs)

    def _approve_calendar(self, rid, decision, confirm, note, by, items):
        """Duyệt 02: rid là Strategy ID (duyệt cả lịch / một nhóm --items) hoặc một Content ID."""
        st = self.strategy()["fields"]
        if rid.startswith("ST-"):
            if rid != st.get("Strategy ID"):
                raise SheetError(f"Strategy của kỳ là {st.get('Strategy ID') or '(chưa có)'}.")
            pool = [r for r in self.rows("Calendar") if r.get("Trạng thái duyệt Calendar") == "Chờ duyệt"]
        else:
            pool = [r for r in self.rows("Calendar") if r["Content ID"] == rid or r.get("Parent Content ID") == rid]
            items = items or [rid]
        if items:
            pool = [r for r in pool if r["Content ID"] in items or r.get("Parent Content ID") in items]
        not_ready = [r["Content ID"] for r in pool if r.get("Trạng thái duyệt Calendar") != "Chờ duyệt"]
        if not_ready:
            raise Blocked(f"Chưa trình duyệt (không ở 'Chờ duyệt'): {', '.join(not_ready)}. `sheet move <CT> \"Chờ duyệt\"` trước.")
        if not pool:
            raise Blocked("Không có Content nào đang 'Chờ duyệt' khớp yêu cầu.")
        no_st = [r["Content ID"] for r in pool if not r.get("Strategy ID")]
        if decision == "duyet" and st.get("Trạng thái duyệt Strategy") != "Đã duyệt" and len(no_st) < len(pool):
            raise Blocked(f"Strategy {st.get('Strategy ID')} đang '{st.get('Trạng thái duyệt Strategy')}' — Duyệt 01 trước khi duyệt Calendar.")
        if decision == "sua" and not note:
            raise SheetError("Duyệt 02 – sửa: cần --note.")
        ops = []
        for r in pool:
            if decision == "duyet":
                ch = {"Trạng thái duyệt Calendar": "Đã duyệt", "Người duyệt Calendar": by or "(người dùng)", "Ngày duyệt Calendar": today()}
                if not r.get("Trạng thái Content"):
                    ch["Trạng thái Content"] = "Đã lên lịch"
            else:
                ch = {"Trạng thái duyệt Calendar": "Cần chỉnh sửa", "Ghi chú": f"Phản hồi Duyệt 02: {note}. {r.get('Ghi chú', '')}".strip()}
            ops.append(self.op("Calendar", r["Content ID"], ch))
        ids = [r["Content ID"] for r in pool]
        self.logged(ops, "02", rid if not items else ",".join(ids), "Duyệt" if decision == "duyet" else "Yêu cầu sửa",
                    "Chờ duyệt", "Đã duyệt" if decision == "duyet" else "Cần chỉnh sửa", confirm.strip(), note, by)
        left = sum(1 for r in self.rows("Calendar") if r.get("Trạng thái duyệt Calendar") == "Chờ duyệt")
        out = f"Duyệt 02 · Calendar: {len(ids)} Content → {'Đã duyệt (Đã lên lịch)' if decision == 'duyet' else 'Cần chỉnh sửa'}: {', '.join(ids)}"
        return out + (f"\nCòn {left} Content chờ duyệt." if left else "")

    def request(self, item, confirm, by=""):
        """Viết bài riêng theo yêu cầu trực tiếp của người dùng — không cần Strategy/Calendar."""
        if not confirm or len(confirm.strip()) < 2:
            raise Blocked("Thiếu --xac-nhan: chép lại yêu cầu của người dùng.")
        item = dict(item)
        item["Ghi chú"] = ("Yêu cầu riêng. " + item.get("Ghi chú", "")).strip()
        st = self.strategy()["fields"]
        if st.get("Trạng thái duyệt Strategy") == "Đã duyệt" and item.get("Content Pillar") in {r.get("Content Pillar") for r in self.strategy()["table"]}:
            rid = self.add("Calendar", [item])[0]
        else:
            item.pop("Strategy ID", None)
            rid = self.add_raw_calendar(item)
        self.logged([self.op("Calendar", rid, {"Trạng thái duyệt Calendar": "Đã duyệt", "Người duyệt Calendar": by or "(yêu cầu trực tiếp)",
                                               "Ngày duyệt Calendar": today(), "Trạng thái Content": "Đã lên lịch"})],
                    "Yêu cầu riêng", rid, "Người dùng giao viết", "Bản nháp", "Đã lên lịch", confirm.strip(), by=by)
        return rid

    def add_raw_calendar(self, item):
        # Yêu cầu riêng ngoài Strategy: bỏ kiểm Strategy, vẫn kiểm Idea và ID
        self._skip_strategy = True
        try:
            item = dict(item)
            item.setdefault("Trạng thái duyệt Calendar", "Bản nháp")
            return self._append_calendar_no_strategy(item)
        finally:
            self._skip_strategy = False

    def _append_calendar_no_strategy(self, it):
        spec = TABS["Calendar"]
        for c, v in spec["initial"].items():
            it.setdefault(c, v)
        for ref in re.findall(r"RS-(?:\d{4}-)?\d+", it.get("Idea / Research ID", "")):
            r = self.find(ref, "Research")
            if not r:
                raise SheetError(f"Không thấy {ref}")
        ids = self.b.append(self.title("Calendar"), self.col("Calendar", "Content ID"), [self.to_actual("Calendar", it)],
                            self.prefix("Calendar"), spec["id_width"])
        self.invalidate("Calendar")
        return ids[0]

    # ============================================================ Strategy (biểu mẫu)
    def _strategy_editable(self):
        st = self.strategy()["fields"]
        cur = st.get("Trạng thái duyệt Strategy", "Bản nháp")
        if cur not in ("Bản nháp", "Cần chỉnh sửa"):
            raise Blocked(f"Strategy {st.get('Strategy ID')} đang '{cur}' — không sửa âm thầm. "
                          f"Đã duyệt muốn đổi: `sheet strategy revise --note \"lý do\"` (giữ ID, tăng phiên bản, trình duyệt lại).")
        return st

    def strategy_set(self, values):
        self._strategy_editable()
        s = TABS["Strategy"]
        values = {k: ("" if v is None else str(v)) for k, v in values.items()}
        bad = [k for k in values if k in s["formula_fields"] or k in (s["status_col"], "Người duyệt", "Ngày duyệt", "Phiên bản")]
        if bad:
            raise Blocked(f"Không ghi: {', '.join(bad)} (công thức / trạng thái / do hệ thống quản lý).")
        if "Strategy ID" in values and not re.fullmatch(r"ST-\d{4}", values["Strategy ID"]):
            raise SheetError("Strategy ID dạng ST-YYMM, ví dụ ST-2611 (năm 26, tháng 11).")
        cur = self.strategy()["fields"]
        for opt, (host, mark) in FORM_OPTIONAL.items():
            if opt in values and opt not in cur:
                base = values.get(host, cur.get(host, "")) or ""
                base = base.split("\n" + mark)[0].split(mark)[0].rstrip()
                values[host] = (base + ("\n" if base else "") + f"{mark} {values.pop(opt)}").strip()
        values["Ngày cập nhật"] = today()
        self.b.form_write(self.title("Strategy"), s["label_col"], s["value_col"], self.col("Strategy", s["table_marker"]),
                          self.to_actual("Strategy", values))
        self.invalidate("Strategy")

    def strategy_plan(self, rows):
        self._strategy_editable()
        s = TABS["Strategy"]
        for r in rows:
            bad = [k for k in r if k in s["table_formula_columns"]]
            if bad:
                raise Blocked(f"Cột công thức, không ghi: {', '.join(bad)}")
            unknown = [k for k in r if k not in s["table_columns"]]
            if unknown:
                raise SheetError(f"Bảng kế hoạch không có cột: {', '.join(unknown)}")
        table = [self.to_actual("Strategy", {k: ("" if v is None else str(v)) for k, v in r.items()}) for r in rows]
        self.b.form_write(self.title("Strategy"), s["label_col"], s["value_col"], self.col("Strategy", s["table_marker"]),
                          self.to_actual("Strategy", {"Ngày cập nhật": today()}), table)
        self.invalidate("Strategy")

    def strategy_revise(self, note, major=False):
        if not note:
            raise SheetError("Cần --note lý do điều chỉnh.")
        st = self.strategy()
        f = st["fields"]
        cur = f.get("Trạng thái duyệt Strategy")
        if cur not in ("Đã duyệt", "Cần xem xét lại"):
            raise Blocked(f"Strategy đang '{cur}' — sửa trực tiếp bằng `sheet strategy set`, không cần tạo phiên bản.")
        m = re.match(r"v?(\d+)\.(\d+)", f.get("Phiên bản") or "v1.0")
        a, b = (int(m.group(1)), int(m.group(2))) if m else (1, 0)
        ver = f"v{a + 1}.0" if major else f"v{a}.{b + 1}"
        snap = json.dumps({"fields": {k: v for k, v in f.items() if k}, "plan": st["table"]}, ensure_ascii=False)
        self.logged([self.op("Strategy", f.get("Strategy ID"), {"Phiên bản": ver, "Trạng thái duyệt Strategy": "Bản nháp",
                                                                "Người duyệt": "", "Ngày duyệt": "", "Ngày cập nhật": today()})],
                    "Điều chỉnh Strategy", f.get("Strategy ID"), f"Tạo phiên bản {ver}", cur, "Bản nháp", "(agent)", note,
                    snapshot=snap[:45000])
        return f"{f.get('Strategy ID')}: {f.get('Phiên bản')} → {ver} (Bản nháp). Bản cũ đã lưu ở _Log duyệt. Sửa xong trình Duyệt 01 lại."

    # ============================================================ đăng bài & đo
    def posted(self, ct, link, kenh=None, dis=None, organic="", who="", when=""):
        _, row = self.get_row(ct, "Calendar")
        if row.get("Trạng thái Content") not in ("Chờ đăng", "Đã đăng", "Đã đo"):
            raise Blocked(f"{ct} đang '{row.get('Trạng thái Content')}' — chỉ ghi đã đăng sau Duyệt 04.")
        kenh = kenh or row.get("Kênh chính", "")
        if dis:
            d = self.find(dis, "Distribution")
            if not d or d.get("Content ID") != ct:
                raise SheetError(f"{dis} không thuộc {ct}.")
        else:
            cands = [d for d in self.rows("Distribution") if d.get("Content ID") == ct and d.get("Kênh đăng") == kenh
                     and d.get("Trạng thái đăng") in ("Chờ đăng", "Đã lên lịch", "Lỗi đăng")]
            dis = cands[0]["Distribution ID"] if cands else self.add("Distribution", [{"Content ID": ct, "Kênh đăng": kenh}])[0]
            d = self.find(dis, "Distribution")
        if d.get("Trạng thái đăng") in ("Đã đăng", "Hủy đăng"):
            raise Blocked(f"{dis} đang '{d.get('Trạng thái đăng')}'. Lần đăng mới → bỏ --dis để tạo dòng Distribution mới.")
        files = [t.get("Link file hoàn chỉnh") or t.get("Link bản viết / kịch bản") for t in self.tasks_of(ct)]
        ch = {"Trạng thái đăng": "Đã đăng", "Link bài đã đăng": link, "Ngày đăng thực tế": when or today()}
        if organic:
            ch["Organic / Paid"] = organic
        if who:
            ch["Người / công cụ đăng"] = who
        if not d.get("Link nội dung đã duyệt") and any(files):
            ch["Link nội dung đã duyệt"] = ", ".join(f for f in files if f)
        self._write("Distribution", dis, ch)
        msg = [f"{dis}: {ct} đã đăng trên {kenh}."]
        if row.get("Trạng thái Content") == "Chờ đăng":
            self._write("Calendar", ct, {"Trạng thái Content": "Đã đăng"})
            msg.append(f"{ct}: Chờ đăng → Đã đăng.")
        d0 = date.fromisoformat((when or today())[:10])
        msg.append(f"Mốc đo: 48 giờ ({(d0 + timedelta(days=2)).isoformat()}), 7 ngày ({(d0 + timedelta(days=7)).isoformat()}).")
        return "\n".join(msg)

    def doc(self, task, text, name=None):
        _, t = self.get_row(task, "Production")
        url = self.b.create_doc(name or f"{t.get('Content ID')} – {t.get('Loại nhiệm vụ')} – {task}", text)
        self.update(task, {"Link bản viết / kịch bản": url})
        return url

    # ============================================================ Brief nhanh (phân tích tham khảo, nghiên cứu một kênh…)
    def quick_brief(self, item, confirm, by=""):
        """Yêu cầu trực tiếp của người dùng đã nêu rõ phạm vi (phân tích video này / nghiên cứu kênh này)
        → tạo Brief và chốt luôn, lời yêu cầu của người dùng là lời xác nhận phạm vi. Ghi nhật ký."""
        if not confirm or len(confirm.strip()) < 2:
            raise Blocked("Thiếu --xac-nhan: chép lại yêu cầu của người dùng (đó là phạm vi đã được người dùng nêu).")
        need = ["Mục tiêu đợt research", "Nhánh 1 – Kênh × Keyword (tiếng nói khách hàng)", "Nhánh 2 – Đối thủ, Creator × Keyword"]
        if not any(item.get(c) for c in need[1:]) or not item.get(need[0]):
            raise SheetError("Brief nhanh cần 'Mục tiêu đợt research' và ít nhất một cột Nhánh 1 / Nhánh 2 ghi đúng phạm vi người dùng giao.")
        item = dict(item)
        item["Ghi chú"] = ("Brief nhanh — phạm vi theo yêu cầu trực tiếp. " + item.get("Ghi chú", "")).strip()
        bid = self.add("Brief", [item])[0]
        self.logged([self.op("Brief", bid, {"Trạng thái brief": "Đã chốt", "Người chốt": by or "(yêu cầu trực tiếp)", "Ngày chốt": today()})],
                    "BRIEF", bid, "Chốt theo yêu cầu trực tiếp", "Bản nháp", "Đã chốt", confirm.strip(), by=by)
        return bid

    # ============================================================ chuyển dòng sang file tháng mới
    def carry_over(self, src_ky, ids, confirm):
        """Theo quy ước file mẫu: Research còn dùng được và bài chưa đăng chuyển sang file tháng mới, GIỮ ID cũ."""
        if not confirm or len(confirm.strip()) < 2:
            raise Blocked("Thiếu --xac-nhan: người dùng chọn những dòng nào chuyển sang tháng mới.")
        if src_ky == self.ky:
            raise SheetError("Kỳ nguồn trùng kỳ đang làm.")
        src = Flows(self.ws, src_ky)
        label = f"T{src_ky[2:]}/{src_ky[:2]}" if re.fullmatch(r"\d{4}", src_ky) else src_ky
        st = self.strategy()["fields"].get("Strategy ID", "")
        ops, done, skipped = [], [], []
        extra_tasks = []
        for rid in ids:
            tab, row = src.get_row(rid)
            if tab not in ("Research", "Calendar"):
                raise SheetError(f"{rid}: chỉ chuyển dòng 01 Research và 03 Calendar (phiếu việc đi kèm bài tự chuyển theo).")
            if self.find(rid, tab):
                skipped.append(f"{rid} (đã có ở kỳ {self.ky})")
                continue
            row = {k: v for k, v in row.items() if k != "_row"}
            if tab == "Calendar":
                if row.get("Trạng thái Content") in ("Đã đăng", "Đã đo"):
                    skipped.append(f"{rid} (đã đăng — đo tiếp ở file {label})")
                    continue
                row["Strategy ID"] = st
                extra_tasks += [{k: v for k, v in t.items() if k != "_row"} for t in src.tasks_of(rid) if not self.find(t["Task ID"], "Production")]
            keep = set(self.headers(tab))
            row = {k: v for k, v in row.items() if k in keep}
            note_col = "Ghi chú / giới hạn" if tab == "Research" else "Ghi chú"
            row[note_col] = (f"Chuyển từ {label}. " + row.get(note_col, "")).strip()
            ops.append({"title": self.title(tab), "id_col": self.col(tab, self.idc(tab)), "append": [self.to_actual(tab, row)]})
            done.append(rid)
        if extra_tasks:
            keep = set(self.headers("Production"))
            ops.append({"title": self.title("Production"), "id_col": self.col("Production", "Task ID"),
                        "append": [self.to_actual("Production", {k: v for k, v in t.items() if k in keep}) for t in extra_tasks]})
        if ops:
            self.logged(ops, "Chuyển kỳ", ", ".join(done), f"Chuyển từ kỳ {src_ky}", src_ky, self.ky, confirm.strip(),
                        note=f"Kèm phiếu: {', '.join(t['Task ID'] for t in extra_tasks)}" if extra_tasks else "")
        msg = f"Đã chuyển {len(done)} dòng từ kỳ {src_ky} sang kỳ {self.ky} (giữ ID cũ): {', '.join(done) or '—'}"
        if extra_tasks:
            msg += f"\nKèm {len(extra_tasks)} phiếu việc: {', '.join(t['Task ID'] for t in extra_tasks)}"
        if skipped:
            msg += f"\nBỏ qua: {', '.join(skipped)}"
        if done and not st:
            msg += "\nLưu ý: kỳ mới chưa có Strategy ID — bài chuyển sang để trống Strategy ID, cập nhật sau khi lập Strategy."
        return msg

    def upload(self, path, folder="06 Content tham khảo"):
        return self.b.upload(path, folder)

    # ============================================================ người dùng duyệt trực tiếp trên Sheets
    def sync(self):
        """Người dùng tự chọn "Đã duyệt" trong dropdown của Sheets (agent không ghi được giá trị này) → áp dụng bước kế tiếp."""
        done = []
        HUMAN = "(người dùng duyệt trực tiếp trên Sheets)"
        for r in self._safe("Calendar"):
            cid, s = r["Content ID"], r.get("Trạng thái Content", "")
            if r.get("Trạng thái duyệt Calendar") == "Đã duyệt" and not s:
                self._write("Calendar", cid, {"Trạng thái Content": "Đã lên lịch"})
                done.append(f"{cid}: lịch đã duyệt trên Sheets → Đã lên lịch")
                continue
            ws = self.tasks_of(cid, writing=True)
            if s == "Chờ duyệt chữ" and ws and all(t.get("Trạng thái duyệt chữ") == "Đã duyệt" for t in ws):
                ops = [self.op("Production", t["Task ID"], {"Trạng thái sản xuất": "Hoàn thành"}) for t in ws]
                ops.append(self.op("Calendar", cid, {"Trạng thái Content": "Đã duyệt chữ"}))
                self.logged(ops, "03", cid, "Duyệt (trên Sheets)", s, "Đã duyệt chữ", HUMAN, by=ws[0].get("Người duyệt chữ", ""))
                done.append(f"{cid}: chữ đã duyệt trên Sheets → Đã duyệt chữ")
            pts = self.tasks_of(cid, writing=False) or (ws if self.text_only(r) else [])
            if s in ("Chờ duyệt cuối",) + (("Đã duyệt chữ",) if self.text_only(r) else ()) and pts and \
                    all(t.get("Trạng thái duyệt cuối") == "Đã duyệt" for t in pts):
                self.logged([self.op("Calendar", cid, {"Trạng thái Content": "Chờ đăng"})], "04", cid, "Duyệt (trên Sheets)", s, "Chờ đăng", HUMAN,
                            by=pts[0].get("Người duyệt cuối", ""))
                done.append(f"{cid}: sản phẩm cuối đã duyệt trên Sheets → Chờ đăng")
        return done

    # ============================================================ tổng quan
    def status(self):
        out, wait = {}, []
        for tab in ("Brief", "Research", "Calendar", "Production", "Distribution", "Performance"):
            try:
                rows = self.rows(tab)
            except SheetError as e:
                wait.append(f"⚠ {self.title(tab)}: {e}")
                continue
            spec = TABS[tab]
            cols = list(spec.get("transitions", {}).keys()) or [None]
            for c in cols:
                key = f"{tab} · {c}" if c else tab
                if c:
                    cnt = {}
                    for r in rows:
                        cnt[r.get(c) or "(trống)"] = cnt.get(r.get(c) or "(trống)", 0) + 1
                    out[key] = cnt
                else:
                    out[key] = {"(số dòng)": len(rows)}
        try:
            st = self.strategy()["fields"]
            out["Strategy"] = {f"{st.get('Strategy ID') or '(chưa đặt ID)'} {st.get('Phiên bản', '')}": st.get("Trạng thái duyệt Strategy")}
            s = st.get("Trạng thái duyệt Strategy")
            if s == "Chờ duyệt":
                wait.append(f"Bạn: Duyệt 01 Strategy {st.get('Strategy ID')}")
            elif s == "Cần xem xét lại":
                wait.append(f"Bạn: Strategy {st.get('Strategy ID')} cần xem xét lại")
            elif s in ("Bản nháp", "Cần chỉnh sửa"):
                wait.append(f"Agent: hoàn thiện Strategy kỳ {self.ky} ({s}) — /content-agent:strategy")
        except SheetError as e:
            wait.append(f"⚠ {self.title('Strategy')}: {e}")
        for r in self._safe("Brief"):
            if r.get("Trạng thái brief") in ("Bản nháp", "Chờ chốt"):
                wait.append(f"Bạn: chốt Research Brief {r['Brief ID']}")
        n = sum(1 for r in self._safe("Research") if r.get("Trạng thái Research") == "Idea đề xuất")
        if n:
            wait.append(f"Bạn: xem {n} Idea đề xuất và chọn Idea ưu tiên (gate KHO)")
        cal = self._safe("Calendar")
        n = sum(1 for r in cal if r.get("Trạng thái duyệt Calendar") == "Chờ duyệt")
        if n:
            wait.append(f"Bạn: Duyệt 02 cho {n} Content đang chờ duyệt lịch")
        for r in cal:
            s, cid = r.get("Trạng thái Content"), r["Content ID"]
            if s == "Chờ duyệt chữ":
                wait.append(f"Bạn: Duyệt 03 (chữ & Brief) {cid}")
            elif s == "Chờ duyệt cuối" or (s == "Đã duyệt chữ" and self.text_only(r)):
                wait.append(f"Bạn: Duyệt 04 (sản phẩm cuối) {cid}")
            elif s == "Chờ đăng":
                wait.append(f"Người đăng: đăng {cid} rồi gửi link (`sheet posted`)")
        nw = sum(1 for r in cal if r.get("Trạng thái Content") in ("Đã lên lịch", "Cần sửa chữ"))
        npd = sum(1 for r in cal if r.get("Trạng thái Content") == "Đã duyệt chữ" and not self.text_only(r))
        if nw:
            wait.append(f"Agent: viết {nw} Content đã lên lịch / cần sửa chữ (/content-agent:write)")
        if npd:
            wait.append(f"Agent: giao sản xuất {npd} Content đã duyệt chữ (/content-agent:produce)")
        for t in self._safe("Production"):
            s = t.get("Trạng thái sản xuất")
            if s in ("Thiếu tư liệu", "Tạm dừng", "Cần sửa"):
                wait.append(f"{t['Task ID']} ({t.get('Content ID')}): {s}")
        perf = self._safe("Performance")
        for d in self._safe("Distribution"):
            if d.get("Trạng thái đăng") != "Đã đăng" or not d.get("Ngày đăng thực tế"):
                continue
            try:
                d0 = date.fromisoformat(d["Ngày đăng thực tế"][:10])
            except ValueError:
                continue
            for moc, days in (("48 giờ", 2), ("7 ngày", 7)):
                due = d0 + timedelta(days=days)
                done = any(p.get("Content ID") == d["Content ID"] and p.get("Mốc đo") == moc and
                           (p.get("Distribution ID") == d["Distribution ID"] or d["Distribution ID"] in p.get("Ghi chú", "")
                            or (not p.get("Distribution ID") and p.get("Kênh") == d.get("Kênh đăng"))) for p in perf)
                if not done and due.isoformat() <= today():
                    wait.append(f"Đo {d['Content ID']} trên {d.get('Kênh đăng')} ({d['Distribution ID']}) mốc {moc} — đến hạn {due.isoformat()}")
        return out, wait

    # ============================================================ bộ nhớ nguồn & nội dung (tái sử dụng trước khi làm mới)
    def related(self, words, all_ky=False):
        """Tìm dòng liên quan theo từ khoá / link / ID ở Research, Calendar, Production, Performance — mặc định kỳ đang làm."""
        import unicodedata

        def fold(x):
            x = unicodedata.normalize("NFD", str(x).lower())
            return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
        keys = [fold(w) for w in words if w.strip()]
        kys = list(self.cfg.get("ky", {})) if all_ky else [self.ky]
        cols = {"Research": ["Research ID", "Nhóm kho", "Mức kết luận", "Trạng thái Research", "Vấn đề / nhu cầu", "Insight / giả thuyết", "Cơ hội / Idea",
                             "Topic / Hook / Angle / Format", "Quan sát / trích dẫn gốc", "Link nguồn", "Ngày thu thập"],
                "Calendar": ["Content ID", "Parent Content ID", "Trạng thái Content", "Trạng thái duyệt Calendar", "Chủ đề (Topic)", "Angle", "Kênh chính", "Format gốc"],
                "Production": ["Task ID", "Content ID", "Loại nhiệm vụ", "Trạng thái duyệt chữ", "Trạng thái sản xuất", "Số lượt sửa", "Link bản viết / kịch bản"],
                "Performance": ["Performance ID", "Content ID", "Kênh", "Mốc đo", "Lượt xem", "Lead", "Đơn hàng", "Nhận định kết quả", "Hành động đề xuất"]}
        out = []
        for k in kys:
            ek = self if k == self.ky else Flows(self.ws, k)
            cal = {r["Content ID"]: r for r in ek._safe("Calendar")}
            for tab, cl in cols.items():
                for r in ek._safe(tab):
                    blob = fold(" ".join(str(v) for v in r.values()))
                    if tab in ("Production", "Performance") and r.get("Content ID") in cal:
                        blob += " " + fold(" ".join(str(v) for v in cal[r["Content ID"]].values()))
                    if all(w in blob for w in keys):
                        out.append(dict({c: r.get(c, "") for c in cl if r.get(c, "") != ""}, _tab=tab, _ky=k))
        return out

    # ============================================================ đọc hiệu quả (UC04 / UC05)
    METRICS = ["Lượt hiển thị", "Lượt tiếp cận", "Lượt xem", "Lượt thích", "Bình luận", "Chia sẻ", "Lượt lưu", "Click", "Inbox", "Lead",
               "Lead phù hợp", "Lead cọc", "Đơn hàng", "Doanh thu (VND)", "Chi phí Ads (VND)"]

    def performance(self, ids=None, moc=None, metric=None):
        """So mỗi kết quả với mặt bằng CÙNG kênh + CÙNG Format + CÙNG mốc đo trong kỳ (trung vị). Chỉ mô tả chênh lệch, không kết luận nguyên nhân."""
        def num(v):
            try:
                return float(str(v).replace(".", "").replace(",", ".").replace("%", "").strip()) if str(v).strip() != "" else None
            except ValueError:
                return None
        cal = {r["Content ID"]: r for r in self._safe("Calendar")}
        perf = self._safe("Performance")
        rows = []
        for p in perf:
            c = cal.get(p.get("Content ID"), {})
            rows.append({"Performance ID": p.get("Performance ID"), "Content ID": p.get("Content ID"), "Kênh": p.get("Kênh"), "Mốc đo": p.get("Mốc đo"),
                         "Format": c.get("Format gốc", ""), "Mục tiêu Content": c.get("Mục tiêu Content", ""), "KPI tham chiếu": c.get("KPI tham chiếu", ""),
                         "Chủ đề": c.get("Chủ đề (Topic)", ""), "Angle / Hook": p.get("Angle / Hook", "") or c.get("Angle", ""),
                         "Organic / Paid": p.get("Organic / Paid", ""), "Nguồn số liệu": p.get("Nguồn số liệu", ""),
                         "Độ tin cậy dữ liệu": p.get("Độ tin cậy dữ liệu", ""), "so": {m: num(p.get(m, "")) for m in self.METRICS}})
        def median(xs):
            xs = sorted(xs)
            n = len(xs)
            return None if not n else (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)
        out = []
        for r in rows:
            if ids and r["Content ID"] not in ids and r["Performance ID"] not in ids:
                continue
            if moc and r["Mốc đo"] != moc:
                continue
            peers = [x for x in rows if x is not r and x["Kênh"] == r["Kênh"] and x["Format"] == r["Format"] and x["Mốc đo"] == r["Mốc đo"]
                     and x["Organic / Paid"] == r["Organic / Paid"]]
            cmp_, missing = {}, []
            for m in ([metric] if metric else self.METRICS):
                v = r["so"].get(m)
                if v is None:
                    missing.append(m)
                    continue
                base = median([x["so"][m] for x in peers if x["so"].get(m) is not None])
                n = sum(1 for x in peers if x["so"].get(m) is not None)
                cmp_[m] = {"gia_tri": v, "trung_vi_nhom": base, "so_bai_so_sanh": n,
                           "chenh_lech_%": round((v - base) / base * 100, 1) if base else None}
            notes = []
            if not r["Mục tiêu Content"] and not r["KPI tham chiếu"]:
                notes.append("Chưa có mục tiêu/KPI của bài — chưa thể nói bài đạt hay không đạt.")
            if len(peers) < 3:
                notes.append(f"Chỉ có {len(peers)} bài cùng kênh + format + mốc đo để so — tín hiệu yếu, chưa kết luận.")
            if r["Độ tin cậy dữ liệu"] in ("", "Cần kiểm chứng"):
                notes.append("Độ tin cậy dữ liệu: Cần kiểm chứng.")
            out.append({k: v for k, v in r.items() if k != "so"} | {"so_sanh": cmp_, "chi_so_thieu": missing, "luu_y": notes})
        return out

    def _safe(self, tab):
        try:
            return self.rows(tab)
        except SheetError:
            return []

    def trace(self, rid, depth=0, seen=None):
        seen = seen if seen is not None else set()
        if rid in seen:
            return []
        seen.add(rid)
        try:
            tab, row = self.get_row(rid)
        except SheetError:
            return [("  " * depth) + f"{rid} (không tìm thấy ở kỳ {self.ky})"]
        label = (row.get("Chủ đề (Topic)") or row.get("Cơ hội / Idea") or row.get("Insight / giả thuyết") or row.get("Quan sát / trích dẫn gốc")
                 or row.get("Mục tiêu đợt research") or row.get("Thông điệp chính của kỳ") or row.get("Loại nhiệm vụ") or row.get("Kênh đăng") or "")
        link = row.get("Link nguồn") or row.get("Link bài đã đăng") or row.get("Link file hoàn chỉnh") or ""
        lines = [("  " * depth) + f"{rid} [{self.title(tab)}] {str(label)[:70]}" + (f"  → {link}" if link else "")]
        refs = {"Calendar": ["Parent Content ID", "Idea / Research ID", "Strategy ID"],
                "Research": ["Insight ID liên quan", "Reference ID liên quan", "Brief ID"],
                "Strategy": ["Căn cứ Brief ID / Research ID"],
                "Production": ["Content ID"], "Distribution": ["Content ID"], "Performance": ["Content ID", "Distribution ID"]}.get(tab, [])
        for c in refs:
            for ref in ID_FIND.findall(str(row.get(c, ""))):
                lines += self.trace(ref, depth + 1, seen)
        return lines

    # ============================================================ kiểm tra cấu trúc
    def check(self):
        rep = {"ok": [], "loi": [], "goi_y": [], "them": []}
        sheets = {s["title"]: s for s in self.b.list_sheets()}
        for tab, spec in TABS.items():
            title = self.title(tab)
            if title not in sheets:
                near = difflib.get_close_matches(title, list(sheets), n=1, cutoff=0.5)
                if spec.get("hidden"):
                    rep["goi_y"].append(f"Chưa có tab ẩn '{title}' — chạy `sheet init` (xem trước) rồi `sheet init --dong-y`.")
                else:
                    rep["loi"].append(f"Không thấy tab '{title}'." + (f" Có phải '{near[0]}'? → `sheet map {tab} --tab \"{near[0]}\"`" if near else ""))
                continue
            if spec.get("kind") == "form":
                try:
                    st = self.strategy()
                except SheetError as e:
                    (rep["goi_y"] if "Chưa đọc tab" in str(e) else rep["loi"]).append(f"{title}: {e}")
                    continue
                miss = [f for f in spec["required"] if f not in st["fields"]]
                labels = [k for k in self.b.form_read(title, 1, 3, "")["fields"]] if hasattr(self.b, "pending") else []
                opt_miss = [f for f in spec["fields"] if f not in miss and self.col(tab, f) not in labels] if labels else []
                for f in opt_miss:
                    near = difflib.get_close_matches(f, labels, n=1, cutoff=0.4)
                    rep["goi_y"].append(f"{title}: không thấy nhãn '{f}'." + (f" Có phải '{near[0]}'? → `sheet map Strategy \"{f}\" \"{near[0]}\"`" if near else ""))
                if miss:
                    rep["loi"].append(f"{title}: thiếu nhãn {', '.join(miss)} ở cột A.")
                else:
                    rep["ok"].append(f"{title}: biểu mẫu Strategy + bảng kế hoạch ({len(st['table'])} dòng)")
                continue
            try:
                res = self.b.read(title, self.col(tab, spec["id_col"]))
            except SheetError as e:
                if "Chưa đọc tab" in str(e):
                    rep["goi_y"].append(f"{title}: chưa đọc từ Google Sheets — `sheet pull-plan {tab}` rồi `sheet pull` khi cần dùng tab này.")
                    continue
                top = []
                try:
                    top = [c for row in self.b.inspect(title) for c in row if c]
                except SheetError:
                    pass
                near = difflib.get_close_matches(spec["id_col"], top, n=1, cutoff=0.5)
                rep["loi"].append(f"{title}: không thấy cột ID '{self.col(tab, spec['id_col'])}' trong {SCHEMA['header_search_rows']} dòng đầu."
                                  + (f" Có phải '{near[0]}'? → `sheet map {tab} \"{spec['id_col']}\" \"{near[0]}\"`" if near else ""))
                continue
            heads = res["headers"]
            canon_heads = [self._canon_by_title(title, h) for h in heads]
            extra = [h for h, c in zip(heads, canon_heads) if h and c not in spec["columns"] and c not in spec.get("optional_columns", [])]
            missing = [c for c in spec["columns"] if c not in canon_heads]
            req_missing = [c for c in missing if c in spec.get("required", [])]
            for c in missing:
                near = difflib.get_close_matches(c, extra, n=1, cutoff=0.55) or \
                    [h for h in extra if len(h) > 2 and (h.lower() in c.lower() or c.lower() in h.lower())][:1]
                hint = f" Có phải '{near[0]}'? → `sheet map {tab} \"{c}\" \"{near[0]}\"`" if near else ""
                (rep["loi"] if c in req_missing else rep["goi_y"]).append(
                    f"{title}: thiếu cột '{c}'" + (" (bắt buộc — chức năng liên quan sẽ bị chặn)" if c in req_missing else " (không bắt buộc)") + "." + hint)
            for c in spec.get("optional_columns", []):
                if c not in canon_heads:
                    rep["goi_y"].append(f"{title}: cột tuỳ chọn '{c}' chưa có — không bắt buộc (đang ghi thành thẻ trong Ghi chú; thêm cột cùng tên nếu muốn xem riêng).")
            if extra:
                rep["them"].append(f"{title}: cột riêng của bạn (giữ nguyên, agent đọc được): {', '.join(extra)}")
            dd = {self._canon_by_title(title, k): v for k, v in (res.get("dropdowns") or {}).items()}
            for c in spec.get("transitions", {}):
                live = dd.get(c)
                if live:
                    want = [self.val_map.get(c, {}).get(v, v) for v in spec["enums"][c]]
                    lack = [v for v in want if v not in live]
                    if lack:
                        rep["loi"].append(f"{title}: dropdown '{c}' thiếu giá trị {', '.join(lack)} — thêm vào dropdown hoặc `sheet map-value \"{c}\" \"<giá trị chuẩn>\" \"<giá trị của bạn>\"`.")
            if not req_missing:
                rep["ok"].append(f"{title}: tiêu đề ở dòng {res['header_row']}, {len(res['rows'])} dòng dữ liệu")
        return rep

    def init_hidden(self, apply=False):
        specs = [{"title": self.title(t), "headers": [self.col(t, c) for c in TABS[t]["columns"]]} for t in ("Config", "Log")]
        have = {s["title"] for s in self.b.list_sheets()}
        todo = [s for s in specs if s["title"] not in have]
        if not apply:
            return todo, []
        created = self.b.ensure_hidden(todo) if todo else []
        self.b.config_set(self.title("Config"), "brand", self.cfg.get("brand", ""))
        self.b.config_set(self.title("Config"), "schema_version", str(SCHEMA["schema_version"]))
        self.b.config_set(self.title("Config"), "ky", self.ky)
        self.push_mapping()
        return todo, created

    def push_mapping(self):
        """Đưa ánh xạ tên cột lên tab _Config để Apps Script chặn đúng cột duyệt dù bạn đổi tên."""
        rev = {}
        for t, m in self.col_map.items():
            for canon, actual in m.items():
                rev[actual] = canon
        try:
            self.b.config_set(self.title("Config"), "anh_xa_cot", json.dumps(rev, ensure_ascii=False))
            vrev = {c: {b: a for a, b in m.items()} for c, m in self.val_map.items()}
            self.b.config_set(self.title("Config"), "anh_xa_gia_tri", json.dumps(vrev, ensure_ascii=False))
        except SheetError:
            pass
