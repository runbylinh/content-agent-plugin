"""Strategy & Planning nhiều tầng (Sprint 04): cơ hội Content (ST01), rà soát Strategy (ST04), khung kế hoạch theo tuần + tần suất (PL08–PL09),
giờ đăng theo dữ liệu / thử nghiệm (PL09), lịch sản xuất tính ngược hạn (PL10–PL11), rà soát tuần + chẩn đoán theo cấp (PL12).

Mọi hàm CHỈ ĐỌC, trừ `save_frame` (lưu khung đã được người dùng duyệt vào workspace, không đụng Google Sheets).
Thay đổi lịch vẫn đi qua phương án → `so-sanh-lich` → người dùng duyệt → `ap-dung-lich` / Duyệt 02.
"""
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from .common import SheetError, Blocked, today
from .planning import (STAGES, STAGE_LABEL, LEAD_DAYS, DONE_CT, fold, similar, pdate, week_of, split_list, stage_of,
                       bottleneck_stages, tuyen_group)

# Số ngày VIẾT (phần còn lại của LEAD_DAYS là sản xuất ảnh/video) — GIẢ ĐỊNH mặc định, thay bằng file năng lực.
WRITE_DAYS = {"Bài chữ": 2, "Email": 2, "Bài blog": 3, "Ảnh đơn": 1, "Carousel": 2, "Video ngắn": 2, "Video dài": 4, "Khác": 2}
PROD_DONE = ("Đạt QA", "Hoàn thành")
MIN_MAU = 3          # tối thiểu số bài mỗi nhóm để so sánh (dưới mức này chỉ là tín hiệu)
DEFAULT_TZ = "GMT+7"


def parse_dt(s):
    """'2026-11-03 20:15' / '03/11/2026 8:05' / ISO → datetime (giờ có thể None)."""
    s = str(s or "").strip()
    if not s:
        return None, None
    m = re.search(r"(\d{1,2})[:hH](\d{2})", s)
    hm = (int(m.group(1)), int(m.group(2))) if m and int(m.group(1)) < 24 else None
    d = pdate(s.split(" ")[0].split("T")[0]) or pdate(s)
    return d, hm


def evidence(n):
    return "Chưa có dữ liệu" if n == 0 else ("Tín hiệu (ít mẫu)" if n < MIN_MAU else ("Vừa" if n <= 5 else "Khá"))


def num(v):
    try:
        return float(str(v).replace(".", "").replace(",", ".").replace("%", "").strip()) if str(v).strip() else None
    except ValueError:
        return None


def med(xs):
    xs = sorted(x for x in xs if x is not None)
    n = len(xs)
    return None if not n else (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)


def monday(d):
    return d - timedelta(days=d.weekday())


class KeHoachMixin:
    # ------------------------------------------------------------ lưu khung kế hoạch đã duyệt (workspace, không phải Sheets)
    def frame_path(self):
        return Path(self.ws) / "ke-hoach" / f"{self.ky}-khung.json"

    def saved_frame(self):
        p = self.frame_path()
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                raise SheetError(f"File khung kế hoạch hỏng: {p}")
        return None

    def save_frame(self, frame, confirm):
        if not confirm or len(confirm.strip()) < 2:
            raise Blocked("Thiếu --xac-nhan: chép lời người dùng duyệt khung kế hoạch.")
        frame = dict(frame, da_duyet={"loi_xac_nhan": confirm.strip(), "ngay": today(),
                                      "strategy": self.strategy()["fields"].get("Strategy ID", ""),
                                      "phien_ban": self.strategy()["fields"].get("Phiên bản", "")})
        p = self.frame_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(frame, ensure_ascii=False, indent=1), encoding="utf-8")
        return str(p)

    def _ctx(self, cap=None, moc=None):
        """Năng lực + mốc Campaign: truyền vào > khung đã lưu > rỗng."""
        fr = self.saved_frame() or {}
        return (cap if cap is not None else fr.get("nang_luc") or {}), (moc if moc is not None else fr.get("moc") or {})

    # ------------------------------------------------------------ ST01: Research → cơ hội Content
    def opportunities(self, words=None):
        pool = self.idea_pool(words)
        st = self.strategy()["fields"]
        research = {r["Research ID"]: r for r in self._safe("Research")}
        rows = []
        for i in pool["ideas"]:
            r = research.get(i["Research ID"], {})
            refs = re.findall(r"RS-(?:\d{4}-)?\d+", i["Insight ID"] + " " + i["Tham khảo"])
            found = [research[x] for x in refs if x in research]
            strong = [x for x in found if x.get("Mức kết luận") in ("Tín hiệu lặp lại", "Insight đã kiểm chứng") or x.get("Độ tin cậy") == "Cao"]
            kind = self.meta("Research", r, "Loại cơ hội") or ("Cơ hội" if fold(i["Idea"]).startswith("co hoi") else "Idea")
            flags = [f for f in i["Lưu ý"].split("; ") if f]
            if refs and len(found) < len(refs):
                flags.append(f"ID nguồn không tồn tại: {', '.join(x for x in refs if x not in research)}")
            if not self.meta("Research", r, "Nhiệm vụ Content"):
                flags.append("chưa gắn nhiệm vụ Content")
            rows.append({"ID": i["Research ID"], "Loại": kind, "Cơ hội / Idea": i["Idea"], "Nhóm khách": i["Nhóm khách"],
                         "Vấn đề / nhu cầu": r.get("Vấn đề / nhu cầu", ""), "Căn cứ": ", ".join(refs) or "(không có)",
                         "Bằng chứng": f"{len(found)} nguồn, {len(strong)} mạnh" if found else "không có",
                         "Nhiệm vụ Content": self.meta("Research", r, "Nhiệm vụ Content"), "Hướng Content": self.meta("Research", r, "Hướng Content"),
                         "Độ tin cậy": i["Độ tin cậy"], "Ưu tiên": i["Mức ưu tiên"], "Lý do ưu tiên": self.meta("Research", r, "Lý do ưu tiên"),
                         "Trạng thái": i["Trạng thái"], "Nhóm trùng": i["Nhóm trùng"], "Lưu ý": "; ".join(flags)})
        warn = []
        if not (st.get("Mục tiêu kinh doanh của kỳ") or "").strip() and not (st.get("Mục tiêu Content & KPI") or "").strip():
            warn.append("Chưa có mục tiêu kinh doanh / Marketing của kỳ (02 Strategy, business.md) — chưa xếp được ưu tiên theo mục tiêu. "
                        "Hỏi người dùng; không tự đặt mục tiêu.")
        if not rows:
            warn.append("01 Research chưa có dòng 'Cơ hội & Idea' — tổng hợp cơ hội từ Insight khách hàng / Content tham khảo trước (skill research).")
        return {"co_hoi": rows, "nhom_trung": pool["nhom_trung"], "canh_bao": warn,
                "tieu_chi": "Đánh giá định tính: hợp mục tiêu · bằng chứng Research · khả năng khác biệt · khả năng triển khai. "
                            "Không chấm điểm số khi thiếu dữ liệu đo."}

    # ------------------------------------------------------------ ST04: rà soát Strategy
    def review_strategy(self):
        st = self.strategy()
        f, table = st["fields"], st["table"]
        issues = []

        def add(level, group, where, problem, fix):
            issues.append({"Mức độ": level, "Nhóm": group, "Ở đâu": where, "Vấn đề": problem, "Đề xuất": fix})
        for c, why in (("Mục tiêu kinh doanh của kỳ", "chưa biết Content phục vụ mục tiêu nào"),
                       ("Mục tiêu Content & KPI", "chưa đo được Strategy có hiệu quả không"),
                       ("Nhóm khách ưu tiên", "chưa xây được hành trình khách hàng")):
            if not (f.get(c) or "").strip():
                add("Cao", "Thiếu đầu vào", c, f"Ô '{c}' trống — {why}.", "Hỏi người dùng / đọc business.md, Marketing Plan. Không tự dựng mục tiêu.")
        if not (f.get("Căn cứ Brief ID / Research ID") or "").strip() and not any(r.get("Căn cứ Research ID") for r in table):
            add("Trung bình", "Bằng chứng", "Căn cứ", "Strategy không dẫn Research ID nào.",
                "Ghi căn cứ (RS-…) hoặc đánh dấu rõ các lựa chọn là 'Giả định chưa xác nhận'.")
        research = {r["Research ID"] for r in self._safe("Research")}
        refs = re.findall(r"RS-(?:\d{4}-)?\d+", " ".join([f.get("Căn cứ Brief ID / Research ID", "")] + [r.get("Căn cứ Research ID", "") for r in table]))
        missing = sorted({x for x in refs if x not in research})
        if missing:
            add("Cao", "Bằng chứng", ", ".join(missing), "Strategy dẫn Research ID không có trong 01 Research.", "Sửa ID căn cứ hoặc bổ sung Research.")
        groups = split_list(f.get("Nhóm khách ưu tiên", ""))
        jtext = fold(" ".join(f.get(k, "") for k in ("Vấn đề / Insight trọng tâm", "Hành trình khách hàng & điểm nghẽn")))
        if len(groups) >= 2:
            lack = [g for g in groups if " ".join(fold(g).split()[:2]) not in jtext]
            if lack:
                add("Trung bình", "Hành trình", ", ".join(lack), f"Có {len(groups)} nhóm khách nhưng chưa có Funnel Map / điểm nghẽn cho: {', '.join(lack)}.",
                    "Lập Funnel Map riêng cho từng nhóm có hành trình khác nhau (pheu.md mục 5), ghi vào ô hành trình.")
        if not bottleneck_stages(f) and "gia thuyet" not in jtext:
            add("Thấp", "Hành trình", "Điểm nghẽn", "Chưa ghi 'Điểm nghẽn: <giai đoạn>' (kể cả dạng giả thuyết).",
                "Ghi điểm nghẽn có căn cứ, hoặc 'Điểm nghẽn: <giai đoạn> (giả thuyết)' + cách kiểm chứng.")
        pillars = {}
        for r in table:
            if r.get("Content Pillar"):
                pillars.setdefault(r["Content Pillar"], []).append(r)
        if len(pillars) > 6:
            add("Trung bình", "Pillar", f"{len(pillars)} Pillar", "Quá nhiều Pillar — dễ phân mảnh, mỗi Pillar ít bài.",
                "Gộp Pillar gần nhau; nhu cầu nhỏ là Topic hoặc tuyến, không phải Pillar (thường 3–5).")
        names = list(pillars)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if similar(a, b) >= 0.75:
                    add("Trung bình", "Pillar", f"{a} / {b}", "Hai Pillar gần trùng tên/nội dung.", "Gộp làm một, phân biệt bằng tuyến hoặc Angle.")
        for p, rs in pillars.items():
            w = sum(num(r.get("Tỷ trọng")) or 0 for r in rs)
            if 0 < w < 0.1 and len(pillars) > 3:
                add("Thấp", "Pillar", p, f"Pillar chỉ chiếm {w:.0%} — có thể là Topic hơn là Pillar.", "Cân nhắc gộp vào Pillar khác.")
            if not any(r.get("Căn cứ Research ID") for r in rs):
                add("Thấp", "Bằng chứng", p, "Pillar không có Căn cứ Research ID.", "Ghi căn cứ hoặc đánh dấu giả định.")
            if not any(r.get("KPI tham chiếu") for r in rs):
                add("Thấp", "KPI", p, "Pillar chưa có KPI tham chiếu.", "Ghi KPI Content Level và Marketing Level liên quan.")
        seen = {}
        for r in table:
            k = (r.get("Content Pillar"), r.get("Kênh"))
            if all(k):
                seen[k] = seen.get(k, 0) + 1
        for k, n in seen.items():
            if n > 1:
                add("Thấp", "Bảng kế hoạch", f"{k[0]} × {k[1]}", f"Cặp Pillar × Kênh lặp {n} dòng.", "Gộp, hoặc phân biệt rõ giai đoạn/tuyến ở mỗi dòng.")
        stages = {stage_of(r) for r in table if stage_of(r)}
        for s in bottleneck_stages(f):
            if s not in stages:
                add("Cao", "Phễu", STAGE_LABEL.get(s, s), f"Điểm nghẽn ở {STAGE_LABEL.get(s, s)} nhưng bảng kế hoạch không có dòng nào cho giai đoạn này.",
                    "Thêm dòng Pillar × Kênh với tuyến giải quyết điểm nghẽn (pheu.md mục 7).")
        if table and not stages:
            add("Trung bình", "Phễu", "Bảng kế hoạch", "Chưa gắn giai đoạn phễu cho dòng nào.", "Ghi Giai đoạn phễu để có Content Funnel Matrix.")
        lines = {}
        for r in table:
            t = re.search(r"\[Tuyến:\s*([^\]]+)\]", r.get("Ghi chú", ""))
            if t:
                lines.setdefault((stage_of(r), fold(t.group(1))), []).append(r.get("Content Pillar"))
        for (s, t), ps in lines.items():
            if len(set(ps)) >= 3:
                add("Thấp", "Tuyến Content", f"{STAGE_LABEL.get(s, s)}", f"{len(set(ps))} Pillar cùng dùng một tuyến ở cùng giai đoạn.",
                    "Kiểm trùng — có thể các Pillar đang lặp nhau.")
        alloc = f.get("Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)", "")
        if re.search(r"\d+\s*%?\s*/\s*\d+", alloc) and not re.search(r"(vì|do|căn cứ|giả|điểm nghẽn|thử)", alloc, re.I):
            add("Thấp", "Phễu", "Phân bổ phễu", "Tỷ lệ phễu không kèm căn cứ.", "Ghi lý do (điểm nghẽn, mục tiêu) hoặc đánh dấu tỷ lệ thử nghiệm.")
        if re.search(r"\b\d{1,2}[:hH]\d{2}\b|thứ\s*(2|3|4|5|6|7|hai|ba|tư|năm|sáu|bảy)\b", " ".join(str(v) for v in f.values()), re.I):
            add("Thấp", "Phạm vi", "Strategy", "Strategy có ngày/giờ đăng cụ thể.", "Ngày giờ thuộc Planning/Calendar — chỉ giữ định hướng tần suất, kênh.")
        order = {"Cao": 0, "Trung bình": 1, "Thấp": 2}
        issues.sort(key=lambda x: order[x["Mức độ"]])
        return {"strategy": f.get("Strategy ID", ""), "phien_ban": f.get("Phiên bản", ""), "trang_thai": f.get("Trạng thái duyệt Strategy", ""),
                "so_pillar": len(pillars), "giai_doan_co": [STAGE_LABEL.get(s, s) for s in STAGES if s in stages], "van_de": issues,
                "luu_y": "Chỉ đề xuất. Strategy đã duyệt → sửa qua `sheet strategy revise` + Duyệt 01; không tự sửa bản đã duyệt."}

    # ------------------------------------------------------------ PL08 + PL09: khung kế hoạch theo tuần + tần suất
    def plan_frame(self, tu=None, so_tuan=4, cap=None, moc=None, hom_nay=None):
        st = self.strategy()
        f, table = st["fields"], st["table"]
        if f.get("Trạng thái duyệt Strategy") != "Đã duyệt":
            raise Blocked(f"Strategy {f.get('Strategy ID') or '(chưa có)'} đang '{f.get('Trạng thái duyệt Strategy')}' — "
                          "khung kế hoạch chỉ lập từ Strategy ĐÃ DUYỆT. Có thể trình bày dự thảo bằng lời, không lưu.")
        cap, moc = self._ctx(cap, moc)
        now_d = pdate(hom_nay) or date.today()
        start = monday(pdate(tu) or now_d + timedelta(days=(7 - now_d.weekday()) % 7 or 7))
        so_tuan = max(1, int(so_tuan))
        weeks = [start + timedelta(days=7 * i) for i in range(so_tuan)]
        # nhu cầu theo Strategy
        need_fmt, slots_ch, support = {}, {}, {}
        for r in table:
            n = num(r.get("Số bài / tuần")) or 0
            fmt, ch = r.get("Format chủ đạo") or "Khác", r.get("Kênh") or "Khác"
            slots_ch[ch] = slots_ch.get(ch, 0) + n
            if (r.get("Vai trò kênh") or "") == "Hỗ trợ":
                support[ch] = support.get(ch, 0) + n
            else:
                need_fmt[fmt] = need_fmt.get(fmt, 0) + n
        per_fmt = cap.get("bai_moi_tuan", {})
        rep_cap = cap.get("chuyen_the_moi_tuan")
        freq, risks = [], []
        for fmt, n in sorted(need_fmt.items(), key=lambda x: -x[1]):
            c = per_fmt.get(fmt)
            prop = n if c is None else min(n, c)
            freq.append({"Format gốc": fmt, "Strategy muốn / tuần": n, "Năng lực / tuần": c if c is not None else "chưa có (giả định)",
                         "Đề xuất gốc / tuần": prop})
            if c is not None and n > c:
                risks.append(f"{fmt}: Strategy muốn {n:g}/tuần, năng lực {c}/tuần → giảm bài ưu tiên thấp, đổi Format nhẹ hơn hoặc dùng chuyển thể.")
        rep_need = sum(support.values())
        rep_prop = rep_need if rep_cap is None else min(rep_need, rep_cap)
        if rep_cap is not None and rep_need > rep_cap:
            risks.append(f"Chuyển thể: kênh hỗ trợ cần {rep_need:g}/tuần, năng lực chuyển thể {rep_cap}/tuần.")
        # lịch sử đăng thật theo kênh (4 tuần gần nhất)
        hist = {}
        for d in self._safe("Distribution"):
            dd, _ = parse_dt(d.get("Ngày đăng thực tế"))
            if dd and now_d - timedelta(days=28) <= dd <= now_d:
                hist[d.get("Kênh đăng", "")] = hist.get(d.get("Kênh đăng", ""), 0) + 1
        channels = []
        for ch, n in sorted(slots_ch.items(), key=lambda x: -x[1]):
            channels.append({"Kênh": ch, "Lượt đăng / tuần (Strategy)": n, "Trong đó chuyển thể": support.get(ch, 0),
                             "Thực tế 4 tuần qua / tuần": round(hist.get(ch, 0) / 4, 1) if hist else "chưa có dữ liệu",
                             "Ghi chú": "tần suất thử nghiệm — chưa có lịch sử" if not hist.get(ch) else ""})
        # khung từng tuần
        cal = [r for r in self._safe("Calendar") if "[Không làm" not in r.get("Ghi chú", "")]
        focus = bottleneck_stages(f)
        lead_max = max(dict(LEAD_DAYS, **cap.get("so_ngay_chuan_bi", {})).values())
        week_rows = []
        for w in weeks:
            wend = w + timedelta(days=6)
            items = [r for r in cal if pdate(r.get("Ngày đăng dự kiến")) and w <= pdate(r["Ngày đăng dự kiến"]) <= wend]
            camps = [c for c, m in moc.items() if (not pdate(m.get("tu")) or pdate(m.get("tu")) <= wend) and (not pdate(m.get("den")) or pdate(m.get("den")) >= w)]
            ending = [c for c in camps if pdate(moc[c].get("den")) and w <= pdate(moc[c]["den"]) <= wend]
            if ending:
                pri = "Chuyển đổi · hết Campaign " + ", ".join(ending)
            elif camps:
                pri = "Theo tiến độ Campaign: " + ", ".join(camps)
            elif focus:
                pri = "Điểm nghẽn: " + ", ".join(STAGE_LABEL.get(s, s) for s in focus)
            else:
                pri = "Theo Funnel Matrix (chưa ghi điểm nghẽn)"
            series = sorted({self.meta("Calendar", r, "Chuỗi / Series") for r in items} - {""})
            week_rows.append({"Tuần": f"{w.isoformat()} → {wend.isoformat()}", "Ưu tiên phễu": pri, "Campaign": ", ".join(camps),
                              "Đã có trong lịch": f"{sum(1 for r in items if not r.get('Parent Content ID'))} gốc / {len(items)} lượt",
                              "Đã duyệt": sum(1 for r in items if r.get("Trạng thái duyệt Calendar") == "Đã duyệt"),
                              "Chuỗi": ", ".join(series), "Chốt lịch chi tiết trước": (w - timedelta(days=lead_max)).isoformat()})
        tot_orig = sum(x["Đề xuất gốc / tuần"] for x in freq)
        return {"strategy": f.get("Strategy ID", ""), "phien_ban": f.get("Phiên bản", ""), "tu": start.isoformat(), "so_tuan": so_tuan,
                "tan_suat_format": freq, "kenh": channels,
                "san_luong_tuan": {"Nội dung gốc": tot_orig, "Chuyển thể": rep_prop, "Lượt đăng": tot_orig + rep_prop},
                "tuan": week_rows, "nguy_co": risks, "nang_luc": cap, "moc": moc,
                "gia_dinh": [] if per_fmt else ["Chưa có năng lực sản xuất — tần suất lấy theo Strategy, cần người dùng xác nhận (file nang-luc.json)."]}

    # ------------------------------------------------------------ PL09: giờ đăng
    def post_times(self, kenh=None, fmt=None, metric="Lượt xem", moc_do="7 ngày", khung=None):
        """So sánh kết quả theo khung giờ đăng THỰC TẾ của các bài cùng kênh/Format/mốc đo. Không đủ mẫu → khuyên thử nghiệm."""
        cal = {r["Content ID"]: r for r in self._safe("Calendar")}
        dist = {}
        for d in self._safe("Distribution"):
            dist.setdefault((d.get("Content ID"), d.get("Kênh đăng")), d)
        bands = []
        for b in (khung or "05-09,09-12,12-14,14-18,18-21,21-24").split(","):
            a, z = b.split("-")
            bands.append((int(a), int(z), b))
        groups, no_time = {}, 0
        for p in self._safe("Performance"):
            c = cal.get(p.get("Content ID"), {})
            if kenh and p.get("Kênh") != kenh:
                continue
            if fmt and c.get("Format gốc") != fmt:
                continue
            if moc_do and p.get("Mốc đo") and p.get("Mốc đo") != moc_do:
                continue
            d = dist.get((p.get("Content ID"), p.get("Kênh")), {})
            _, hm = parse_dt(d.get("Ngày đăng thực tế") or p.get("Ngày đăng"))
            if not hm:
                no_time += 1
                continue
            band = next((lbl for a, z, lbl in bands if a <= hm[0] < z), "khác")
            groups.setdefault(band, []).append(num(p.get(metric)))
        rows = [{"Khung giờ": k, "Số bài": len(v), f"Trung vị {metric}": med(v), "Mức bằng chứng": evidence(len(v))}
                for k, v in sorted(groups.items())]
        enough = [r for r in rows if r["Số bài"] >= MIN_MAU]
        if len(enough) >= 2:
            best = max(enough, key=lambda r: r[f"Trung vị {metric}"] or 0)
            verdict = (f"Có thể so sánh {len(enough)} khung (mỗi khung ≥{MIN_MAU} bài). Khung '{best['Khung giờ']}' đang cao hơn về {metric} — "
                       "đây là tín hiệu, chưa phải 'giờ vàng'; kiểm lại nội dung các bài có tương đương không, và đối chiếu chỉ số gần mục tiêu (Inbox, Lead).")
        else:
            verdict = (f"Chưa đủ dữ liệu so sánh giờ đăng (cần ≥2 khung, mỗi khung ≥{MIN_MAU} bài cùng kênh/Format/mốc đo). "
                       "Dùng 2–3 khung thử nghiệm theo hành vi khách / thời điểm kinh doanh, ghi 'Thử nghiệm' ở Căn cứ giờ đăng.")
        return {"kenh": kenh or "(mọi kênh)", "format": fmt or "(mọi Format)", "chi_so": metric, "moc_do": moc_do, "bang": rows,
                "khong_co_gio": no_time, "ket_luan": verdict, "du_lieu": len(enough) >= 2}

    def time_test_plan(self, kenh, slots, tu=None, den=None, tz=DEFAULT_TZ, hom_nay=None):
        """Phương án xếp xen kẽ các khung thử nghiệm cho bài sắp tới của một kênh (chưa có giờ). Trả list cho so-sanh-lich / ap-dung-lich."""
        slots = [s.strip() for s in slots.split(",") if s.strip()]
        if len(slots) < 2:
            raise SheetError("Cần ít nhất 2 khung giờ để thử, ví dụ --thu \"12:00,20:00\".")
        for s in slots:
            if not re.fullmatch(r"\d{1,2}:\d{2}", s):
                raise SheetError(f"Khung giờ '{s}' phải dạng HH:MM.")
        now_d = pdate(hom_nay) or date.today()
        a, z = pdate(tu) or now_d, pdate(den) or now_d + timedelta(days=14)
        items = [r for r in self._safe("Calendar") if r.get("Kênh chính") == kenh and pdate(r.get("Ngày đăng dự kiến"))
                 and a <= pdate(r["Ngày đăng dự kiến"]) <= z and r.get("Trạng thái Content") not in ("Đã đăng", "Đã đo")
                 and not self.meta("Calendar", r, "Giờ đăng dự kiến")]
        items.sort(key=lambda r: pdate(r["Ngày đăng dự kiến"]))
        plan, skipped = [], []
        for i, r in enumerate(items):
            if r.get("Campaign / Hoạt động") and "[Giờ cố định" in r.get("Ghi chú", ""):
                skipped.append(r["Content ID"])
                continue
            s = slots[len(plan) % len(slots)]
            plan.append({"Content ID": r["Content ID"], "Giờ đăng dự kiến": s, "Múi giờ": tz,
                         "Căn cứ giờ đăng": f"Thử nghiệm {' vs '.join(slots)} — giả thuyết, so sánh khi mỗi khung ≥{MIN_MAU} bài cùng Format"})
        per = {s: sum(1 for p in plan if p["Giờ đăng dự kiến"] == s) for s in slots}
        note = [] if all(v >= MIN_MAU for v in per.values()) else [
            f"Trong khoảng này mỗi khung chỉ có {min(per.values()) if per else 0} bài — chưa đủ {MIN_MAU} để kết luận, cần chạy tiếp kỳ sau."]
        return {"phuong_an": plan, "moi_khung": per, "bo_qua": skipped, "luu_y": note}

    # ------------------------------------------------------------ PL10–PL11: lịch sản xuất tính ngược hạn
    def production_schedule(self, tu=None, den=None, cap=None, hom_nay=None):
        cap, _ = self._ctx(cap, None)
        lead = dict(LEAD_DAYS, **cap.get("so_ngay_chuan_bi", {}))
        wdays = dict(WRITE_DAYS, **cap.get("so_ngay_viet", {}))
        ad = int(cap.get("ngay_duyet", 1))
        now_d = pdate(hom_nay) or date.today()
        a, z = pdate(tu), pdate(den)
        tasks = {}
        for t in self._safe("Production"):
            tasks.setdefault(t.get("Content ID"), []).append(t)
        rows, late = [], []
        for r in self._safe("Calendar"):
            d = pdate(r.get("Ngày đăng dự kiến"))
            cs = r.get("Trạng thái Content", "")
            if not d or (a and d < a) or (z and d > z) or cs in ("Đã đăng", "Đã đo", "Tạm hoãn") or "[Không làm" in r.get("Ghi chú", ""):
                continue
            fmt = r.get("Format gốc") or "Khác"
            total = lead.get(fmt, lead["Khác"])
            wd = min(wdays.get(fmt, 2), total)
            pd_ = max(total - wd, 0)
            duyet_cuoi = d - timedelta(days=ad) if pd_ else None
            bat_dau_sx = (duyet_cuoi or d) - timedelta(days=pd_) if pd_ else None
            duyet_chu = (bat_dau_sx or d) - timedelta(days=ad)
            bat_dau_viet = duyet_chu - timedelta(days=wd)
            stage = "viết" if cs in ("", "Đã lên lịch", "Đang viết", "Cần sửa chữ") else ("duyệt chữ" if cs == "Chờ duyệt chữ" else "sản xuất")
            due = {"viết": bat_dau_viet, "duyệt chữ": duyet_chu, "sản xuất": bat_dau_sx or duyet_chu}[stage]
            flag = ""
            if stage == "viết" and bat_dau_viet < now_d:
                flag = f"trễ: lẽ ra bắt đầu viết {bat_dau_viet.isoformat()}"
            elif stage == "duyệt chữ" and duyet_chu < now_d:
                flag = f"trễ: lẽ ra duyệt chữ xong {duyet_chu.isoformat()}"
            hans = [pdate(t.get("Hạn hoàn thành")) for t in tasks.get(r["Content ID"], []) if t.get("Trạng thái sản xuất") not in PROD_DONE]
            over = [h for h in hans if h and h < now_d]
            if over:
                flag = (flag + "; " if flag else "") + f"phiếu sản xuất quá hạn {min(over).isoformat()}"
            if flag:
                late.append(r["Content ID"])
            rows.append({"Content ID": r["Content ID"], "Format": fmt, "Ngày đăng": d.isoformat(),
                         "Giờ": self.meta("Calendar", r, "Giờ đăng dự kiến"), "Bắt đầu viết": bat_dau_viet.isoformat(),
                         "Duyệt chữ (03) trước": duyet_chu.isoformat(), "Bắt đầu sản xuất": bat_dau_sx.isoformat() if bat_dau_sx else "-",
                         "Duyệt cuối (04) trước": duyet_cuoi.isoformat() if duyet_cuoi else "-", "Đang ở": cs or r.get("Trạng thái duyệt Calendar", ""),
                         "Người": r.get("Người phụ trách", ""), "Cảnh báo": flag})
        rows.sort(key=lambda x: x["Bắt đầu viết"])
        return {"bang": rows, "tre": late, "gia_dinh": {"so_ngay_chuan_bi": lead, "so_ngay_viet": wdays, "ngay_duyet": ad,
                                                       "nguon": "file năng lực / khung đã duyệt" if cap else "mặc định (giả định)"},
                "goi_y": "Ghi hạn vào phiếu: `sheet update <TASK-ID> --json '{\"Hạn hoàn thành\":\"YYYY-MM-DD\"}'`. Không kịp → dời ngày, giảm bài, "
                         "đổi Format nhẹ hơn, hoặc dùng bài dự phòng đã duyệt — trình phương án, chờ duyệt."}

    # ------------------------------------------------------------ PL12: rà soát tuần + chẩn đoán theo cấp
    def weekly_review(self, hom_nay=None, so_ngay=7, cap=None, moc=None):
        now_d = pdate(hom_nay) or date.today()
        back = now_d - timedelta(days=so_ngay)
        cap, moc = self._ctx(cap, moc)
        cal = {r["Content ID"]: r for r in self._safe("Calendar")}
        perf = []
        for p in self._safe("Performance"):
            d, _ = parse_dt(p.get("Ngày đăng"))
            c = cal.get(p.get("Content ID"), {})
            d = d or pdate(c.get("Ngày đăng dự kiến"))
            if d and back <= d < now_d:
                perf.append((p, c))
        diag = []

        def add(level_, ids, sign, ev, fix):
            diag.append({"Cấp": level_, "ID": ids, "Hiện tượng": sign, "Mức bằng chứng": ev, "Đề xuất": fix})
        # cấp bài: thấp hẳn so với bài cùng kênh + Format
        by_grp = {}
        for p, c in perf:
            by_grp.setdefault((p.get("Kênh"), c.get("Format gốc")), []).append((p, c))
        for (k, fm), xs in by_grp.items():
            m = med([num(p.get("Lượt xem")) for p, _ in xs])
            if len(xs) >= MIN_MAU and m:
                for p, c in xs:
                    v = num(p.get("Lượt xem"))
                    if v is not None and v < m * 0.4:
                        add("Content Item", p.get("Content ID"), f"Lượt xem {v:g} < 40% trung vị {k}/{fm} ({m:g}).", evidence(len(xs)),
                            "Xem Hook, cách mở, Format, phân phối của bài — sửa bài/biến thể, không đổi Strategy.")
        # hệ thống chuyển đổi: có inbox/click nhưng không lead/đơn
        ib = sum(num(p.get("Inbox")) or 0 for p, _ in perf) + sum(num(p.get("Click")) or 0 for p, _ in perf)
        ld = sum(num(p.get("Lead")) or 0 for p, _ in perf) + sum(num(p.get("Đơn hàng")) or 0 for p, _ in perf)
        if perf and ib >= 10 and ld == 0 and any(p.get("Lead") or p.get("Đơn hàng") for p, _ in perf):
            add("Hệ thống chuyển đổi", "-", f"{ib:g} Inbox/Click nhưng 0 Lead/đơn trong {so_ngay} ngày.", evidence(len(perf)),
                "Kiểm landing page, form, Offer, tốc độ trả lời Sales — báo người phụ trách; có thể không phải lỗi Content.")
        # cấp Strategy: một Pillar kém đều qua nhiều bài
        by_p = {}
        for p, c in perf:
            by_p.setdefault(c.get("Content Pillar") or p.get("Content Pillar") or "", []).append(num(p.get("Lead")) or 0)
        has_lead = any(str(p.get("Lead", "")).strip() for p, _ in perf)
        meds = {k: med(v) for k, v in by_p.items() if k}
        for k, v in by_p.items():
            if not k or not has_lead or meds.get(k) != 0:
                continue
            others = any(x and x > 0 for kk, x in meds.items() if kk != k)
            if len(v) >= 5 and others:
                add("Content Strategy", k, f"Pillar '{k}': {len(v)} bài, Lead trung vị 0 trong khi Pillar khác có Lead.", evidence(len(v)),
                    "Đề xuất xem lại vai trò Pillar/thông điệp ở kỳ rà soát Strategy — chưa sửa Strategy đã duyệt.")
            else:
                add("Content Strategy", k, f"Pillar '{k}' chưa có Lead ({len(v)} bài{'' if others else ', chưa có Pillar khác để so'}).", "Chưa đủ bằng chứng",
                    "Theo dõi thêm, kiểm CTA/điểm chuyển đổi; không kết luận Strategy sai từ vài bài trong một tuần.")
        # cấp lịch
        nxt = self.review_calendar(tu=now_d.isoformat(), den=(now_d + timedelta(days=13)).isoformat(), cap=cap, hom_nay=now_d.isoformat(), moc=moc)
        for it in nxt["van_de"]:
            if it["Nhóm"] in ("Phễu", "Tuyến Content", "Nguồn lực", "Campaign", "Không kịp tiến độ", "Sản xuất quá hạn", "Quá hạn"):
                add("Content Calendar", it["ID"], it["Vấn đề"], it["Mức độ"], it["Đề xuất"])
        new_rs = [r["Research ID"] for r in self._safe("Research")
                  if (pdate(r.get("Ngày thu thập")) and pdate(r["Ngày thu thập"]) >= back) or r.get("Trạng thái Research") == "Idea đề xuất"]
        pend = {"Calendar chờ Duyệt 02": [r["Content ID"] for r in cal.values() if r.get("Trạng thái duyệt Calendar") == "Chờ duyệt"],
                "Chữ chờ Duyệt 03": [t["Task ID"] for t in self._safe("Production") if t.get("Trạng thái duyệt chữ") == "Chờ duyệt"],
                "Chờ duyệt cuối 04": [t["Task ID"] for t in self._safe("Production") if t.get("Trạng thái duyệt cuối") == "Chờ duyệt"]}
        camps = [f"{c} ({m.get('tu', '?')} → {m.get('den', '?')})" for c, m in moc.items()
                 if not pdate(m.get("den")) or pdate(m["den"]) >= now_d]
        return {"khoang": f"{back.isoformat()} → {(now_d - timedelta(days=1)).isoformat()}", "so_lan_do": len(perf),
                "chan_doan": diag, "research_moi": new_rs, "campaign": camps, "cho_duyet": pend,
                "lich_14_ngay": {"so_bai": nxt["so_bai"], "phan_bo_pheu": nxt["phan_bo_pheu"], "phan_bo_tuyen": nxt.get("phan_bo_tuyen", {})},
                "nguyen_tac": "Không đổi Content Strategy vì vài bài kém trong một tuần. Đề xuất thay đổi lịch → phương án (giữ / thêm / đổi thứ tự / dời / "
                              "đổi Format / chuyển thể / bỏ / chỉnh tần suất) → `so-sanh-lich` (trước/sau) → người dùng duyệt → `ap-dung-lich`."}
