"""Writing (Sprint 02): chọn hướng dẫn viết theo nền tảng / mục tiêu / Format, kiểm bản viết theo loại, sửa đúng một phần,
so sánh và quản lý phiên bản, đổi phiếu sản xuất sang bản đã duyệt mới.

Quy tắc phiên bản: V1 bản nháp → Chờ duyệt → Đã duyệt (lưu ở _Log duyệt). Sửa sau duyệt = V(n+1) "Đang chỉnh sửa";
phiếu ảnh/video vẫn giữ bản cũ cho tới khi `sheet doi-ban` (bản mới đã duyệt) — không bao giờ tự thay.
"""
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

from .common import (Blocked, SheetError, REOPENABLE_CT, TEXT_FORMATS, split_sections, norm_label, ver_parse, ver_fmt)
from .planning import fold

TEXT_COL = "Hook / Caption / Kịch bản"

# Loại viết → tài liệu hướng dẫn (references/viet/…) — chọn MỘT hướng dẫn chuyên biệt, không dùng công thức chung
WRITE_TYPES = {
    "TikTok – Tiếp cận": ["tiktok.md#A"], "TikTok – Chuyên môn": ["tiktok.md#B"], "TikTok – Chuyển đổi": ["tiktok.md#C"],
    "TikTok – Chuỗi": ["tiktok.md#D"], "YouTube Shorts": ["youtube-shorts.md"], "YouTube dài": ["youtube-dai.md"],
    "Ads – Meta": ["quang-cao.md#meta"], "Ads – TikTok": ["quang-cao.md#tiktok"], "Ads – YouTube": ["quang-cao.md#youtube"],
    "Facebook – Chuyên môn": ["facebook.md#chuyen-mon"], "Facebook – Kể chuyện": ["facebook.md#ke-chuyen"],
    "Facebook – Phân tích tình huống": ["facebook.md#tinh-huong"], "Facebook – Bán hàng": ["facebook.md#ban-hang"],
    "Caption ảnh đơn": ["facebook.md#anh-don"], "Caption carousel": ["facebook.md#carousel"], "Cộng đồng": ["facebook.md#cong-dong"],
    "Threads": ["threads.md"], "Email / Zalo": ["email-zalo.md"], "Bài blog": ["email-zalo.md#blog"],
}
IMG_FMT = ("Ảnh đơn", "Carousel")
VID_FMT = ("Video ngắn", "Video dài")
CLICHES = ["trong thời đại", "hãy cùng", "bí quyết vàng", "không thể bỏ qua", "đừng bỏ lỡ", "chắc chắn bạn sẽ", "điều kỳ diệu",
           "thay đổi cuộc đời", "siêu phẩm", "nâng tầm", "chạm đến trái tim", "trong bài viết này", "hành trình", "khám phá ngay",
           "bạn có biết rằng", "đỉnh cao", "tuyệt vời nhất", "giải pháp hoàn hảo", "không còn là nỗi lo"]
CLAIM_RX = re.compile(r"\d[\d.,]*\s*(?:%|k\b|K\b|nghìn|ngàn|triệu|tr\b|đ\b|đồng|vnđ|VND|lượt|khách|người|năm|tháng|ngày|giờ|lần|đơn|sao)", re.I)
CLAIM_WORDS = ["cam kết", "bảo hành", "hoàn tiền", "duy nhất", "số 1", "tốt nhất", "100%", "miễn phí", "freeship", "giảm giá",
               "ưu đãi", "tặng", "chứng nhận", "an toàn tuyệt đối", "hiệu quả ngay"]


def has(text, *keys):
    t = fold(text)
    return any(fold(k) in t for k in keys)


class WritingMixin:
    # ------------------------------------------------------------ chọn hướng viết
    def infer_type(self, row):
        t = self.meta("Calendar", row, "Loại viết")
        if t:
            return t
        ch, fm = row.get("Kênh chính", ""), row.get("Format gốc", "")
        goal = " ".join([row.get("Mục tiêu Content", ""), row.get("Campaign / Hoạt động", ""), row.get("Ghi chú", "")])
        stage = row.get("Giai đoạn phễu", "")
        ads = has(goal, "quảng cáo", "ads", "paid", "chạy ads")
        if ads:
            return {"TikTok": "Ads – TikTok", "YouTube": "Ads – YouTube"}.get(ch, "Ads – Meta")
        if fm == "Video dài":
            return "YouTube dài"
        if fm == "Video ngắn":
            if ch == "YouTube":
                return "YouTube Shorts"
            return {"Chuyển đổi": "TikTok – Chuyển đổi", "Cân nhắc": "TikTok – Chuyên môn"}.get(stage, "TikTok – Tiếp cận")
        if fm == "Carousel":
            return "Caption carousel"
        if fm == "Ảnh đơn":
            return "Caption ảnh đơn"
        if ch == "Threads":
            return "Threads"
        if ch in ("Email", "Zalo OA") or fm == "Email":
            return "Email / Zalo"
        if ch == "Website / Blog" or fm == "Bài blog":
            return "Bài blog"
        if has(goal, "cộng đồng", "group"):
            return "Cộng đồng"
        return {"Chuyển đổi": "Facebook – Bán hàng", "Cân nhắc": "Facebook – Phân tích tình huống"}.get(stage, "Facebook – Chuyên môn")

    def guide(self, ct):
        _, row = self.get_row(ct, "Calendar")
        t = self.infer_type(row)
        if t not in WRITE_TYPES:
            raise SheetError(f"Loại viết '{t}' không có trong thư viện. Có: {', '.join(WRITE_TYPES)}")
        fm = row.get("Format gốc", "")
        docs = ["viet/chon-huong-viet.md"] + ["viet/" + x for x in WRITE_TYPES[t]]
        if fm == "Carousel" or t == "Caption carousel":
            docs.append("viet/brief-anh.md#carousel")
        elif fm == "Ảnh đơn":
            docs.append("viet/brief-anh.md#anh-don" if not t.startswith("Ads") else "viet/brief-anh.md#quang-cao")
        elif fm in VID_FMT:
            docs.append("viet/brief-video.md#" + ("quang-cao" if t.startswith("Ads") else "dai" if fm == "Video dài" else "ngan"))
            if fm == "Video dài":
                docs.append("viet/brief-anh.md#thumbnail")
        if self.meta("Calendar", row, "Chuỗi / Series") and "tiktok.md#D" not in " ".join(docs) and fm == "Video ngắn":
            docs.append("viet/tiktok.md#D")
        if row.get("Parent Content ID"):
            docs.append("viet/chuyen-the.md")
        docs.append("viet/qa-theo-loai.md")
        ask = [c for c in ("Mục tiêu Content", "Nhóm khách", "CTA") if not row.get(c)]
        confirm = []
        if t.startswith("Ads") or t in ("TikTok – Chuyển đổi", "Facebook – Bán hàng"):
            confirm.append("Offer / giá / điều kiện / bằng chứng đã xác nhận (business.md hoặc lời người dùng) — thiếu thì hỏi, không tự tạo")
        return {"Content ID": ct, "loai_viet": t, "tu_dong_nhan_dien": not self.meta("Calendar", row, "Loại viết"),
                "kenh": row.get("Kênh chính"), "format": fm, "giai_doan": row.get("Giai đoạn phễu"), "doc": docs,
                "thieu_thong_tin": ask, "can_xac_nhan": confirm}

    # ------------------------------------------------------------ bản viết của một Content
    def _wtask(self, ref):
        if ref.startswith("TASK-"):
            _, t = self.get_row(ref, "Production")
            return t
        w = self.tasks_of(ref, writing=True)
        if not w:
            raise SheetError(f"{ref} chưa có phiếu viết.")
        return w[0]

    def _text(self, task):
        text = task.get(TEXT_COL, "")
        f = self.ws / "nhap" / f"{task.get('Content ID')}.md"
        src = "ô"
        if f.exists() and len(f.read_text(encoding="utf-8")) > len(text):
            text, src = f.read_text(encoding="utf-8"), str(f.relative_to(self.ws))
        return text, src

    def _sources_blob(self, row):
        blob = []
        for name in ("business.md", "brand.md"):
            p = self.ws / name
            if p.exists():
                blob.append(p.read_text(encoding="utf-8"))
        blob.append(" ".join(str(v) for v in row.values()))
        for ref in re.findall(r"RS-(?:\d{4}-)?\d+", " ".join(str(v) for v in row.values())):
            r = self.find(ref, "Research")
            if r:
                blob.append(" ".join(str(v) for v in r.values()))
        return "\n".join(blob)

    # ------------------------------------------------------------ kiểm bản viết theo loại (WR05 + QA)
    def check_text(self, ct):
        _, row = self.get_row(ct, "Calendar")
        task = self._wtask(ct)
        text, src = self._text(task)
        brief = task.get("Brief ảnh / video", "")
        t = self.infer_type(row)
        fm = row.get("Format gốc", "")
        must, should, ok = [], [], []
        secs = split_sections(text)
        labels = [norm_label(l) for l, _ in secs]
        scenes = [b for l, b in secs if norm_label(l).startswith("cảnh")]
        pages = [b for l, b in secs if norm_label(l).startswith("trang")]
        chapters = [b for l, b in secs if norm_label(l).startswith(("chương", "phần"))]

        def sec(*names):
            for l, b in secs:
                if any(norm_label(l).startswith(n.lower()) for n in names):
                    return b
            return ""
        if not text.strip():
            return {"Content ID": ct, "loai_viet": t, "phai_sua": ["Chưa có bản viết."], "nen_sua": [], "dat": [], "nguon_ban_viet": src}
        hook = sec("hook", "mở đầu", "tiêu đề") or (secs[0][1] if secs else "")
        if not hook:
            must.append("Không thấy phần mở đầu/Hook (ghi nhãn HOOK: hoặc TIÊU ĐỀ:).")
        cta = sec("cta", "kêu gọi")
        if not cta and not has(text[-400:], "inbox", "nhắn", "bình luận", "lưu", "theo dõi", "đăng ký", "mua", "đặt", "link", "comment", "follow"):
            must.append("Thiếu CTA (ghi nhãn CTA:) hoặc lời kêu gọi ở cuối.")
        # theo loại
        if fm == "Video ngắn" or t.startswith(("TikTok", "Ads – TikTok")) or t == "YouTube Shorts":
            if len(scenes) < 2:
                must.append("Kịch bản video ngắn cần trình tự các đoạn [Cảnh 1], [Cảnh 2]…")
            for i, b in enumerate(scenes, 1):
                miss = [n for n, keys in (("lời thoại", ("lời", "thoại", "nói")), ("cảnh/visual", ("cảnh quay", "hình", "visual", "quay")),
                                          ("chữ trên màn hình", ("chữ", "text"))) if not has(b, *keys)]
                if miss:
                    should.append(f"[Cảnh {i}] thiếu {', '.join(miss)}.")
            if not has(text, "payoff", "kết quả", "kết luận", "chốt"):
                should.append("Chưa thấy Payoff/kết quả cuối video (ghi PAYOFF: hoặc đoạn chốt).")
            if t == "YouTube Shorts" and not sec("tiêu đề"):
                should.append("YouTube Shorts nên có TIÊU ĐỀ:.")
        if fm == "Video dài" or t == "YouTube dài":
            if len(chapters) < 3:
                must.append("YouTube dài cần dàn ý theo chương: [Chương 1]… (ít nhất 3).")
            for i, b in enumerate(chapters, 1):
                if not has(b, "ví dụ", "demo", "bằng chứng", "minh họa", "minh hoạ", "case", "số liệu"):
                    should.append(f"[Chương {i}] chưa có ví dụ / demo / bằng chứng.")
            for n in ("tiêu đề", "mô tả"):
                if not sec(n):
                    should.append(f"Thiếu {n.upper()}: cho YouTube.")
            if not has(text, "tổng kết", "tóm lại", "kết thúc"):
                should.append("Thiếu phần tổng kết.")
            if not has(text + brief, "thumbnail"):
                should.append("Chưa có Brief thumbnail.")
        if t.startswith("Ads"):
            for n, keys in (("Offer", ("offer", "ưu đãi", "giá")), ("bằng chứng", ("bằng chứng", "review", "chứng minh", "kết quả thật")),
                            ("nhóm khách / vấn đề", ("nhóm khách", "vấn đề", "đối tượng"))):
                if not has(text, *keys):
                    must.append(f"Kịch bản quảng cáo thiếu {n}.")
            if sum(1 for l in labels if re.match(r"(bản|hook|phiên bản|angle)\s*[a-z0-9]\b", l)) < 2:
                should.append("Quảng cáo nên có ≥2 phiên bản Hook/Angle để thử nghiệm ([Bản A], [Bản B]).")
        if fm == "Carousel" or t == "Caption carousel":
            if len(pages) < 3:
                must.append("Carousel cần nội dung từng trang [Trang 1]… (ít nhất 3).")
            cap = sec("caption")
            if not cap:
                must.append("Carousel thiếu CAPTION: đi kèm.")
            elif pages:
                page_txt = fold(" ".join(pages))
                sents = [fold(s) for s in re.split(r"[.!?\n]+", cap) if len(fold(s).split()) >= 5]
                copied = [s for s in sents if s in page_txt]
                if sents and len(copied) / len(sents) >= 0.5:
                    must.append("Caption carousel đang chép lại chữ trên các trang — caption phải bổ sung (bối cảnh, câu hỏi, CTA), không lặp.")
        if fm == "Ảnh đơn" or t == "Caption ảnh đơn":
            if not sec("tiêu đề", "chữ trên ảnh"):
                should.append("Ảnh đơn nên có TIÊU ĐỀ: / CHỮ TRÊN ẢNH: tách khỏi caption.")
            if not sec("caption"):
                must.append("Thiếu CAPTION: cho ảnh đơn.")
        if t.startswith("Facebook") or t in ("Cộng đồng",):
            if scenes:
                must.append("Bài Facebook đang viết dạng kịch bản video ([Cảnh …]) — viết lại thành bài đọc.")
            long_par = [p for p in re.split(r"\n\s*\n", text) if len(p) > 700]
            if long_par:
                should.append(f"{len(long_par)} đoạn quá dài (>700 ký tự) — khó đọc trên điện thoại.")
        if t == "Threads":
            parts = [b for l, b in secs if norm_label(l).startswith(("ý", "phần", "post", "bài"))] or re.split(r"\n\s*\n", text)
            big = [p for p in parts if len(p) > 500]
            if big:
                should.append(f"Threads: {len(big)} ý dài hơn 500 ký tự.")
        if t == "Email / Zalo" and not sec("tiêu đề"):
            must.append("Email/Zalo thiếu TIÊU ĐỀ:.")
        # phiên bản không chép bài gốc
        if row.get("Parent Content ID"):
            pw = self.tasks_of(row["Parent Content ID"], writing=True)
            if pw and pw[0].get(TEXT_COL):
                sc = SequenceMatcher(None, fold(pw[0][TEXT_COL]), fold(text)).ratio()
                if sc >= 0.8:
                    must.append(f"Phiên bản giống bài gốc {row['Parent Content ID']} tới {sc:.0%} — phải viết lại Hook, cấu trúc, độ dài, CTA cho nền tảng mới.")
                else:
                    ok.append(f"Khác bài gốc đủ nhiều (giống {sc:.0%}).")
        # Brief cho sản xuất
        needs_brief = fm in IMG_FMT + VID_FMT
        if needs_brief:
            if not brief.strip():
                must.append("Format cần sản xuất nhưng chưa có Brief ảnh / video.")
            else:
                req = ([("tỷ lệ/kích thước", ("tỷ lệ", "kích thước", "9:16", "4:5", "1:1", "16:9")), ("kênh/vị trí", ("kênh", "nền tảng", "vị trí")),
                        ("thời lượng", ("thời lượng", "giây", "phút")), ("cảnh quay/footage", ("cảnh", "footage", "quay")),
                        ("tư liệu", ("tư liệu", "footage", "link")), ("phần không được đổi", ("không được", "giữ nguyên", "không đổi"))]
                       if fm in VID_FMT else
                       [("tỷ lệ/kích thước", ("tỷ lệ", "kích thước", "4:5", "1:1", "16:9", "px")), ("kênh", ("kênh", "nền tảng")),
                        ("Brand Guidelines", ("brand", "màu", "font", "logo")), ("tư liệu", ("tư liệu", "ảnh", "link")),
                        ("giới hạn", ("không được", "giữ nguyên", "giới hạn"))])
                miss = [n for n, keys in req if not has(brief, *keys)]
                if miss:
                    must.append(f"Brief thiếu: {', '.join(miss)}.")
                else:
                    ok.append("Brief đủ trường chính.")
        elif fm in TEXT_FORMATS and brief.strip() and has(brief, "dựng", "cảnh quay"):
            should.append("Bài chữ nhưng Brief lại mô tả dựng video — kiểm lại Format.")
        # không chép nguồn tham khảo (câu ≥ 8 từ trùng nguyên văn)
        refs = set(re.findall(r"RS-(?:\d{4}-)?\d+", " ".join([row.get("Idea / Research ID", ""), row.get("Ghi chú", ""), task.get("Ghi chú", "")])))
        for ref in list(refs):
            r = self.find(ref, "Research") or {}
            refs.update(re.findall(r"RS-(?:\d{4}-)?\d+", r.get("Reference ID liên quan", "")))
        ft = fold(text)
        for ref in sorted(refs):
            r = self.find(ref, "Research") or {}
            if r.get("Nhóm kho") != "Content tham khảo":
                continue
            src_txt = r.get("Quan sát / trích dẫn gốc", "")
            for f_ in re.findall(r"nhap/tham-khao/[^\s,;]+", r.get("Ghi chú / giới hạn", "")):
                fp = self.ws / f_.rstrip(".")
                if fp.is_file():
                    src_txt += "\n" + fp.read_text(encoding="utf-8")
                elif (fp / "loi-thoai.txt").is_file():
                    src_txt += "\n" + (fp / "loi-thoai.txt").read_text(encoding="utf-8")
            copied = [s_ for s_ in re.split(r"[.!?\n]+", src_txt) if len(fold(s_).split()) >= 8 and fold(s_) in ft]
            if copied:
                must.append(f"Chép nguyên văn {len(copied)} câu từ nguồn tham khảo {ref} (vd: \"{copied[0].strip()[:80]}\") — chỉ học cấu trúc, viết lời riêng.")
        # câu chữ & căn cứ
        cl = [c for c in CLICHES if fold(c) in fold(text)]
        if cl:
            (must if len(cl) >= 4 else should).append(f"Cụm sáo rỗng: {', '.join(cl)}.")
        src_blob = fold(self._sources_blob(row))
        claims = sorted({m.group(0).strip() for m in CLAIM_RX.finditer(text)})
        no_src = [c for c in claims if fold(re.sub(r"\s+", " ", c)) not in src_blob and fold(re.match(r"[\d.,]+", c).group(0)) not in src_blob]
        words = [w for w in CLAIM_WORDS if fold(w) in fold(text) and fold(w) not in src_blob]
        if no_src or words:
            msg = f"Khẳng định chưa thấy nguồn (business.md, brand.md, Calendar, Research): {', '.join(no_src + words)}."
            (must if t.startswith("Ads") or row.get("Giai đoạn phễu") == "Chuyển đổi" else should).append(msg)
        elif claims:
            ok.append("Số liệu/cam kết trong bài đều có trong nguồn đã cung cấp.")
        if not must:
            ok.append("Không có lỗi chặn duyệt.")
        return {"Content ID": ct, "loai_viet": t, "nguon_ban_viet": src, "phai_sua": must, "nen_sua": should, "dat": ok}

    # ------------------------------------------------------------ WR06: sửa đúng một phần
    def edit_part(self, ref, new_text, note="", add_new=False):
        task = self._wtask(ref)
        ct = task.get("Content ID")
        text, src = self._text(task)
        cur = split_sections(text)
        new = split_sections(new_text)
        if not new or (len(new) == 1 and new[0][0] == "(mở đầu)"):
            raise SheetError("Nội dung sửa phải ghi nhãn phần, ví dụ 'HOOK: …' hoặc '[Cảnh 1] …', để biết đúng phần nào được đổi.")
        idx = {norm_label(l): i for i, (l, _) in enumerate(cur)}
        unknown = [l for l, _ in new if norm_label(l) not in idx]
        if unknown and not add_new:
            raise SheetError(f"Không có phần {', '.join(unknown)} trong bản hiện tại. Các phần: {', '.join(l for l, _ in cur)}. "
                             f"Muốn thêm phần mới: --them.")
        out, changed = text, []
        repl = {norm_label(l): b for l, b in new}
        for l, b in reversed(cur):
            k = norm_label(l)
            if k in repl and repl[k].strip() != b.strip():
                pos = out.rfind(b)
                out = out[:pos] + repl[k].strip() + out[pos + len(b):]
                changed.append(l)
        for l, b in new:
            if norm_label(l) not in idx:
                out = out.rstrip() + "\n\n" + b.strip()
                changed.append(l + " (mới)")
        # chốt chặn: mọi phần không được yêu cầu phải giữ nguyên từng ký tự
        after = {norm_label(l): b for l, b in split_sections(out)}
        broke = [l for l, b in cur if norm_label(l) not in repl and after.get(norm_label(l), "").strip() != b.strip()]
        if broke:
            raise Blocked(f"Sửa làm thay đổi phần phải giữ nguyên: {', '.join(broke)} — huỷ, không ghi.")
        if not changed:
            return {"Content ID": ct, "da_sua": [], "giu_nguyen": [l for l, _ in cur], "ghi_chu": "Không có thay đổi."}
        if src == "ô":
            self.update(task["Task ID"], {TEXT_COL: out})
        else:
            row = self.find(ct, "Calendar") or {}
            from .common import WRITABLE_CT
            if row.get("Trạng thái Content") not in WRITABLE_CT:
                raise Blocked(f"{ct} đang '{row.get('Trạng thái Content')}' — mở lại trước khi sửa (`sheet move {ct} \"Cần sửa chữ\" --note …`).")
            (self.ws / src).write_text(out, encoding="utf-8")
        n, st, ap, _ = self.wver(ct)
        self.logged([], "Sửa một phần", ct, f"Sửa: {', '.join(changed)}", f"V{n}", f"V{n}", "(agent)", note,
                    snapshot=json.dumps({"v": n, "trang_thai": st, "truoc": text}, ensure_ascii=False)[:45000])
        res = {"Content ID": ct, "phien_ban": f"V{n} · {st}", "da_sua": changed, "giu_nguyen": [l for l, _ in cur if norm_label(l) not in repl]}
        if src != "ô":
            res["ghi_chu"] = f"Đã sửa file {src} — chạy lại `sheet doc {task['Task ID']} --file {src}` để cập nhật Google Doc."
        return res

    # ------------------------------------------------------------ phiên bản
    def versions(self, ct):
        snaps = []
        for r in self._safe("Log"):
            if r.get("Đối tượng ID") != ct or not r.get("Bản lưu"):
                continue
            try:
                d = json.loads(r["Bản lưu"])
            except ValueError:
                continue
            if "v" not in d:
                continue
            snaps.append({"Log ID": r.get("Log ID"), "Thời điểm": r.get("Thời điểm"), "Phiên bản": f"V{d['v']}", "Trạng thái": d.get("trang_thai", ""),
                          "Sự kiện": f"{r.get('Điểm duyệt')} · {r.get('Quyết định')}", "Phản hồi / lý do": r.get("Ghi chú", ""),
                          "Lời người dùng": r.get("Lời xác nhận của người dùng", ""), "_text": d.get(TEXT_COL) or d.get("truoc", "")})
        wv = self.wver(ct)
        tasks = [{"Task ID": t["Task ID"], "Loại": t.get("Loại nhiệm vụ"), "Agent": t.get("Agent phụ trách"),
                  "Trạng thái": t.get("Trạng thái sản xuất"), "Phiên bản": self.meta("Production", t, "Phiên bản") or "(chưa ghi)"}
                 for t in self.tasks_of(ct, writing=False)]
        cur = None
        if wv:
            n, st, ap, t = wv
            cur = {"Phiên bản": f"V{n}", "Trạng thái": st, "Bản đã duyệt gần nhất": f"V{ap}" if ap else "(chưa có)", "Task ID": t["Task ID"]}
        return {"Content ID": ct, "hien_tai": cur, "lich_su": snaps, "phieu_san_xuat": tasks}

    def compare_versions(self, ct, a=None, b=None):
        info = self.versions(ct)
        def pick(v):
            if not v or v in ("hien-tai", "hiện tại"):
                return "hiện tại", self._text(self._wtask(ct))[0]
            cand = [s for s in info["lich_su"] if s["Phiên bản"].lower() == v.lower()]
            if not cand:
                raise SheetError(f"Không có bản lưu {v} của {ct}. Có: {', '.join(s['Phiên bản'] for s in info['lich_su']) or '(chưa có)'}")
            return v.upper(), cand[-1]["_text"]
        if a is None:
            approved = [s for s in info["lich_su"] if s["Trạng thái"] == "Đã duyệt"]
            if not approved:
                raise SheetError(f"{ct} chưa có bản đã duyệt nào để so.")
            a = approved[-1]["Phiên bản"]
        la, ta = pick(a)
        lb, tb = pick(b)
        sa, sb = dict((norm_label(l), (l, x)) for l, x in split_sections(ta)), dict((norm_label(l), (l, x)) for l, x in split_sections(tb))
        rows = []
        for k in list(sa) + [k for k in sb if k not in sa]:
            if k in sa and k in sb:
                st = "giữ nguyên" if sa[k][1].strip() == sb[k][1].strip() else "đã sửa"
            else:
                st = "bỏ" if k in sa else "thêm"
            rows.append({"Phần": (sa.get(k) or sb.get(k))[0], "Thay đổi": st,
                         "Trước": (sa.get(k, ("", ""))[1])[:160] if st != "giữ nguyên" else "", "Sau": (sb.get(k, ("", ""))[1])[:160] if st != "giữ nguyên" else ""})
        return {"Content ID": ct, "tu": la, "den": lb, "cac_phan": rows}

    def switch_task_version(self, task_id, note=""):
        _, t = self.get_row(task_id, "Production")
        from .engine import WRITING_TYPES
        if t.get("Loại nhiệm vụ") in WRITING_TYPES:
            raise SheetError(f"{task_id} là phiếu viết — `doi-ban` dành cho phiếu ảnh/video.")
        if t.get("Trạng thái sản xuất") not in ("Chờ nhận việc", "Thiếu tư liệu", "Tạm dừng"):
            raise Blocked(f"{task_id} đang '{t.get('Trạng thái sản xuất')}' — chỉ đổi bản khi phiếu chưa làm hoặc đang tạm dừng.")
        ct = t.get("Content ID")
        row = self.find(ct, "Calendar") or {}
        if row.get("Trạng thái Content") not in REOPENABLE_CT:
            raise Blocked(f"{ct} đang '{row.get('Trạng thái Content')}' — bản mới chưa qua Duyệt 03, không giao sản xuất.")
        n, st, ap, w = self.wver(ct)
        old = ver_parse(self.meta("Production", t, "Phiên bản"))
        ch = {c: w.get(c, "") for c in (TEXT_COL, "Brief ảnh / video", "Link bản viết / kịch bản")}
        ch.update(self._fold_meta("Production", {"Phiên bản": ver_fmt(ap or n, "Đã bàn giao sản xuất")}, t.get("Ghi chú", "")))
        self.logged([self.op("Production", task_id, ch)], "Phiên bản", task_id, f"Nhận bản đã duyệt V{ap or n}",
                    f"V{old[0] if old else '?'}", f"V{ap or n}", "(agent)", note or "Đổi sang bản chữ đã duyệt mới")
        return f"{task_id}: nhận bản V{ap or n} (đã duyệt) thay V{old[0] if old else '?'}. Báo agent sản xuất làm theo bản mới."
