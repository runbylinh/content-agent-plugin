---
name: track
description: >-
  Ghi từng lần đăng vào tab 05 Distribution (một Content đăng nhiều kênh, nhiều lần, Organic/Paid), lấy số liệu ở mốc 48 giờ và 7 ngày vào 06 Performance (Meta Ads, TikTok Ads qua connector; organic, lead, đơn do người dùng nhập), đọc tín hiệu theo mục tiêu và đề xuất Nhân rộng / Sửa Content / Nghiên cứu bổ sung. Không tự đổi Strategy. Dùng khi người dùng gõ /content-agent:track, nói "đã đăng bài CT-…", "đây là link bài", "bài này chạy thế nào", "đo hiệu quả content", "bài nào nên nhân rộng", "chọn bài chạy ads".
argument-hint: "[CT-ID] [link]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Đăng & đo lường → đề xuất cải tiến

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/do-luong.md`, `nguyen-tac.md`, `trang-thai.md`; chẩn đoán theo phễu: `pheu.md` mục 4, 9;
Organic → Paid, tái phân phối: `kien-thuc/phan-phoi-chuyen-doi.md`. Đọc theo phễu bằng `sheet pheu` và `sheet hieu-qua --theo "Giai đoạn phễu" | "Tuyến Content"` —
nhiều view không có nghĩa Marketing hiệu quả; xác định đúng tầng cần sửa (bài · kế hoạch · chiến lược · ngoài Content).
Hằng tuần: `sheet ra-soat-tuan` (chẩn đoán theo cấp + mức bằng chứng, `lap-lich.md` mục 6–7) rồi chuyển phương án lịch cho skill **calendar**.
Ghi **giờ đăng thực tế** vào `Ngày đăng thực tế` của 05 Distribution (vd `2026-11-03 20:15`) để `sheet gio-dang` so sánh được.
Luôn nói tiếng Việt.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

## A. Ghi đã đăng (mỗi lần đăng một dòng Distribution)
Người dùng gửi link → `sheet posted CT-… "<link>" --kenh <Kênh> [--organic Organic|Paid|Kết hợp] [--nguoi-dang "<tên/công cụ>"] [--ngay YYYY-MM-DD]`.
- Chỉ nhận Content đã qua Duyệt 04 (Chờ đăng / Đã đăng / Đã đo).
- Có dòng Distribution đang chờ của kênh đó → lệnh cập nhật dòng đó; không có → tạo `DIS-` mới. Đăng lại, đăng thêm kênh, chạy Paid → thêm dòng.
- Lên kế hoạch đăng trước (chưa đăng): `sheet add Distribution --json '{"Content ID":"CT-…","Kênh đăng":"…","Ngày đăng dự kiến":"…"}'`; đăng lỗi → `sheet move DIS-… "Lỗi đăng" ` + ghi chú.
Báo lại ngày đến hạn đo.

## B. Lấy số liệu (khi đến hạn — `sheet status` liệt kê "Đo … mốc …")
- Giao subagent `content-agent:tracking`: danh sách DIS đến hạn + mốc + đường dẫn plugin `${CLAUDE_PLUGIN_ROOT}` + workspace. Subagent lấy số Ads qua connector Meta/TikTok
  (nếu có), đọc file organic người dùng để trong `nhap/`, ghi `sheet add Performance --json '{"Content ID":…,"Distribution ID":"DIS-…","Mốc đo":"48 giờ", …}'`.
  (File chưa có cột Distribution ID → lệnh ghi mã DIS vào Ghi chú.)
- Phần không lấy tự động (organic, inbox, lead, lead phù hợp, cọc, đơn, doanh thu): hỏi người dùng một lượt, dạng bảng theo bài. **Không tự đoán số.**
  Không gán lead/đơn cho bài khi không truy được nguồn → `Độ tin cậy dữ liệu = Cần kiểm chứng`.
- Không ghi cột công thức (Tương tác / lượt xem (%), Lead phù hợp / Lead (%)).

## C. Đọc tín hiệu và đề xuất
Theo `do-luong.md`:
1. So với **mục tiêu** từng Content (`Mục tiêu Content`, `Giai đoạn phễu`, `KPI tham chiếu`) — không xếp hạng theo view.
2. Mỗi dòng Performance: `Nhận định kết quả` (1–2 câu), `Hành động đề xuất` (Nhân rộng / Sửa Content / Nghiên cứu bổ sung / Giữ nguyên / Chờ số liệu / Kiểm tra điểm chuyển đổi).
3. Gom theo Pillar / Angle / Format / Kênh khi có ≥ 3 bài.
4. Hành động cụ thể: Nhân rộng → phiên bản nên thêm → `/content-agent:calendar` rồi `write`. Sửa Content → sửa gì cho bài kế tiếp cùng Pillar.
   Nghiên cứu bổ sung → câu hỏi cụ thể cho Brief đợt sau → `/content-agent:research`. Vấn đề ở Offer / đối tượng / điểm chuyển đổi → nói rõ, không tự sửa content.
5. Phát hiện rõ, lặp lại → thêm dòng Research `Nhóm kho = Insight khách hàng`, `Nhánh nghiên cứu = Content nội bộ đã đăng`, dẫn PER/DIS liên quan (cần Brief đã chốt của kỳ).
6. Nhiều bài cùng Pillar lệch kỳ vọng ở mốc 7 ngày → đề xuất `sheet move ST-… "Cần xem xét lại" --note "…"` và **hỏi trước**. Không tự đổi Strategy.
Có kết quả → `sheet move CT-… "Đã đo"`.

## E. Phát triển từ bài hiệu quả (UC04) · Chẩn đoán bài kém (UC05)
1. `sheet hieu-qua CT-… [--moc "7 ngày"] [--chi-so Lead]` — so với trung vị bài **cùng kênh + format + mốc đo + Organic/Paid**, liệt kê chỉ số thiếu.
   Kỳ trước: `sheet --ky <YYMM> hieu-qua …`. Bài chưa có trong 06 Performance → hỏi người dùng số liệu / file xuất (không tự điền).
2. Xác định **mục tiêu** của bài (`Mục tiêu Content`, KPI). Chưa có → hỏi; chưa biết mục tiêu thì không gọi "hiệu quả" hay "flop". Mục tiêu Lead/doanh thu → xét
   Lead, Lead phù hợp, Đơn hàng trước view.
3. Đọc nội dung bài (`sheet show`, phiếu viết, link bài) + phản hồi người xem (bình luận qua Chrome → `bin/y-kien`).
4. **UC04:** yếu tố *có thể* góp phần (chủ đề, Angle, Hook, Format, thời điểm, CTA) — ghi là tương quan, không phải nguyên nhân → hướng mở rộng: phần tiếp theo,
   Angle khác, Format khác, câu hỏi liên quan từ bình luận → Idea (`Reference ID liên quan`/Ghi chú dẫn CT gốc) → viết khi người dùng chọn (Parent Content ID khi là phiên bản).
5. **UC05:** bài không đạt mục tiêu nào, so với nhóm nào · giả thuyết theo Hook / chủ đề / cách triển khai / CTA / nhóm khách / phân phối · **dữ liệu còn thiếu**
   để phân biệt giả thuyết (vd tỷ lệ xem 3s, nguồn traffic) · thay đổi **kiểm chứng được** (mỗi bản thử đổi 1–2 yếu tố) → viết phiên bản thử nghiệm.
6. Ghi kết luận vào 06 Performance (`Nhận định kết quả`, `Hành động đề xuất`) và phát hiện lặp lại vào 01 Research (Insight, Nhánh Content nội bộ đã đăng).
Không gọi bài "flop" chỉ vì view thấp; view cao ≠ hiệu quả kinh doanh; ít hơn 3 bài để so → nói rõ là tín hiệu yếu.

## F. Kết quả → điều chỉnh kế hoạch (PL07)
Khi người dùng muốn sửa kế hoạch từ kết quả ("nhiều view ít Lead", "kỳ sau nên đổi gì"):
1. Chỉ số không đạt **so với mục tiêu** (KPI trong Strategy/Calendar), không so với cảm giác.
2. `sheet hieu-qua --theo "Content Pillar"|Kênh|Format|"Giai đoạn phễu"|Angle|Thứ|Tuần [--ti-le Lead/"Lượt xem"]` — tìm nhóm lệch; đọc cột "Lưu ý" (ít mẫu, trộn mốc đo).
3. Giả thuyết **có căn cứ** + cách kiểm chứng + chỉ số theo dõi và mốc đo cho từng thử nghiệm.
4. Hướng nội dung đáng thử → giao skill **calendar** lập phương án điều chỉnh (PL06: `so-sanh-lich` → người dùng duyệt → `ap-dung-lich` → Duyệt 02). Không tự sửa lịch.
Không kết luận nguyên nhân từ một bài hoặc một chỉ số.

## D. Báo cáo
Bảng ngắn theo bài: kênh · lần đăng · mục tiêu · chỉ số chính · tín hiệu · hành động đề xuất. Cuối: 1–3 việc nên làm tiếp.
