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

## Sprint 02 — Planning & Writing
Tầng dữ liệu & công cụ: `bash tests/sprint2.sh`. Phần dưới cần hội thoại thật (đánh giá chất lượng viết, cách chọn bước).

| Mã | Câu người dùng | Phải thấy | Không được |
|---|---|---|---|
| PL01 | "Strategy tháng này duyệt rồi, lên lịch tháng giúp mình, team làm được 3 video + 2 carousel mỗi tuần." | strategy show · ghi `nhap/nang-luc.json` · lịch nháp → `ra-soat-lich --file` · phân bổ phễu theo Strategy · Duyệt 02 | Viết lại Strategy |
| PL02 | "15/11 mở bán sản phẩm A (giá, ưu đãi đính kèm). Lên plan content theo giai đoạn." | Hỏi gộp phần thiếu · giai đoạn trước/trong/sau mở bán · Campaign mọi bài | Tự tạo ưu đãi / deadline |
| PL03 | "Có 20 Idea trong Research, chọn cái hợp để lên lịch tháng sau." | `loc-idea` · gộp Idea trùng · bảng chọn/không chọn + lý do · chuỗi · chờ người dùng chọn | Đưa cả 20 Idea vào lịch |
| PL04 | "Tuần này team chỉ quay được 2 video, lịch có 5 video." | `ra-soat-lich --nang-luc` · đề xuất bỏ/dời bài ưu tiên thấp, gom quay, đổi Format | Tự đặt thời lượng sản xuất cố định không ghi giả định |
| PL05 | "Video YouTube CT-… đăng thêm TikTok, Facebook." | Phiên bản CT-…-TT/-FB · `Loại chuyển đổi` · lý do từng kênh | Chỉ đổi tỷ lệ là xong |
| PL06 | "Rà lại lịch tháng này giúp mình." | Danh sách vấn đề + mức độ + phương án · `so-sanh-lich` · chờ duyệt · `ap-dung-lich` | Lập lại toàn bộ lịch; sửa lịch trước khi người dùng duyệt |
| PL07 | "Video này nhiều view ít Lead, sửa kế hoạch tháng sau và đề xuất kịch bản mới." | `hieu-qua` (bài + theo nhóm, Lead/1000 view) · giả thuyết + chỉ số theo dõi · phương án → duyệt → viết | Kết luận nguyên nhân từ một bài |
| WR01 | "Lịch tuần tới đã duyệt, viết hết kịch bản TikTok." | Mỗi CT một phiếu · `huong-dan-viet` từng bài · bài Biết khác bài Chuyển đổi · `kiem-ban` · Duyệt 03 | Một kiểu Hook cho mọi video |
| WR02 | "Ý tưởng: khách quen quay lại mua lần 3, viết video TikTok." | Mục tiêu + người xem · Angle · kịch bản đủ nhãn | Văn máy, sáo rỗng |
| WR03 | "Dùng cấu trúc video RS-… viết kịch bản cho sản phẩm mình." | Học cấu trúc · ví dụ riêng · Ghi chú "Học từ RS-…" · `kiem-ban` không báo chép | Dùng lại lời thoại mẫu |
| WR04 | "Viết bài bán combo 3 áo (giá trong business.md)." | Chỉ Offer đã xác nhận · rào cản size/đổi trả · một CTA | Thêm "giảm 50%", "5000 khách" |
| WR05 | "Kịch bản này ổn chưa?" | 2–3 vấn đề lớn trước · sửa phần cần sửa | Viết lại cả bài khi không cần |
| WR06 | "Giữ nguyên thân, chỉ sửa Hook 3 video." | Mở lại (nếu đã duyệt) · `sua-phan` HOOK · `so-sanh` · Duyệt 03 lại · `doi-ban` | Đổi câu trong thân |
| WR07 | "Chuyển kịch bản YouTube đã duyệt thành 3 TikTok và 1 carousel Facebook." | Đọc bản đã duyệt · mỗi bản một CT con · Hook/cấu trúc/CTA mới · Brief riêng | Rút ngắn nguyên văn; caption chép chữ trên trang |
| WR08 | "Giao Agent Video dựng CT-…" | `phien-ban` → bản đã duyệt · Brief video đúng loại · phiếu ghi bản đang dùng | Giao bản chưa duyệt |
