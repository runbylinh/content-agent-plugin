"""Planning (Sprint 02): lọc Idea, rà soát Calendar, lịch theo nguồn lực, so sánh / áp dụng phương án điều chỉnh, hiệu quả theo nhóm.

Mọi hàm ở đây CHỈ ĐỌC, trừ `apply_plan` — chỉ chạy sau khi người dùng duyệt phương án (lời xác nhận ghi nhật ký),
và các bài đổi phần đã duyệt vẫn phải qua Duyệt 02 lại.
"""
import re
import unicodedata
from datetime import date, timedelta
from difflib import SequenceMatcher

from .common import TABS, VALUE_ALIASES, Blocked, SheetError, today

STAGES = ["Biết", "Cân nhắc", "Chuyển đổi", "Sau mua"]   # "Sau mua" = Giữ chân / Tái mua
STAGE_LABEL = {"Sau mua": "Giữ chân / Tái mua"}
# Thư viện 8 nhóm tuyến Content (references/pheu.md mục 6): từ khoá nhận diện → giai đoạn thường gặp. Chỉ để cảnh báo mức Thấp.
TUYEN_LIB = [
    ("Nỗi đau / Vấn đề khách hàng", ("noi dau", "van de", "pain"), ("Biết", "Cân nhắc")),
    ("Kiến thức / Hướng dẫn / Tips", ("kien thuc", "huong dan", "tips", "meo", "how-to", "how to"), ("Biết", "Cân nhắc")),
    ("Xu hướng / Giải trí / Góc nhìn", ("xu huong", "giai tri", "goc nhin", "trend"), ("Biết",)),
    ("So sánh / Giải đáp / Phản biện", ("so sanh", "giai dap", "phan bien", "faq", "hoi dap"), ("Cân nhắc",)),
    ("Chứng minh / Case study / Review", ("chung minh", "case", "review", "feedback", "bang chung"), ("Cân nhắc", "Chuyển đổi")),
    ("Sản phẩm / Dịch vụ / Offer", ("san pham", "dich vu", "offer", "uu dai"), ("Cân nhắc", "Chuyển đổi")),
    ("Bán hàng / Xử lý phản đối / CTA", ("ban hang", "phan doi", "chot", "cta"), ("Chuyển đổi",)),
    ("Chăm sóc / Cộng đồng / Tái mua", ("cham soc", "cong dong", "tai mua", "giu chan", "sau mua"), ("Sau mua",)),
]
# Số ngày tối thiểu từ lúc bắt đầu viết đến ngày đăng — GIẢ ĐỊNH mặc định, người dùng thay bằng file nguồn lực.
LEAD_DAYS = {"Bài chữ": 2, "Email": 2, "Bài blog": 4, "Ảnh đơn": 3, "Carousel": 4, "Video ngắn": 5, "Video dài": 10, "Khác": 4}
DONE_CT = ("Chờ đăng", "Đã đăng", "Đã đo", "Tạm hoãn")
NOT_STARTED = ("", "Đã lên lịch", "Tạm hoãn")
PROD_DONE = ("Đạt QA", "Hoàn thành")


def fold(x):
    x = unicodedata.normalize("NFD", str(x or "").lower())
    x = "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", x)).strip()


def similar(a, b):
    a, b = fold(a), fold(b)
    if not a or not b:
        return 0.0
    wa, wb = set(a.split()), set(b.split())
    jac = len(wa & wb) / max(1, len(wa | wb))
    return max(SequenceMatcher(None, a, b).ratio(), jac)


def pdate(s):
    s = str(s or "").strip()
    for rx, f in ((r"(\d{4})-(\d{1,2})-(\d{1,2})", lambda m: date(int(m[1]), int(m[2]), int(m[3]))),
                  (r"(\d{1,2})/(\d{1,2})/(\d{4})", lambda m: date(int(m[3]), int(m[2]), int(m[1])))):
        m = re.search(rx, s)
        if m:
            try:
                return f(m)
            except ValueError:
                return None
    return None


def week_of(r):
    d = pdate(r.get("Ngày đăng dự kiến"))
    if d:
        y, w, _ = d.isocalendar()
        return f"{y}-T{w:02d}"
    return r.get("Tuần / Kỳ") or "(chưa xếp tuần)"


def split_list(s):
    return [x.strip(" -•·") for x in re.split(r"[\n;,·•]|\s\+\s", s or "") if x.strip(" -•·")]


def stage_of(r):
    v = (r.get("Giai đoạn phễu") or "").strip()
    return VALUE_ALIASES["Giai đoạn phễu"].get(v, v)


def tuyen_group(name):
    """Nhóm thư viện gần nhất với tên tuyến người dùng đặt (None nếu không nhận ra)."""
    f = fold(name)
    for g, keys, stages in TUYEN_LIB:
        if any(k in f for k in keys):
            return g, stages
    return None, ()


def bottleneck_stages(fields):
    """Strategy ghi 'Điểm nghẽn: <giai đoạn>' (ô Phân bổ phễu / Vấn đề – Insight trọng tâm) → các giai đoạn ưu tiên."""
    txt = " ".join(str(fields.get(k, "")) for k in ("Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)", "Vấn đề / Insight trọng tâm"))
    out = []
    for m in re.finditer(r"đi[eể]m ngh[eẽ]n\s*[:：]\s*([^\n;.]+)", txt, re.I):
        seg = fold(m.group(1))
        for s, keys in (("Biết", ("biet", "nhan biet", "awareness")), ("Cân nhắc", ("can nhac", "consideration")),
                        ("Chuyển đổi", ("chuyen doi", "conversion")), ("Sau mua", ("sau mua", "giu chan", "tai mua", "retention"))):
            if any(k in seg for k in keys) and s not in out:
                out.append(s)
    return out


class PlanningMixin:
    # ------------------------------------------------------------ PL03: lọc Idea
    def idea_pool(self, words=None, all_ky=False):
        kys = list(self.cfg.get("ky", {})) if all_ky else [self.ky]
        ideas, used = [], {}
        for k in kys:
            ek = self if k == self.ky else type(self)(self.ws, k)
            for c in ek._safe("Calendar"):
                for ref in re.findall(r"RS-(?:\d{4}-)?\d+", c.get("Idea / Research ID", "")):
                    used.setdefault(ref, []).append(c["Content ID"])
            for r in ek._safe("Research"):
                if r.get("Nhóm kho") != "Cơ hội & Idea":
                    continue
                text = " ".join(r.get(c, "") for c in ("Cơ hội / Idea", "Topic / Hook / Angle / Format", "Insight / giả thuyết"))
                if words and not all(fold(w) in fold(text + " " + r.get("Nhóm khách", "")) for w in words):
                    continue
                ideas.append({"Research ID": r["Research ID"], "_ky": k, "Idea": r.get("Cơ hội / Idea", ""),
                              "Hướng": r.get("Topic / Hook / Angle / Format", ""), "Nhóm khách": r.get("Nhóm khách", ""),
                              "Insight ID": r.get("Insight ID liên quan", ""), "Tham khảo": r.get("Reference ID liên quan", ""),
                              "Mức kết luận": r.get("Mức kết luận", ""), "Độ tin cậy": r.get("Độ tin cậy", ""),
                              "Mức ưu tiên": r.get("Mức ưu tiên", ""), "Trạng thái": r.get("Trạng thái Research", ""), "_text": text})
        for i in ideas:
            i["Đã lên lịch"] = ", ".join(used.get(i["Research ID"], []))
            flags = []
            if not i["Insight ID"] and not i["Tham khảo"]:
                flags.append("không nối Insight/nguồn nào")
            if i["Mức kết luận"] in ("Giả thuyết", "Cần kiểm chứng") or i["Độ tin cậy"] in ("Thấp", "Cần kiểm chứng"):
                flags.append("căn cứ yếu — cần kiểm chứng")
            if i["Đã lên lịch"]:
                flags.append("đã có bài trong lịch")
            if i["Trạng thái"] in ("Chưa chọn",):
                flags.append("người dùng đã không chọn")
            i["Lưu ý"] = "; ".join(flags)
        # nhóm trùng / gần trùng
        groups, seen = [], set()
        for a in ideas:
            if a["Research ID"] in seen:
                continue
            g = [a] + [b for b in ideas if b is not a and b["Research ID"] not in seen and similar(a["_text"], b["_text"]) >= 0.72]
            if len(g) > 1:
                groups.append([x["Research ID"] for x in g])
                seen.update(x["Research ID"] for x in g)
        for i in ideas:
            i.pop("_text")
            i["Nhóm trùng"] = next((", ".join(g) for g in groups if i["Research ID"] in g), "")
        return {"ideas": ideas, "nhom_trung": groups}

    # ------------------------------------------------------------ PL04 + PL06: rà soát Calendar
    def review_calendar(self, rows=None, tu=None, den=None, cap=None, hom_nay=None, moc=None):
        """Trả danh sách vấn đề (mức độ, nhóm, ID, vấn đề, đề xuất) + bảng phân bổ. Không ghi gì."""
        cap = cap or {}
        lead = dict(LEAD_DAYS, **cap.get("so_ngay_chuan_bi", {}))
        approve_days = int(cap.get("ngay_duyet", 1))
        now_d = pdate(hom_nay) or date.today()
        all_rows = rows if rows is not None else list(self._safe("Calendar"))
        rows = [r for r in all_rows if not tu or not pdate(r.get("Ngày đăng dự kiến")) or pdate(r["Ngày đăng dự kiến"]) >= pdate(tu)]
        rows = [r for r in rows if not den or not pdate(r.get("Ngày đăng dự kiến")) or pdate(r["Ngày đăng dự kiến"]) <= pdate(den)]
        rows = [r for r in rows if "[Không làm" not in r.get("Ghi chú", "")]
        roots = [r for r in rows if not r.get("Parent Content ID")]
        st = self.strategy()
        f, table = st["fields"], st["table"]
        issues = []

        def add(level, group, ids, problem, fix):
            issues.append({"Mức độ": level, "Nhóm": group, "ID": ", ".join(ids) if isinstance(ids, list) else ids, "Vấn đề": problem, "Đề xuất": fix})

        # 1. trùng chủ đề / Angle
        for i, a in enumerate(roots):
            for b in roots[i + 1:]:
                ta = f"{a.get('Chủ đề (Topic)', '')} {a.get('Angle', '')}"
                tb = f"{b.get('Chủ đề (Topic)', '')} {b.get('Angle', '')}"
                sc = similar(ta, tb)
                same_series = self.meta("Calendar", a, "Chuỗi / Series") and self.meta("Calendar", a, "Chuỗi / Series") == self.meta("Calendar", b, "Chuỗi / Series")
                if sc >= 0.8 and not same_series:
                    add("Cao", "Trùng nội dung", [a["Content ID"], b["Content ID"]], f"Chủ đề/Angle gần như trùng (độ giống {sc:.0%}).",
                        "Gộp thành một bài, hoặc đổi Angle / nhóm khách / giai đoạn phễu cho một bài.")
                elif sc >= 0.8 and same_series:
                    add("Trung bình", "Trùng nội dung", [a["Content ID"], b["Content ID"]], f"Hai bài cùng chuỗi nhưng gần giống nhau ({sc:.0%}).",
                        "Mỗi bài trong chuỗi cần một ý riêng, giá trị độc lập; không lặp lại phần trước.")
        # 2. bám Strategy
        pillars = {r.get("Content Pillar") for r in table if r.get("Content Pillar")}
        pairs = {(r.get("Content Pillar"), r.get("Kênh")) for r in table}
        for r in roots:
            if r.get("Strategy ID") and f.get("Strategy ID") and r["Strategy ID"] != f["Strategy ID"]:
                add("Cao", "Bám Strategy", r["Content ID"], f"Strategy ID {r['Strategy ID']} khác Strategy của kỳ ({f['Strategy ID']}).", "Lập lại bài theo Strategy hiện hành.")
            if pillars and r.get("Content Pillar") and r["Content Pillar"] not in pillars:
                add("Cao", "Bám Strategy", r["Content ID"], f"Pillar '{r['Content Pillar']}' không có trong Strategy.", "Chọn Pillar có trong Strategy hoặc đề xuất sửa Strategy (Duyệt 01).")
            elif pairs and (r.get("Content Pillar"), r.get("Kênh chính")) not in pairs and "Không qua Strategy" not in r.get("Ghi chú", ""):
                add("Trung bình", "Bám Strategy", r["Content ID"], f"Kênh '{r.get('Kênh chính')}' chưa có trong kế hoạch Pillar × Kênh của '{r.get('Content Pillar')}'.",
                    "Đổi kênh theo kế hoạch, hoặc ghi rõ lý do thêm kênh.")
        for p in table:
            plan = p.get("Số bài cả kỳ") or ""
            try:
                plan_n = int(float(str(plan).replace(",", ".")))
            except ValueError:
                continue
            n = sum(1 for r in roots if r.get("Content Pillar") == p.get("Content Pillar") and r.get("Kênh chính") == p.get("Kênh"))
            if not tu and not den and plan_n and n < plan_n * 0.6:
                add("Thấp", "Bám Strategy", f"{p.get('Content Pillar')} × {p.get('Kênh')}", f"Mới lên lịch {n}/{plan_n} bài theo kế hoạch.", "Bổ sung bài hoặc chủ động giảm kế hoạch nếu thiếu nguồn lực.")
            elif plan_n and n > plan_n * 1.3:
                add("Trung bình", "Bám Strategy", f"{p.get('Content Pillar')} × {p.get('Kênh')}", f"Lên lịch {n} bài, vượt kế hoạch {plan_n}.", "Giảm bớt hoặc chuyển sang Pillar đang thiếu.")
        # 3. phễu & nhóm khách
        funnel = {s: sum(1 for r in roots if stage_of(r) == s) for s in STAGES}
        no_stage = [r["Content ID"] for r in roots if not stage_of(r)]
        if no_stage:
            add("Thấp", "Phễu", no_stage, "Chưa ghi giai đoạn phễu.", "Ghi Biết / Cân nhắc / Chuyển đổi / Giữ chân – Tái mua để kiểm được cân đối.")
        target = [int(x) for x in re.findall(r"\d+", f.get("Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)", ""))][:3]
        total = sum(funnel[s] for s in STAGES[:3])
        if total:
            if len(target) == 3 and sum(target):
                for s, t in zip(STAGES[:3], target):
                    share = funnel[s] / total * 100
                    if abs(share - t / sum(target) * 100) > 15:
                        add("Trung bình", "Phễu", s, f"Giai đoạn {s} chiếm {share:.0f}% số bài, Strategy đặt khoảng {t / sum(target) * 100:.0f}%.",
                            "Đổi giai đoạn/Angle của vài bài hoặc thêm bài cho giai đoạn đang thiếu.")
            else:
                for s in STAGES[:3]:
                    if funnel[s] == 0:
                        add("Trung bình", "Phễu", s, f"Không có bài nào ở giai đoạn {s}.", "Kiểm lại mục tiêu kỳ: nếu cần, thêm bài cho giai đoạn này.")
                top = max(STAGES[:3], key=lambda s: funnel[s])
                if funnel[top] / total > 0.7 and total >= 5:
                    add("Trung bình", "Phễu", top, f"{funnel[top]}/{total} bài dồn vào giai đoạn {top}.", "Cân lại để có bài giúp khách cân nhắc và hành động.")
        for s in bottleneck_stages(f):
            others = [funnel[x] for x in STAGES if x != s]
            if total + funnel["Sau mua"] >= 4 and funnel[s] < max(others) / 2:
                add("Trung bình", "Phễu", STAGE_LABEL.get(s, s), f"Strategy ghi điểm nghẽn ở giai đoạn {STAGE_LABEL.get(s, s)} nhưng lịch chỉ có {funnel[s]} bài gốc cho giai đoạn này.",
                    "Ưu tiên tuyến Content giải quyết điểm nghẽn (references/pheu.md mục 7), hoặc ghi lý do chưa ưu tiên.")
        # 3b. cân bằng tuyến Content (chỉ khi lịch có ghi tuyến)
        lines = {}
        for r in roots:
            t = self.meta("Calendar", r, "Tuyến Content")
            if t:
                lines.setdefault(t, []).append(r)
        with_line = sum(len(v) for v in lines.values())
        if with_line:
            miss = [r["Content ID"] for r in roots if not self.meta("Calendar", r, "Tuyến Content")]
            if miss and with_line >= len(roots) / 2:
                add("Thấp", "Tuyến Content", miss, "Chưa ghi Tuyến Content.", "Ghi tuyến (vd Kiến thức / Hướng dẫn, Chứng minh / Review) để kiểm được cân bằng tuyến.")
            if with_line >= 5:
                t, items = max(lines.items(), key=lambda x: len(x[1]))
                if len(items) / with_line > 0.6:
                    add("Trung bình", "Tuyến Content", t, f"{len(items)}/{with_line} bài cùng tuyến '{t}'.",
                        "Thêm góc khai thác khác (references/pheu.md mục 6) — tránh lặp quá nhiều tips/FAQ/bán hàng.")
            for t, items in lines.items():
                g, typical = tuyen_group(t)
                odd = [r["Content ID"] for r in items if typical and stage_of(r) and stage_of(r) not in typical]
                if odd:
                    add("Thấp", "Tuyến Content", odd, f"Tuyến '{t}' ({g}) thường dùng cho {', '.join(STAGE_LABEL.get(x, x) for x in typical)}, bài đang ghi giai đoạn khác.",
                        "Kiểm lại vai trò bài qua người xem, thông điệp, CTA — không phải lỗi nếu có lý do.")
        groups = split_list(f.get("Nhóm khách ưu tiên", ""))
        if groups and roots:
            blob = fold(" ".join(r.get("Nhóm khách", "") + " " + r.get("Chủ đề (Topic)", "") for r in roots))
            for g in groups:
                key = " ".join(fold(g).split()[:3])
                if key and key not in blob:
                    add("Trung bình", "Nhóm khách", g, f"Nhóm khách ưu tiên '{g}' chưa có bài nào nhắm tới.", "Thêm bài hoặc ghi rõ nhóm khách ở các bài hiện có.")
        # 4. kênh / format
        by_ch = {}
        for r in roots:
            by_ch[r.get("Kênh chính", "")] = by_ch.get(r.get("Kênh chính", ""), 0) + 1
        by_fmt = {}
        for r in rows:
            by_fmt[r.get("Format gốc", "")] = by_fmt.get(r.get("Format gốc", ""), 0) + 1
        if len(roots) >= 6 and by_ch:
            ch, n = max(by_ch.items(), key=lambda x: x[1])
            if n / len(roots) > 0.75 and f.get("Kênh hỗ trợ & vai trò"):
                add("Thấp", "Kênh / Format", ch, f"{n}/{len(roots)} bài gốc ở {ch}; Strategy có kênh hỗ trợ.", "Xem có cần phiên bản cho kênh hỗ trợ (chỉ khi có lý do).")
        # 5. chuỗi & phiên bản
        series = {}
        for r in roots:
            s = self.meta("Calendar", r, "Chuỗi / Series")
            if s:
                series.setdefault(s, []).append(r)
        for s, items in series.items():
            od = [(self.meta("Calendar", r, "Thứ tự trong chuỗi"), pdate(r.get("Ngày đăng dự kiến")), r["Content ID"]) for r in items]
            od = [(int(re.sub(r"\D", "", o) or 0), d, i) for o, d, i in od]
            dated = sorted([x for x in od if x[1] and x[0]], key=lambda x: x[0])
            for a, b in zip(dated, dated[1:]):
                if b[1] < a[1]:
                    add("Trung bình", "Chuỗi", [a[2], b[2]], f"Chuỗi '{s}': bài số {b[0]} đăng trước bài số {a[0]}.", "Đổi ngày đăng cho đúng thứ tự, hoặc bảo đảm từng bài xem độc lập được.")
        ids = {r["Content ID"]: r for r in all_rows}
        for r in rows:
            p = r.get("Parent Content ID")
            if not p:
                continue
            pr = ids.get(p)
            if pr and pr.get("Kênh chính") == r.get("Kênh chính") and pr.get("Format gốc") == r.get("Format gốc"):
                add("Trung bình", "Đa kênh", r["Content ID"], "Phiên bản cùng kênh, cùng Format với bài gốc.", "Bỏ phiên bản hoặc đổi kênh/Format có lý do.")
            if not self.meta("Calendar", r, "Loại chuyển đổi"):
                add("Thấp", "Đa kênh", r["Content ID"], "Phiên bản chưa ghi Loại chuyển đổi (Reformat / Repurpose / Resize).",
                    "Ghi rõ: đổi tỷ lệ thôi (Resize) hay phải viết lại cấu trúc (Reformat/Repurpose).")
            pd_, cd = pdate(pr.get("Ngày đăng dự kiến")) if pr else None, pdate(r.get("Ngày đăng dự kiến"))
            if pd_ and cd and cd < pd_:
                add("Thấp", "Đa kênh", r["Content ID"], f"Phiên bản đăng trước bài gốc {p}.", "Kiểm lại thứ tự nếu phiên bản dẫn về bài gốc.")
        # 6. tiến độ, hạn, thiếu thông tin
        for r in rows:
            d = pdate(r.get("Ngày đăng dự kiến"))
            cs = r.get("Trạng thái Content", "")
            ca = r.get("Trạng thái duyệt Calendar", "")
            if not d:
                add("Thấp", "Thiếu thông tin", r["Content ID"], "Chưa có ngày đăng dự kiến.", "Xếp ngày theo nguồn lực.")
            else:
                left = (d - now_d).days
                need = lead.get(r.get("Format gốc", ""), lead["Khác"]) + approve_days
                if left < 0 and cs not in DONE_CT and cs not in ("Đã đăng", "Đã đo"):
                    add("Cao", "Quá hạn", r["Content ID"], f"Ngày đăng {d.isoformat()} đã qua, bài đang '{cs or ca}'.", "Dời ngày, đăng bù hoặc bỏ bài; cập nhật lịch.")
                elif cs in ("", "Đã lên lịch", "Đang viết", "Cần sửa chữ", "Chờ duyệt chữ") and left < need:
                    lvl = "Cao" if left < need / 2 or ca != "Đã duyệt" else "Trung bình"
                    add(lvl, "Không kịp tiến độ", r["Content ID"],
                        f"Còn {left} ngày tới ngày đăng, bài đang '{cs or ca}'; {r.get('Format gốc')} cần khoảng {need} ngày (giả định).",
                        "Dời ngày đăng, đổi Format nhẹ hơn, hoặc đưa lên đầu hàng chờ.")
            if ca == "Cần xem xét lại":
                add("Trung bình", "Chờ quyết định", r["Content ID"], "Bài đang 'Cần xem xét lại' — chưa trình lại Duyệt 02.", "Sửa và trình lại hoặc bỏ bài.")
            miss = [c for c in ("CTA", "Người phụ trách", "Mục tiêu Content") if not r.get(c) and not r.get("Parent Content ID")]
            if miss:
                add("Thấp", "Thiếu thông tin", r["Content ID"], f"Thiếu {', '.join(miss)}.", "Bổ sung trước khi trình duyệt/viết.")
        # 6b. mốc Campaign (khung kế hoạch đã duyệt hoặc --moc): bài đăng sau khi Campaign kết thúc, Campaign chưa có bài
        for name, m in (moc or {}).items():
            den_c, tu_c = pdate(m.get("den")), pdate(m.get("tu"))
            mine = [r for r in rows if fold(r.get("Campaign / Hoạt động", "")) == fold(name)]
            for r in mine:
                d = pdate(r.get("Ngày đăng dự kiến"))
                if den_c and d and d > den_c and r.get("Trạng thái Content") not in ("Đã đăng", "Đã đo"):
                    add("Cao", "Campaign", r["Content ID"], f"Bài của '{name}' đăng {d.isoformat()}, sau khi Campaign kết thúc ({den_c.isoformat()}).",
                        "Dời lên trước hạn (kiểm kịp sản xuất), đổi vai trò bài (chăm sóc sau Campaign) hoặc bỏ — trình phương án, chờ duyệt.")
            win_a, win_b = pdate(tu), pdate(den)
            overlap = (not win_b or not tu_c or tu_c <= win_b) and (not win_a or not den_c or den_c >= win_a)
            if overlap and not mine and (not den_c or den_c >= now_d):
                add("Trung bình", "Campaign", name, f"Campaign '{name}' ({m.get('tu', '?')} → {m.get('den', '?')}) chưa có bài nào trong lịch.",
                    "Thêm bài theo tiến độ Campaign (trước mở bán: quan tâm · mở bán: chuyển đổi · sau: chăm sóc), hoặc xác nhận Campaign không cần Content.")
        # 6c. phiếu sản xuất (Design/Video) quá hạn → dời hoặc bài dự phòng đã sẵn sàng
        ready = [r for r in roots if r.get("Trạng thái Content") in ("Chờ đăng", "Đã duyệt chữ") or "[Dự phòng" in r.get("Ghi chú", "")]
        by_ct = {r["Content ID"]: r for r in rows}
        for t in self._safe("Production"):
            h = pdate(t.get("Hạn hoàn thành"))
            ct = t.get("Content ID", "")
            if h and h < now_d and t.get("Trạng thái sản xuất") not in PROD_DONE and ct in by_ct \
                    and by_ct[ct].get("Trạng thái Content") not in ("Đã đăng", "Đã đo", "Chờ đăng"):
                alt = [r["Content ID"] for r in ready if r["Content ID"] != ct][:3]
                add("Cao", "Sản xuất quá hạn", [ct, t.get("Task ID", "")],
                    f"Phiếu {t.get('Task ID')} ({t.get('Loại nhiệm vụ')}) quá hạn {h.isoformat()}, đang '{t.get('Trạng thái sản xuất') or 'chưa nhận'}'.",
                    "Dời ngày đăng " + ct + (f", hoặc thay bằng bài đã sẵn sàng: {', '.join(alt)}" if alt else ", hoặc đổi Format nhẹ hơn") +
                    " — trình phương án, chờ duyệt; không đăng bài chưa duyệt.")
        # 7. nguồn lực
        load_fmt, load_person = {}, {}
        for r in rows:
            if r.get("Trạng thái Content") in DONE_CT:
                continue
            w = week_of(r)
            load_fmt.setdefault((w, r.get("Format gốc", "")), []).append(r)
            if r.get("Người phụ trách"):
                load_person.setdefault((w, r["Người phụ trách"]), []).append(r)
        per_fmt, per_person = cap.get("bai_moi_tuan", {}), cap.get("nguoi", {})
        prio = {"Cao": 0, "Trung bình": 1, "Thấp": 2, "": 1}
        for (w, fmt), items in sorted(load_fmt.items()):
            lim = per_fmt.get(fmt)
            if lim is not None and len(items) > lim:
                drop = sorted(items, key=lambda r: prio.get(self.meta("Calendar", r, "Ưu tiên"), 1), reverse=True)[:len(items) - lim]
                add("Cao", "Nguồn lực", [r["Content ID"] for r in items], f"Tuần {w}: {len(items)} bài {fmt}, năng lực {lim}/tuần.",
                    f"Dời hoặc bỏ bớt {len(items) - lim} bài ưu tiên thấp hơn ({', '.join(r['Content ID'] for r in drop)}), "
                    f"gom quay/thiết kế cùng đợt, hoặc đổi sang Format nhẹ hơn nếu không mất mục tiêu.")
        for (w, who), items in sorted(load_person.items()):
            lim = per_person.get(who)
            if lim is not None and len(items) > lim:
                add("Cao", "Nguồn lực", [r["Content ID"] for r in items], f"Tuần {w}: {who} phụ trách {len(items)} bài, năng lực {lim}/tuần.",
                    "Chia lại người phụ trách hoặc dời bài.")
        if not cap:
            add("Thấp", "Nguồn lực", "-", "Chưa có số liệu năng lực sản xuất — chưa kiểm được quá tải.",
                "Cho biết mỗi tuần làm được bao nhiêu bài mỗi Format / mỗi người (file nang-luc.json).")
        order = {"Cao": 0, "Trung bình": 1, "Thấp": 2}
        issues.sort(key=lambda x: order[x["Mức độ"]])
        batch = {}
        for r in rows:
            if r.get("Trạng thái Content") in NOT_STARTED and r.get("Format gốc") in ("Video ngắn", "Video dài"):
                batch.setdefault(week_of(r), []).append(r["Content ID"])
        return {"so_bai": len(rows), "so_bai_goc": len(roots), "phan_bo_pheu": {STAGE_LABEL.get(k, k): v for k, v in funnel.items()},
                "phan_bo_tuyen": {t: len(v) for t, v in sorted(lines.items(), key=lambda x: -len(x[1]))}, "phan_bo_kenh": by_ch, "phan_bo_format": by_fmt,
                "tai_theo_tuan": {f"{w} · {fm}": len(v) for (w, fm), v in sorted(load_fmt.items())},
                "gom_quay_cung_dot": {w: ids_ for w, ids_ in batch.items() if len(ids_) > 1},
                "gia_dinh": {"so_ngay_chuan_bi": lead, "ngay_duyet": approve_days, "nguon": "file nguồn lực" if cap else "mặc định (giả định)"},
                "van_de": issues}

    # ------------------------------------------------------------ PL06: phương án điều chỉnh — so sánh trước/sau
    def compare_plan(self, proposal):
        cur = {r["Content ID"]: r for r in self._safe("Calendar")}
        locked = set(TABS["Calendar"]["locked_after_approval"])
        out = []
        for p in proposal:
            cid = p.get("Content ID", "")
            if not cid:
                out.append({"ID": "(mới)", "Cột": "—", "Trước": "", "Sau": f"{p.get('Chủ đề (Topic)', '')} · {p.get('Kênh chính', '')} · {p.get('Ngày đăng dự kiến', '')}",
                            "Cần Duyệt 02": "Có"})
                continue
            if cid not in cur:
                raise SheetError(f"{cid} không có trong Calendar kỳ {self.ky}.")
            r = cur[cid]
            if p.get("_bo"):
                out.append({"ID": cid, "Cột": "(bỏ bài)", "Trước": r.get("Chủ đề (Topic)", ""), "Sau": "Tạm hoãn / Không làm",
                            "Cần Duyệt 02": "Không"})
                continue
            for k, v in p.items():
                if k in ("Content ID", "_bo", "_ly_do"):
                    continue
                old = self.meta("Calendar", r, k) if k not in r else r.get(k, "")
                if str(old) != str(v):
                    again = r.get("Trạng thái duyệt Calendar") in ("Đã duyệt", "Chờ duyệt") and k in locked
                    out.append({"ID": cid, "Cột": k, "Trước": old, "Sau": v, "Cần Duyệt 02": "Có" if again else "Không"})
        return out

    def apply_plan(self, proposal, confirm, note=""):
        """Áp dụng phương án điều chỉnh người dùng ĐÃ DUYỆT. Bài đổi phần đã duyệt → Cần xem xét lại → Chờ duyệt (Duyệt 02 lại)."""
        if not confirm or len(confirm.strip()) < 2:
            raise Blocked("Thiếu --xac-nhan: chỉ áp dụng phương án khi người dùng đã đồng ý trong chat (chép lại lời họ).")
        locked = set(TABS["Calendar"]["locked_after_approval"])
        done, skipped, again = [], [], []
        new_rows = [p for p in proposal if not p.get("Content ID")]
        for p in proposal:
            cid = p.get("Content ID")
            if not cid:
                continue
            _, r = self.get_row(cid, "Calendar")
            why = p.get("_ly_do") or note or "Điều chỉnh kế hoạch theo phương án đã duyệt"
            cs, ca = r.get("Trạng thái Content", ""), r.get("Trạng thái duyệt Calendar", "")
            if p.get("_bo"):
                if cs == "Đã lên lịch":
                    self.move(cid, "Tạm hoãn")
                    self.update(cid, {"Ghi chú": f"[Không làm: {why}] {r.get('Ghi chú', '')}".strip()})
                elif cs in ("",):
                    self.update(cid, {"Ghi chú": f"[Không làm: {why}] {r.get('Ghi chú', '')}".strip()})
                else:
                    skipped.append(f"{cid}: đang '{cs}' — không bỏ tự động.")
                    continue
                done.append(f"{cid}: bỏ khỏi kế hoạch")
                continue
            ch = {k: v for k, v in p.items() if k not in ("Content ID", "_bo", "_ly_do")}
            hit = [k for k in ch if k in locked]
            if hit and ca in ("Đã duyệt", "Chờ duyệt"):
                if cs not in NOT_STARTED:
                    skipped.append(f"{cid}: đã bắt đầu viết ('{cs}') — không đổi {', '.join(hit)}; mở lại chữ hoặc tạo bài mới.")
                    continue
                if ca == "Đã duyệt":
                    self.move(cid, "Cần xem xét lại", note=why)
                else:
                    self.move(cid, "Bản nháp")
                self.update(cid, ch)
                self.move(cid, "Chờ duyệt")
                again.append(cid)
            else:
                self.update(cid, ch)
                if ca in ("Bản nháp", "Cần chỉnh sửa"):
                    self.move(cid, "Chờ duyệt")
                    again.append(cid)
            done.append(f"{cid}: {', '.join(ch)}")
        if new_rows:
            ids = self.add("Calendar", new_rows)
            for i in ids:
                self.move(i, "Chờ duyệt")
            again += ids
            done.append(f"Thêm mới: {', '.join(ids)}")
        self.logged([], "Điều chỉnh Calendar", ", ".join(again) or "-", "Áp dụng phương án", "", "Chờ duyệt" if again else "", confirm.strip(), note)
        return {"da_ap_dung": done, "bo_qua": skipped, "cho_duyet_02": again}

    # ------------------------------------------------------------ PL07: hiệu quả theo nhóm
    def performance_by(self, by, metric=None, ratio=None):
        fields = {"Kênh": lambda p, c: p.get("Kênh") or c.get("Kênh chính", ""), "Format": lambda p, c: c.get("Format gốc", ""),
                  "Content Pillar": lambda p, c: p.get("Content Pillar") or c.get("Content Pillar", ""),
                  "Giai đoạn phễu": lambda p, c: STAGE_LABEL.get(stage_of(c), stage_of(c)), "Angle": lambda p, c: p.get("Angle / Hook") or c.get("Angle", ""),
                  "Thứ": lambda p, c: ["T2", "T3", "T4", "T5", "T6", "T7", "CN"][pdate(p.get("Ngày đăng")).weekday()] if pdate(p.get("Ngày đăng")) else "",
                  "Tuần": lambda p, c: week_of({"Ngày đăng dự kiến": p.get("Ngày đăng")}),
                  "Organic / Paid": lambda p, c: p.get("Organic / Paid", ""),
                  "Tuyến Content": lambda p, c: self.meta("Calendar", c, "Tuyến Content"),
                  "Nguồn Content": lambda p, c: self.meta("Calendar", c, "Nguồn Content"),
                  "Loại phân phối": lambda p, c: self.meta("Calendar", c, "Loại phân phối")}
        if by not in fields:
            raise SheetError(f"--theo phải là: {', '.join(fields)}")
        cal = {r["Content ID"]: r for r in self._safe("Calendar")}

        def num(v):
            try:
                return float(str(v).replace(".", "").replace(",", ".").replace("%", "").strip()) if str(v).strip() else None
            except ValueError:
                return None

        def med(xs):
            xs = sorted(x for x in xs if x is not None)
            n = len(xs)
            return None if not n else (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)
        metrics = [metric] if metric else ["Lượt xem", "Lượt tiếp cận", "Click", "Inbox", "Lead", "Lead phù hợp", "Đơn hàng"]
        groups = {}
        for p in self._safe("Performance"):
            key = fields[by](p, cal.get(p.get("Content ID"), {})) or "(trống)"
            groups.setdefault(key, []).append(p)
        out = []
        for k, ps in groups.items():
            row = {by: k, "Số lần đo": len(ps), "Bài": ", ".join(sorted({p.get('Content ID', '') for p in ps}))}
            for m in metrics:
                row[m] = med([num(p.get(m)) for p in ps])
            if ratio:
                a, b = ratio
                vals = [num(p.get(a)) / num(p.get(b)) * 1000 for p in ps if num(p.get(a)) is not None and num(p.get(b))]
                row[f"{a} / 1000 {b}"] = round(med(vals), 2) if vals else None
            row["Lưu ý"] = "ít mẫu (<3) — chỉ là tín hiệu" if len(ps) < 3 else ""
            mocs = {p.get("Mốc đo") for p in ps}
            if len(mocs) > 1:
                row["Lưu ý"] = (row["Lưu ý"] + "; " if row["Lưu ý"] else "") + f"trộn nhiều mốc đo ({', '.join(sorted(m for m in mocs if m))})"
            out.append(row)
        return out

    # ------------------------------------------------------------ Bước B (phễu): bản đồ phễu hiện tại + tín hiệu điểm nghẽn
    def funnel_report(self, tu=None, den=None):
        """Đếm bài gốc theo giai đoạn × tuyến, cộng số liệu 06 Performance theo giai đoạn (Content Level / Marketing Level).
        Chỉ mô tả + gợi ý chỗ cần xem — không tự kết luận điểm nghẽn."""
        cal = [r for r in self._safe("Calendar") if "[Không làm" not in r.get("Ghi chú", "")]
        cal = [r for r in cal if not tu or not pdate(r.get("Ngày đăng dự kiến")) or pdate(r["Ngày đăng dự kiến"]) >= pdate(tu)]
        cal = [r for r in cal if not den or not pdate(r.get("Ngày đăng dự kiến")) or pdate(r["Ngày đăng dự kiến"]) <= pdate(den)]
        by_id = {r["Content ID"]: r for r in self._safe("Calendar")}

        def num(v):
            try:
                return float(str(v).replace(".", "").replace(",", ".").replace("%", "").strip()) if str(v).strip() else None
            except ValueError:
                return None
        content_lv = ["Lượt xem", "Lượt lưu", "Chia sẻ", "Click", "Inbox"]
        mkt_lv = ["Lead", "Lead phù hợp", "Đơn hàng"]
        rows, signals = [], []
        perf = self._safe("Performance")
        for s in STAGES:
            roots = [r for r in cal if not r.get("Parent Content ID") and stage_of(r) == s]
            tuyen = {}
            for r in roots:
                t = self.meta("Calendar", r, "Tuyến Content") or "(chưa ghi tuyến)"
                tuyen[t] = tuyen.get(t, 0) + 1
            ps = [p for p in perf if stage_of(by_id.get(p.get("Content ID"), {})) == s]
            tot = {m: sum(num(p.get(m)) or 0 for p in ps) for m in content_lv + mkt_lv}
            has = {m: any(num(p.get(m)) is not None for p in ps) for m in content_lv + mkt_lv}
            row = {"Giai đoạn": STAGE_LABEL.get(s, s), "Bài gốc": len(roots),
                   "Tuyến": ", ".join(f"{k} ({v})" for k, v in sorted(tuyen.items(), key=lambda x: -x[1])), "Lần đo": len(ps)}
            for m in content_lv + mkt_lv:
                row[m] = int(tot[m]) if has[m] else None
            rows.append(row)
            lbl = STAGE_LABEL.get(s, s)
            if len(ps) >= 3 and (tot["Lượt xem"] or 0) > 0 and has["Inbox"] and has["Click"] and not (tot["Inbox"] or tot["Click"]):
                signals.append({"Giai đoạn": lbl, "Tín hiệu": "Có lượt xem nhưng gần như không ai đi tiếp (Click/Inbox = 0).",
                                "Nên xem": "Độ phù hợp đối tượng, thông điệp, CTA và đường dẫn sang bước tiếp — trước khi tăng bài bán hàng."})
            if len(ps) >= 3 and (tot["Inbox"] or tot["Lead"]) and has["Đơn hàng"] and not tot["Đơn hàng"]:
                signals.append({"Giai đoạn": lbl, "Tín hiệu": "Có Inbox/Lead nhưng chưa ghi nhận đơn hàng.",
                                "Nên xem": "Rào cản mua, Offer, chính sách, quy trình mua, tốc độ trả lời — có thể nằm ngoài Content (báo người phụ trách)."})
            if has["Lead"] and has["Lead phù hợp"] and tot["Lead"] >= 5 and tot["Lead phù hợp"] / tot["Lead"] < 0.3:
                signals.append({"Giai đoạn": lbl, "Tín hiệu": f"Lead phù hợp chỉ {tot['Lead phù hợp'] / tot['Lead']:.0%} số Lead.",
                                "Nên xem": "Thông điệp có thể hút sai tệp — xem lại Angle, nhóm khách, CTA."})
        if sum(r["Bài gốc"] for r in rows) >= 4 and not any(r["Bài gốc"] for r in rows if r["Giai đoạn"] == STAGE_LABEL["Sau mua"]):
            signals.append({"Giai đoạn": STAGE_LABEL["Sau mua"], "Tín hiệu": "Chưa có bài nào cho khách đã mua.",
                            "Nên xem": "Nếu khách cũ ít quay lại là vấn đề của doanh nghiệp → cân nhắc tuyến Chăm sóc / Cộng đồng / Tái mua."})
        st = self.strategy()["fields"]
        return {"bang": rows, "diem_nghen_strategy": [STAGE_LABEL.get(s, s) for s in bottleneck_stages(st)],
                "tin_hieu": signals, "luu_y": "Số liệu là tổng của các lần đo đã ghi (có thể trộn mốc 48 giờ/7 ngày). "
                "Tín hiệu chỉ để khoanh vùng — đối chiếu Research/CRM rồi người dùng quyết định điểm nghẽn."}
