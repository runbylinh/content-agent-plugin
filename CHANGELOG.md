# Nhật ký thay đổi — Agent Content

## 0.10.1 — 2026-10-23 · Sửa 3 lỗi chế độ kết nối Google Sheets (chạy thật với một case khách hàng)
- **Số ghi thành chữ:** mọi số ghi `numberValue` — kể cả số thập phân dạng chuỗi `"0.2"`, dấu phẩy `"0,15"`, phần trăm `"20%"`
  (kèm định dạng %) → ô công thức như `Tổng tỷ trọng Pillar` tính đúng. Vẫn giữ chữ: số 0 đứng đầu (SĐT, mã), số dài hơn 15 chữ số
  (ID video), `1.000` / `1,000` (dễ là dấu hàng nghìn). Ghi theo vùng (update_values) cũng gửi số.
- **Push quá lớn:** `sheet push` chia hàng chờ thành các **đợt** ≤15 yêu cầu, ~8KB (chép nguyên văn được), in từng đợt
  (`sheet push --dot N`); `sheet push --xong --dot N` chỉ xoá khỏi hàng chờ đúng các ô của đợt đó (ô đổi tiếp sau khi in vẫn chờ ghi);
  số đợt giữ nguyên tới khi ghi hết. `--xong` khi chưa in lệnh ghi nào không còn xoá hàng chờ.
- **Duyệt trên Sheets bị ghi đè:** trong lần chạy thật, plugin không ghi ô C27 giữa lúc người dùng chọn và lúc đọc lại (nhật ký phiên),
  nhưng có đường ghi đè tiềm ẩn: hàng chờ cũ (push dở, chưa `--xong`; hoặc `pull --bo-qua-cho-ghi`) vẫn giữ "Chờ duyệt" và lần push sau
  ghi đè lựa chọn của người dùng. Sửa: hàng chờ nhớ **giá trị gốc** từng ô; `sheet pull --file … --gop` so ô trên Sheets — người dùng đã đổi
  thì **giữ giá trị trên Sheets**, bỏ thay đổi chờ ghi của ô đó (có cảnh báo), thay đổi khác vẫn giữ; đợt ghi có ô duyệt đang có giá trị kèm
  `kiem_tra_truoc` → agent đọc ô trước khi gửi, khác thì không gửi. Luật duyệt giữ nguyên: agent không tự ghi "Đã duyệt".
- `tests/google.sh` thêm kiểm thử cho cả 3 lỗi (86); giả lập `tests/google_sim.py` làm đúng `kiem_tra_truoc`. Tài liệu: `references/ket-noi-google.md`.

## 0.10.0 — 2026-10-23 · Sprint 04: Strategy & Planning nhiều tầng
- **Research → Strategy (ST01–ST04):** `sheet co-hoi` (cơ hội Content: căn cứ, bằng chứng mạnh/yếu, nhiệm vụ Content, hướng, ưu tiên + lý do, gom nhóm trùng;
  cảnh báo thiếu mục tiêu Marketing — không tự dựng) · trường `Loại cơ hội`, `Nhiệm vụ Content`, `Hướng Content`, `Lý do ưu tiên` ở 01 Research (thẻ trong Ghi chú) ·
  ô `Hành trình khách hàng & điểm nghẽn` cho Funnel Map nhiều nhóm khách (file chưa có ô → khối `[Hành trình]` trong ô Vấn đề / Insight) ·
  `sheet ra-soat-strategy` (thiếu đầu vào, Research ID sai, Pillar phân mảnh/trùng, thiếu Funnel Map từng nhóm, điểm nghẽn không có dòng kế hoạch, tỷ lệ phễu không căn cứ,
  ngày giờ lọt vào Strategy) · 8 quyết định chuẩn của Strategy.
- **Strategy → Planning → Calendar (PL08–PL12):** `sheet khung-ke-hoach` (khung N tuần từ Strategy **đã duyệt**: tần suất gốc / chuyển thể / lượt đăng theo năng lực,
  nguy cơ quá tải, trọng tâm phễu từng tuần theo Campaign & điểm nghẽn, ngày chốt lịch; lưu khung đã duyệt ở workspace) · `sheet gio-dang` (so sánh khung giờ đăng thực tế khi
  đủ mẫu, nói rõ mức bằng chứng, không "giờ vàng"; `--thu` xếp khung thử nghiệm thành phương án chờ duyệt) · `sheet lich-san-xuat` (tính ngược hạn viết, duyệt chữ, sản xuất,
  duyệt cuối) · `sheet ra-soat-tuan` (kết quả tuần, chẩn đoán theo cấp Content Item / Calendar / Strategy / Hệ thống chuyển đổi kèm mức bằng chứng, việc chờ duyệt, 14 ngày tới).
- `ra-soat-lich`: `--so-ngay N` (lịch cuốn chiếu cấu hình được), `--moc` (bài đăng sau khi Campaign kết thúc, Campaign chưa có bài), phiếu Design/Video quá hạn → dời hoặc bài dự phòng
  đã duyệt; tự dùng năng lực + mốc của khung đã duyệt.
- Calendar: cột tuỳ chọn `Giờ đăng dự kiến`, `Múi giờ`, `Căn cứ giờ đăng`, `Phiên bản Strategy` (tự gắn khi thêm bài → truy vết Research → Strategy phiên bản → Content → Performance).
  `sheet status` hiện Strategy + phiên bản + khung đã duyệt (phiên mới đọc lại được).
- Tài liệu: `references/lap-lich.md`; chien-luoc (ST01–ST04, 8 quyết định), ke-hoach-tinh-huong, dieu-phoi, skill start/strategy/calendar/track. Kiểm thử: `tests/sprint4.sh` (67, đủ 20 tình huống).

## 0.9.0 — 2026-10-23 · Sprint 03: Hành trình khách hàng, phễu Content & kiến thức nền
- **Tầng hành trình & phễu** (`references/pheu.md`) nằm giữa Research và Strategy: 4 giai đoạn **Biết · Cân nhắc · Chuyển đổi · Giữ chân / Tái mua**
  (dropdown cũ "Sau mua" vẫn dùng — lệnh nhận cả tên mới, tự ghi giá trị của file); phân biệt Pillar · Angle · Tuyến Content · giai đoạn · Topic · Format;
  Bước A (phân loại phát hiện theo trạng thái khách) · Bước B (điểm nghẽn — không chia tỷ lệ phễu mặc định) · **Funnel Map** mỗi nhóm khách + **Content Funnel Matrix**;
  thư viện **8 tuyến Content**; quy tắc ra quyết định; lịch **cuốn chiếu 7–14 ngày** theo thứ tự giai đoạn → tuyến → Topic → Format → ngày; chẩn đoán sửa đúng tầng.
- **Strategy** thêm bảng *Việc Content cần làm*, *Cơ hội Content* (5–10, người dùng chọn), Funnel Map/Matrix trong Duyệt 01; ghi "Điểm nghẽn: <giai đoạn>" để lệnh kiểm.
- **Calendar**: cột tuỳ chọn `Tuyến Content`, `Việc Content cần làm`, `Nguồn Content` (BGC/UGC/EGC/FGC…), `Loại phân phối` (Owned/Paid/Earned) — có cột thì ghi cột,
  chưa có thì thẻ trong Ghi chú. `sheet ra-soat-lich` kiểm thêm: lịch không ưu tiên điểm nghẽn Strategy đã ghi · lệch tuyến (>60% một tuyến) · tuyến dùng ở giai đoạn
  bất thường · thiếu tuyến; in phân bổ tuyến.
- **`sheet pheu`**: bài gốc × giai đoạn × tuyến + tổng số liệu đo (Content Level / Marketing Level) + tín hiệu điểm nghẽn (xem nhiều không ai đi tiếp, inbox có mà
  không đơn, Lead phù hợp thấp, chưa có bài giữ chân). `sheet hieu-qua --theo "Tuyến Content" | "Nguồn Content" | "Loại phân phối"`.
- **Thư viện kiến thức nền** `references/kien-thuc/` (chắt lọc bộ tài liệu đào tạo Fullstack Content, bỏ dữ liệu case thật): hệ thống vận hành 3 đầu vào & vòng phản hồi,
  đọc Marketing Plan & mô hình đội ngũ, mạng lưới kênh · cộng đồng · SEO Social · landing page sơ cấp/thứ cấp, nguồn Content (BGC/UGC/Mock UGC/EGC/FGC/UBC, có ranh giới
  trung thực), phân phối Owned/Paid/Earned · Organic → Paid · Ads cơ bản · Content Commerce, triển khai nội dung (Idea → Hook → Message → CTA, Brief ảnh, bố cục 2–6+ ảnh,
  kịch bản 5 bước, gộp phễu). README liệt kê phần tài liệu gốc chưa xuất được (bảng/sơ đồ trên Lark).
- Skill strategy, calendar, track, write, produce, research, start; subagent writer, content-qa trỏ tới đúng phần kiến thức. Kiểm thử: `tests/sprint3.sh` (32).

## 0.8.0 — 2026-10-22 · Kết nối Google Sheets không cần Apps Script
- Chế độ mặc định mới: đọc ghi file Google Sheets qua **kết nối Google Sheets của Claude**. Học viên chỉ bật Connectors → Google Sheets
  và dán link file — bỏ hẳn bước Apps Script / Triển khai / mã kết nối; file mẫu không cần gắn mã.
- `sheet connect --google`, `sheet pull-plan` / `sheet pull` (đọc file về máy), `sheet push` (in **một** lệnh `update_spreadsheet` gồm đúng các ô
  thay đổi) / `push --xong`. Mọi luật cũ giữ nguyên ở lệnh `sheet`: tìm cột theo tên, không ghi ô công thức, không ghi đè dòng người dùng tự gõ,
  chuyển trạng thái, điểm duyệt, nhật ký _Log duyệt. Mặc định duyệt **trên Sheets** (bù cho việc không còn khoá ở Apps Script).
- Tự nhận nhãn Strategy của file mẫu ("Tháng triển khai", "Căn cứ: Brief ID, Research ID, kết quả tháng trước").
- Đã chạy thật trên bản sao file mẫu RBL qua kết nối Google Sheets (Strategy, duyệt, nhật ký, lịch). `tests/google.sh` (39) trên Google Sheets giả lập.
- Apps Script giữ làm cách dự phòng.

## 0.7.0 — 2026-10-22 · Sprint 02: Planning & Writing
- **Planning (PL01–PL07)** trong skill calendar, không thêm skill: `references/ke-hoach-tinh-huong.md`;
  `sheet loc-idea` (Idea gần trùng, căn cứ yếu, đã lên lịch) · `sheet ra-soat-lich` (trùng, bám Strategy, phễu so với Strategy, nhóm khách, kênh/format, chuỗi,
  phiên bản, quá hạn, không kịp tiến độ, quá tải theo tuần × Format/người, gom quay cùng đợt; kiểm được cả lịch nháp `--file`) ·
  `sheet so-sanh-lich` (bảng trước/sau) · `sheet ap-dung-lich --xac-nhan` (chỉ sau khi người dùng duyệt phương án; bài đổi phần đã duyệt → Duyệt 02 lại) ·
  `sheet hieu-qua --theo …` (trung vị theo nhóm, tỉ lệ Lead/1000 view).
- **Chuỗi, thứ tự, ưu tiên, loại chuyển đổi, loại viết**: cột tuỳ chọn — có cột thì ghi cột, chưa có thì thẻ trong Ghi chú (không đổi cấu trúc file).
- **Writing (WR01–WR08)**: thư viện `references/viet/` (12 tài liệu theo nền tảng × mục tiêu × Format); `sheet huong-dan-viet` chọn loại viết và tài liệu;
  `sheet kiem-ban` kiểm theo loại (cấu trúc cảnh/trang/chương, Brief đủ trường, số liệu/Offer không nguồn, chép bài gốc ≥80%, caption carousel chép chữ trang,
  chép câu nguồn tham khảo, bài Facebook viết như kịch bản video, sáo rỗng).
- **Phiên bản bản viết**: V1 nháp → chờ duyệt → đã duyệt (lưu nguyên văn ở _Log duyệt) → V2 đang chỉnh sửa…; phiếu ảnh/video ghi bản đang dùng,
  không bao giờ tự nhận bản mới (`sheet doi-ban`, hoặc `--giu-ban` khi người dùng quyết). `sheet sua-phan` sửa đúng phần có nhãn, chặn nếu phần khác bị đổi;
  `sheet phien-ban`, `sheet so-sanh`.
- **Sửa lỗi**: phiếu sản xuất tạm dừng vì chữ đang sửa trước đây có thể chạy tiếp bằng bản chữ cũ sau khi bản mới được duyệt — nay bị chặn.
  Tài liệu ke-hoach.md nhắc cột "Chuỗi" không có trong file mẫu — nay dùng trường tuỳ chọn.
- Skill calendar, write, produce, track, start; subagent writer, content-qa cập nhật. Kiểm thử: `tests/sprint2.sh` (99).

## 0.6.0 — 2026-10-22 · Sprint 01: nhiều điểm bắt đầu (UC01–UC12)
- Điều phối 12 tình huống theo 4 nhóm (`references/dieu-phoi.md`), nối vào skill có sẵn — không thêm skill mới ngoài content-reference.
- `bin/y-kien`: làm sạch bình luận/review/Inbox (gộp trùng, che SĐT/email/tên, cụm từ lặp) cho UC03, UC08.
- `sheet hieu-qua`: so kết quả với trung vị cùng kênh + format + mốc đo, liệt kê chỉ số thiếu (UC04, UC05).
- `sheet tim-lien-quan`: bộ nhớ nguồn & nội dung — tìm Insight/Idea/tham khảo/cấu trúc/bài/phiếu/kết quả đã có trước khi làm mới.
- `sheet add Research --lan-moi`: nghiên cứu lại cùng nguồn → phiên bản mới nối dòng cũ.
- `sheet che-do-duyet tren-sheet`: agent không ghi được duyệt 01–04; chỉ người dùng chọn trên Sheets.
- `bin/video --dai` (video dài, ≈1 khung/phút, timestamp) và file chỉ có âm thanh (ghi âm ý tưởng); `loi-thoai.txt`.
- research: chế độ Ads & Offer, Customer Voice, Nhu cầu tìm kiếm, so sánh nhiều kênh. write: Video dài, Ý tưởng thô, Content chuyển đổi, phát triển từ kết quả.
  track: phát triển bài hiệu quả / chẩn đoán bài kém. strategy, calendar: Product/Campaign Brief.
- Kiểm thử: `tests/uc.sh` (54), `tests/run.sh` (117), `tests/video.sh` (19); `tests/kich-ban-nghiem-thu.md` cho phần hội thoại.

## 0.5.1 — strategy, calendar, produce nhận kết quả từ Content tham khảo
## 0.5.0 — Content Reference, nghiên cứu kênh TikTok, `bin/video`, ID theo tháng, chuyển kỳ, bỏ dữ liệu case thật
## 0.4.0 — chạy trên file Sheets mẫu RBL 8 tab: tìm cột theo tên, ánh xạ, mỗi tháng một file, khoá duyệt ở Apps Script, sync duyệt trên Sheets
## 0.3.0 — bản đầu: 9 skill, 5 subagent, schema 16 tab
