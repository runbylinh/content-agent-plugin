---
name: strategy
description: >-
  Xây Content Strategy cho kỳ (thường 1 tháng) — mục tiêu Content & KPI, nhóm khách ưu tiên, Insight trọng tâm, thông điệp, phân bổ phễu, kênh chủ lực/hỗ trợ, Format, nguyên tắc nên/tránh, nguồn lực — và bảng kế hoạch Content Pillar × Kênh, từ tab 01 Research (nếu có) và thông tin doanh nghiệp; ghi vào tab 02 Strategy và trình Duyệt 01. Chạy tiếp nối Research, chạy riêng, hoặc điều chỉnh Strategy đã duyệt (tạo phiên bản mới). Dùng khi người dùng gõ /content-agent:strategy, nói "lập content strategy", "chọn kênh", "xây content pillar", "định hướng content tháng tới", "chỉnh lại chiến lược".
argument-hint: "[tiep-noi | rieng | dieu-chinh]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Content Strategy → DUYỆT 01

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `trang-thai.md`, `chien-luoc.md`
(làm đúng các bước), **`pheu.md`** (hành trình khách hàng, điểm nghẽn, Funnel Map + Funnel Matrix, thư viện tuyến Content). Kiến thức nền khi cần:
`references/kien-thuc/README.md` (hệ thống 3 đầu vào, Marketing Plan, mạng lưới kênh, nguồn Content). Luôn nói tiếng Việt.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

Tab `02 Strategy` là **biểu mẫu**: mỗi file kỳ có **một** Strategy (`ST-YYMM`, ví dụ ST-2611). Phần 1 là các ô định hướng, phần 2 là bảng Pillar × Kênh.
Các ô Số tuần, Tổng số bài dự kiến, Tổng tỷ trọng Pillar, Số bài cả kỳ, Đã lên lịch, Còn thiếu là **công thức** — không ghi.

## Bước 0 — Đọc dữ liệu, chọn chế độ
`sheet status`, `sheet strategy show`, `sheet get Research --json --cols "Research ID,Nhóm kho,Trạng thái Research,Insight / giả thuyết,Cơ hội / Idea,Mức ưu tiên,Độ tin cậy"`.
Kỳ trước: `sheet ky`, `sheet --ky <YYMM> strategy show`, `sheet --ky <YYMM> get Performance --json` để học kết quả.
- Có Research → **Tiếp nối**: đọc toàn bộ dòng liên quan, truy ngược bằng `sheet trace`. Idea `Idea đề xuất` đáng dùng → trình người dùng chọn (gate KHO, `loc-idea.md` mục 3).
- Không có Research → **Chỉ Strategy**: dùng business.md + lời người dùng; nhận định chưa kiểm chứng ghi rõ "Giả định chưa xác nhận" trong ô liên quan.
  Thiếu → hỏi tối thiểu mục tiêu, sản phẩm, nhóm khách, nguồn lực.
- Strategy kỳ này đã duyệt + người dùng muốn đổi / kết quả mới → **Điều chỉnh**: `sheet strategy revise --note "<lý do>"` (giữ ID, tăng Phiên bản,
  bản cũ lưu nhật ký) rồi sửa phần cần sửa. Thay đổi lớn → `--major`.
- Chỉ cần lịch và Strategy đã duyệt → không làm Strategy, chuyển skill **calendar**.

## Từ Product / Campaign Brief (UC12)
Người dùng đưa thông tin sản phẩm, Campaign Brief, Marketing Plan hoặc Offer **đã xác nhận** → đọc mục tiêu kinh doanh/Marketing, sản phẩm, khách, Offer, thông điệp
(`sheet tim-lien-quan <sản phẩm>` để lấy Research có sẵn; thiếu → research có chọn lọc, không chạy lại toàn bộ). Kỳ đã có Strategy đã duyệt → **không** viết lại:
thêm chiến dịch vào ô `Campaign / hoạt động trọng điểm` qua `sheet strategy revise` (Duyệt 01) chỉ khi chiến dịch đổi định hướng; nếu chỉ là hoạt động trong định hướng
sẵn có → sang thẳng skill calendar (cột `Campaign / Hoạt động`). Chưa có Strategy → lập Strategy kỳ có chiến dịch làm trọng tâm → Duyệt 01 → calendar.

## Tham khảo bên ngoài ≠ đổi Strategy
Kết quả phân tích video / kênh tham khảo (skill content-reference, research chế độ kênh TikTok) là **quan sát và đề xuất**, không tự thành Strategy.
- Chỉ mượn một cách viết, một Format, một cấu trúc kịch bản để làm bài lẻ → **không** cần sửa Strategy.
- Người dùng muốn đổi định hướng chính thức (Pillar, kênh chủ lực, nhóm khách, thông điệp) → trình rõ "đề xuất thay đổi Strategy: … — căn cứ RS-…",
  hỏi người dùng. Đồng ý: Strategy đang Bản nháp/Cần chỉnh sửa → `sheet strategy set/plan`; đã duyệt → `sheet strategy revise --note "<lý do, RS-…>"`
  rồi sửa → **Duyệt 01**. Ghi căn cứ vào ô `Căn cứ Brief ID / Research ID`. Không sửa Strategy chỉ vì một video hay.

## Bốn tình huống Strategy (ST01–ST04)
| Tình huống | Làm | Lệnh |
|---|---|---|
| **ST01** Research → cơ hội Content | Đọc kho (không research lại) → gom nhóm, loại trùng, đánh dấu thiếu căn cứ → 5–10 cơ hội có: ID (RS-…), tên, nhóm khách, vấn đề, nguồn, nhiệm vụ Marketing, hướng Content, độ tin cậy, ưu tiên + lý do → người dùng chọn (gate KHO) | `sheet co-hoi` · ghi nhận định: `sheet update RS-… --json '{"Nhiệm vụ Content":"…","Hướng Content":"…","Lý do ưu tiên":"…","Loại cơ hội":"Cơ hội"}'` |
| **ST02** Business Context + Research → Strategy | Bảng **Nhiệm vụ Content ưu tiên** (Mục tiêu Marketing → vấn đề khách → cơ hội → kết quả mong muốn) → 8 quyết định → Duyệt 01 | `strategy set/plan` |
| **ST03** Nhiều nhóm khách | Funnel Map **riêng** từng nhóm có hành trình khác (vd người mua / người bán lại) → ô `Hành trình khách hàng & điểm nghẽn` (file chưa có ô → lệnh ghi khối `[Hành trình]` vào ô Vấn đề / Insight) | `strategy set --json '{"Hành trình khách hàng & điểm nghẽn":"Nhóm A: … Điểm nghẽn: Cân nhắc. Nhóm B: …"}'` |
| **ST04** Rà soát Strategy | Thiếu đầu vào, thiếu bằng chứng, Research ID sai, Pillar phân mảnh/trùng, thiếu giai đoạn điểm nghẽn, tuyến trùng, tỷ lệ phễu không căn cứ, có ngày giờ đăng trong Strategy → **đề xuất**, không tự sửa bản đã duyệt | `sheet ra-soat-strategy` (chạy cả trước khi trình Duyệt 01) |
Phân biệt **dữ kiện · nhận định · giả thuyết**; thiếu bằng chứng ghi rõ. Không sửa Business Context, Brand Strategy, Marketing Plan đã duyệt. Thiếu mục tiêu Marketing →
hỏi, không tự dựng. **Không đưa ngày giờ đăng vào Strategy** — chỉ định hướng tần suất, kênh (ngày giờ thuộc calendar, `lap-lich.md`).

## Trước Bước 1 — Việc Content cần làm, cơ hội, hành trình
Theo `chien-luoc.md` Bước 1, 1b, 2: bảng **Việc Content cần làm** · 5–10 **cơ hội Content** (người dùng chọn) · **Funnel Map** mỗi nhóm khách + **điểm nghẽn**
(`sheet pheu` khi đã có lịch/số liệu kỳ trước: `sheet --ky <YYMM> pheu`). Ghi "Điểm nghẽn: <giai đoạn>" vào ô `Vấn đề / Insight trọng tâm`.

## Bước 1–6 — Theo `chien-luoc.md`
1. Phần 1: `sheet strategy set --json '{"Strategy ID":"ST-2611","Kỳ triển khai":"Tháng 11/2026","Từ ngày":"2026-11-01","Đến ngày":"2026-11-30",
   "Căn cứ Brief ID / Research ID":"RB-2610-01, RS-2611-005, RS-2611-012","Mục tiêu kinh doanh của kỳ":"…","Mục tiêu Content & KPI":"…","Nhóm khách ưu tiên":"…",
   "Vấn đề / Insight trọng tâm":"…","Thông điệp chính của kỳ":"…","Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)":"…","Kênh chủ lực & vai trò":"…",
   "Kênh hỗ trợ & vai trò":"…","Format chủ đạo":"…","Campaign / hoạt động trọng điểm":"<chỉ hoạt động người dùng đã xác nhận>",
   "Nguyên tắc nội dung (nên / tránh)":"…","Nguồn lực & giới hạn sản xuất":"…","Khi nào xem lại Strategy":"…"}'`
2. Phần 2 (mỗi dòng 1 Pillar × 1 kênh): `sheet strategy plan --json '[{"Content Pillar":"…","Vấn đề Pillar giải quyết":"…","Giai đoạn phễu":"Cân nhắc",
   "Tỷ trọng":"0.3","Kênh":"TikTok","Vai trò kênh":"Chủ lực","Format chủ đạo":"Video ngắn","Số bài / tuần":"2","Angle / hướng nội dung":"…",
   "CTA chính":"…","Căn cứ Research ID":"RS-2611-005, RS-2611-012","KPI tham chiếu":"…"}, …]'` — lệnh **thay toàn bộ** bảng; muốn sửa một dòng thì gửi lại cả bảng.
   Kênh / Giai đoạn / Vai trò / Format phải đúng giá trị dropdown của file ("Giữ chân / Tái mua" được nhận và tự ghi thành giá trị của file).
   Bảng này cũng là **Content Funnel Matrix**: mỗi dòng có Giai đoạn phễu, Angle, CTA, KPI; tuyến ưu tiên ghi `"Ghi chú":"[Tuyến: Chứng minh / Review]"`.
Không tự tạo Campaign, ưu đãi, KPI con số chưa được cung cấp. Không đưa danh sách bài/Hook vào Strategy (đó là Calendar).

## DUYỆT 01
Chạy `sheet ra-soat-strategy` trước; vấn đề mức Cao phải xử lý hoặc nêu rõ khi trình.
`sheet move ST-2611 "Chờ duyệt"` (lệnh kiểm các ô bắt buộc và bảng kế hoạch). Trình gọn: việc Content cần làm · mục tiêu & KPI · nhóm khách ·
**Funnel Map + điểm nghẽn** (giả thuyết hay đã có số liệu) · Insight trọng tâm · thông điệp · **Funnel Matrix** ·
**bảng Pillar × Kênh** (số bài/tuần, vai trò) · phân bổ phễu · nên/tránh · giả định chưa xác nhận. Hỏi "Duyệt Strategy ST-2611 chứ?" **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve ST-2611 --gate 01 --decision duyet --xac-nhan "<lời người dùng>"`.
- Sửa → `--decision sua --note "<phản hồi>"` → (Cần chỉnh sửa, sửa được) → chỉnh → `sheet move ST-2611 "Chờ duyệt"` → trình lại.
- Người dùng có thể tự chọn "Đã duyệt" trong Sheets — vẫn hợp lệ (người dùng tự duyệt); agent chỉ đọc.

## Báo cáo
Theo cuối `chien-luoc.md`. Người dùng muốn cả Strategy và lịch: sau Duyệt 01 mới chuyển skill **calendar**. Chỉ yêu cầu Strategy → dừng.
