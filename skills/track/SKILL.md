---
name: track
description: >-
  Ghi từng lần đăng vào tab 05 Distribution (một Content đăng nhiều kênh, nhiều lần, Organic/Paid), lấy số liệu ở mốc 48 giờ và 7 ngày vào 06 Performance (Meta Ads, TikTok Ads qua connector; organic, lead, đơn do người dùng nhập), đọc tín hiệu theo mục tiêu và đề xuất Nhân rộng / Sửa Content / Nghiên cứu bổ sung. Không tự đổi Strategy. Dùng khi người dùng gõ /content-agent:track, nói "đã đăng bài CT-…", "đây là link bài", "bài này chạy thế nào", "đo hiệu quả content", "bài nào nên nhân rộng", "chọn bài chạy ads".
argument-hint: "[CT-ID] [link]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Đăng & đo lường → đề xuất cải tiến

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/do-luong.md`, `nguyen-tac.md`, `trang-thai.md`.
Luôn nói tiếng Việt.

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

## D. Báo cáo
Bảng ngắn theo bài: kênh · lần đăng · mục tiêu · chỉ số chính · tín hiệu · hành động đề xuất. Cuối: 1–3 việc nên làm tiếp.
