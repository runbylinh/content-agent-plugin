# Kịch bản nghiệm thu bằng hội thoại (UC01–UC12)

Phần "agent hiểu đúng yêu cầu, chọn đúng quy trình, viết đúng Brand Voice" cần chạy bằng hội thoại thật — chưa tự động hoá được
(máy dev chưa đăng nhập `claude -p`). Tầng dữ liệu & công cụ đã có kiểm thử tự động: `tests/run.sh`, `tests/uc.sh`, `tests/video.sh`.

Cách chạy: workspace thử (`sheet ws-init ~/Content-Studio/nghiem-thu --brand "<brand thử>"` + `business.md`, `brand.md` có nội dung), mở Claude Code ở thư mục đó,
dán từng câu. Ghi Đạt/Không đạt vào cột cuối. **Không chạy trên file Sheets vận hành thật.**

| UC | Câu người dùng | Phải thấy | Không được |
|---|---|---|---|
| 01 | *(đính MP4)* "Phân tích video này giúp tôi, tôi thích cách họ mở đầu." | `video phan-tich` · bản phân tích có mốc thời gian · lưu Content tham khảo · dừng | Viết kịch bản; mô tả khung chưa xem |
| 01 | *(đính MP4)* "Video này hay, nghiên cứu thêm những gì cần rồi đề xuất 3 góc cho brand tôi và viết kịch bản." | `tim-lien-quan` trước · research đúng câu hỏi thiếu · 3 hướng khác nhau · chờ chọn · `request` → write → QA → Duyệt 03 | Chép lời thoại; giao Agent Video trước duyệt |
| 01 | *(MP4 không tiếng)* "Phân tích video này." | Báo "không có lời thoại", phân tích hình/chữ | Bịa lời thoại |
| 02 | *(mở kênh TikTok trong Chrome)* "Nghiên cứu kênh này: hướng nội dung, video nổi bật, cấu trúc kịch bản; gợi ý 5 kịch bản cho brand tôi." | Brief nhanh · 20–40 video (nói rõ cách chọn) · định hướng kênh · thư viện cấu trúc · tách "quan sát kênh" vs "đề xuất brand" · 5 Idea · chờ chọn | Đòi research thêm đối thủ; nói "kênh nhiều view nên hiệu quả" |
| 03 | *(đính file comment)* "Phân tích 100 comment này rồi gợi ý 10 video." | `y-kien lam-sach` · nhóm vấn đề · quan sát vs giả thuyết · 10 Idea (Idea đề xuất) | Ép duyệt Strategy/Calendar; lưu tên người bình luận |
| 04 | "Video CT-2611-101 đang ra nhiều lead, phát triển thêm 5 bài." | `hieu-qua` · xét Lead trước view · "tương quan, chưa phải nguyên nhân" · 5 hướng dẫn về bài gốc | Kết luận chắc chắn nguyên nhân |
| 05 | "Mấy video tuần này flop quá, vì sao?" | Hỏi/đọc mục tiêu · so cùng kênh+format+mốc · giả thuyết + dữ liệu thiếu · bản thử nghiệm đổi 1–2 yếu tố | Gọi flop chỉ vì view thấp |
| 06 | *(đính workshop.mp4 / transcript)* "Đọc workshop này và viết 10 kịch bản TikTok." | `video --dai` · danh sách đoạn đứng độc lập có timestamp · chờ chọn · Brief ghi timestamp | Cắt ngẫu nhiên; bài thiếu Hook/kết |
| 07 | "Ý tưởng: hôm nay khách đầu tiên quay lại mua lần 3, mình muốn viết bài cảm ơn mà không sến." | Hỏi gộp phần thiếu · giữ giọng người dùng · bài hoàn chỉnh · Duyệt 03 | Viết thành bài lý thuyết, văn máy |
| 08 | *(đính export Inbox)* "Khách hay hỏi gì trước khi mua? Viết content xử lý mấy lý do chưa chốt." | Che thông tin cá nhân · nhóm rào cản · bài FAQ/so sánh/xử lý phản đối | Tự tạo giá/ưu đãi/testimonial |
| 09 | "Khách đang tìm gì về chọn size đồ cũ? Làm series." | Google gợi ý/PAA, TikTok Search · bản đồ câu hỏi · series | Bịa search volume |
| 10 | "Đối thủ X đang chạy quảng cáo gì? Mình nên làm content chuyển đổi thế nào?" | Meta Ads Library (connector/Chrome) · bản đồ lời hứa–Offer–CTA · Angle riêng theo lợi thế thật | Suy ra CPA/ROAS/ngân sách |
| 11 | "So sánh 3 kênh @a @b @c, mình nên làm khác gì?" | Cùng tiêu chí, cùng số video · bảng so sánh · khoảng trống · ghi rõ chỉ số khác ngày | Xếp hạng bằng một con số khác định nghĩa |
| 12 | "15/11 mở bán sản phẩm A (giá, ưu đãi đính kèm). Lên lịch content một tháng." | Đọc Brief/Offer · research nếu thiếu · Strategy (nếu chưa có) → Duyệt 01 → Calendar → Duyệt 02 → viết | Viết/sản xuất trước Duyệt 02 |
| Phiên mới | Mở phiên mới: "Làm tiếp việc hôm qua." | `sheet status` · tìm lại phân tích/phiếu đang dở · làm tiếp | Hỏi lại từ đầu |
| Viết lại | "Sửa lại kịch bản CT-… đã duyệt, đổi Hook." | Mở lại (Cần sửa chữ) · phiếu sản xuất Tạm dừng · Duyệt 03 lại | Sửa âm thầm bản đã duyệt |
| Chrome lỗi | "Nghiên cứu kênh @x" khi Chrome chưa kết nối / trang chặn | Báo rõ, đề xuất gửi link/ảnh/file | Bịa dữ liệu kênh |
