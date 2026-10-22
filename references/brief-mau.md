# Research Brief — Agent cần gì trước khi bắt đầu

Agent bắt đầu bằng một **Research Brief**. Không bắt buộc doanh nghiệp có sẵn Marketing Plan.
Mỗi đợt research một Brief, lưu ở tab `01 Research · Brief`.

## Thông tin cần (cột trong tab Brief)
| Thông tin | Cột | Agent cần biết |
|---|---|---|
| Ngành / sản phẩm | `Ngành / sản phẩm` | Lĩnh vực, sản phẩm hoặc dịch vụ nào? |
| Nhóm khách hàng | `Nhóm khách hàng` | Muốn hiểu nhóm khách nào? |
| Mục đích | `Mục đích research` | Tìm Insight · Tìm chủ đề mới · Xem đối thủ · Tìm cách triển khai Content · Nghiên cứu tổng thể |
| Câu hỏi | `Câu hỏi cần trả lời` | 3–5 câu hỏi cụ thể đợt này cần trả lời |
| Phạm vi | `Thị trường / khu vực`, `Nền tảng`, `Khoảng thời gian` | Thị trường, khu vực, nền tảng, thời gian nghiên cứu |
| Đối thủ | `Đối thủ / creator` | Thương hiệu/creator cần nghiên cứu nếu đã xác định (3–5) |
**Bổ sung nếu có:** Business Context, Brand Guidelines, dữ liệu Content đã đăng, file CSKH/CRM, phản hồi Sales, kết quả kinh doanh
(đánh dấu `Có Business Context`, `Có Brand Guidelines`; file nội bộ đặt trong `nhap/`).

**Chi tiết quét (Agent đề xuất, người dùng sửa):**
- `Từ khoá hạt giống`, `Nhóm chủ đề` — theo cách khách nói, không theo cách doanh nghiệp gọi sản phẩm.
- Nhánh 1: `N1 – Google / Trends keyword` · `N1 – TikTok / YouTube keyword` · `N1 – Bình luận & cộng đồng` (bài, group công khai, Threads) ·
  `N1 – Shopee / TikTok Shop` (link shop/sản phẩm) · `N1 – Google Maps` (địa điểm) · `N1 – Dữ liệu nội bộ` (tên file trong nhap/).
- Nhánh 2: `N2 – Kênh đối thủ & creator` (@TikTok, Fanpage, YouTube, Instagram, Threads) · `N2 – Meta Ads Library` (keyword, tên) ·
  `N2 – Quảng cáo TikTok` · `N2 – Google Ads Transparency` (domain) · `N2 – Landing page / Website / Blog` · `N2 – Shopee / TikTok Shop đối thủ`.
- `Số mẫu` — ví dụ "mỗi truy vấn 5–10 kết quả Google; mỗi đối thủ 10 video 30 ngày; 30 bình luận; 20 review 3–4 sao + 10 review 1 sao".
- `Ngoài phạm vi` — những gì không quét để không lan man. `Nhánh chạy` — cả hai / một nhánh.

## Agent làm gì với đầu vào
1. **Đọc dữ liệu đã có trên Google Sheets** để tránh nghiên cứu lại (Brief cũ, các dòng tab 01 Research của kỳ này và kỳ trước).
2. **Chọn nguồn theo ngành và mục đích** — không bắt buộc quét mọi nền tảng. Ví dụ cửa hàng có địa điểm → Google Maps; bán online → Shopee;
   mục đích "Xem đối thủ" → chủ yếu Nhánh 2.
3. Xác định **từ khoá hạt giống, nhóm chủ đề, đối thủ và phạm vi mẫu**. Kiểm nhanh gợi ý tìm kiếm Google để chọn từ khách thật dùng.
4. **Đề xuất phạm vi để người dùng xác nhận.**
5. Sau khi xác nhận mới thu thập dữ liệu và cập nhật về Sheets.

Ví dụ: cửa hàng thời trang second hand → nghiên cứu cách giới trẻ tìm quần áo second hand, những điều họ lo ngại khi mua đồ cũ và cách các cửa
hàng tương tự xây dựng nội dung TikTok.

Thiếu thông tin cốt lõi → chỉ hỏi phần thiếu trong 5 thông tin cần (gộp một lượt). Chưa có danh sách đối thủ mà mục đích cần Nhánh 2 → hỏi.

## Mặc định an toàn khi người dùng chưa nói số mẫu
Mỗi nhánh tối đa ~15 trang mạng xã hội trong một lượt; 3–5 đối thủ × 10 bài trong 30 ngày; 30–50 câu nói khách.
Giữ an toàn cho tài khoản Facebook/TikTok của người dùng.

## Xác nhận phạm vi (gate BRIEF — bắt buộc trước khi quét)
1. `sheet add Brief --json '{...}'` (Bản nháp) → `sheet move RB-… "Chờ chốt"`.
2. Trình bảng ngắn: 5 thông tin cần + câu hỏi + nguồn sẽ quét theo nhánh + số mẫu + ngoài phạm vi + ước lượng thời gian.
   Hỏi: "Phạm vi này đúng chưa? Trả lời **ok** để bắt đầu, hoặc sửa chỗ cần sửa."
3. Đồng ý → `sheet approve RB-… --gate BRIEF --decision duyet --xac-nhan "<lời người dùng>"` (→ Đã chốt). Sửa → `sheet move RB-… "Bản nháp"`, `sheet update RB-… …`, trình lại.
