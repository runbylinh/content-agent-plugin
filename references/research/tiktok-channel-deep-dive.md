# Nghiên cứu kênh TikTok chuyên sâu (TikTok Channel Deep Dive)

Chế độ mở rộng của Research: **một (hoặc vài) kênh cụ thể** → định hướng nội dung của kênh → thư viện cấu trúc kịch bản → hướng áp dụng cho thương hiệu
→ Idea → kịch bản mới (qua skill write). Không bắt nghiên cứu thêm 3–5 đối thủ, không bắt chạy lại Research khách hàng / Strategy / Calendar.

## Các dạng yêu cầu
| Người dùng nói | Làm | Dừng |
|---|---|---|
| "Nghiên cứu kênh @x" / "kênh này làm nội dung theo hướng nào" | Mục 1–4 | Đầu ra 1 (+2 nếu hỏi cấu trúc) |
| "So sánh @x với @y" | Mục 1–4 cho từng kênh + bảng so sánh | Đầu ra 1–2 |
| "Nghiên cứu kênh của mình" | Như trên, `Nhánh nghiên cứu = Content nội bộ đã đăng`; có số liệu nội bộ (06 Performance) thì dùng | Đầu ra 1–2 + điểm cần cải thiện |
| "Chỉ bóc cấu trúc kịch bản để tham khảo" | Mục 1–2, 4 | Đầu ra 2 |
| "… rồi gợi ý / viết kịch bản cho thương hiệu tôi" | Toàn bộ, sang skill write | Duyệt 03 |

## 1. Phạm vi (Brief nhanh)
Kênh (URL hoặc tab TikTok người dùng đang mở) · mục đích (học xây kênh / tìm chủ đề / cấu trúc kịch bản / phát triển Content) · khoảng thời gian · số video.
Không nói → đề xuất **20–40 video**: phần lớn video gần đây + một số video nổi bật (để so sánh), ghi rõ cách chọn. Đã đủ thông tin → không hỏi lại.
`sheet brief-nhanh --json '{"Mục tiêu đợt research":"Nghiên cứu kênh TikTok @x — <mục đích>","Nhánh 2 – Đối thủ, Creator × Keyword":"TikTok: @x — <N> video, <khoảng thời gian>, gần đây + nổi bật",
"Số mẫu cần lấy":"<N> video","Khoảng thời gian nội dung":"…"}' --xac-nhan "<lời yêu cầu của người dùng>"`.
Mục đích đổi định hướng chiến lược chính thức → làm research xong mới sang skill strategy (Duyệt 01).

## 2. Thu thập (subagent `research-content`, chế độ "kênh TikTok", Claude in Chrome)
Mỗi video một dòng `01 Research` (Nhóm kho Content tham khảo, Mức kết luận **Dữ liệu gốc**, Nhánh nghiên cứu Content đối thủ / Creator hoặc Content nội bộ đã đăng):
| Ghi | Cột |
|---|---|
| URL | Link nguồn (chống trùng tự động) |
| @kênh · TikTok · ngày đăng · thời lượng | Nguồn / nền tảng (+ ngày đăng, thời lượng ở đầu Quan sát) |
| Topic · Angle · Hook · Format | Topic / Hook / Angle / Format |
| Cấu trúc nội dung, thông điệp, CTA, nhận xét cách làm | Quan sát / trích dẫn gốc (mô tả, không chép lời) |
| View · thích · bình luận · chia sẻ **đang hiển thị** + ngày xem | Chỉ số công khai |
| Câu hỏi / phản hồi đáng chú ý của người xem | Ghi chú / giới hạn (nguyên văn ngắn, không tên người) — câu hỏi khách hàng thật → thêm dòng Insight khách hàng |
| Loại mẫu: Gần đây / Nổi bật / Thông thường; phần đã xem được | Ghi chú / giới hạn |
Cách xem: mở trang kênh → cuộn để lấy danh sách và số view hiển thị → mở từng video đã chọn → đọc caption, chữ trên màn hình, phụ đề (nếu bật), bình luận đầu;
chụp màn hình ở đoạn mở đầu. **Trình duyệt không nghe được tiếng**: nếu không có phụ đề/transcript hiển thị thì lời thoại = "chưa đọc" — không suy ra lời thoại,
không kết luận cách dựng ngoài những gì thấy. Video tiêu biểu cần bóc kịch bản đầy đủ → đề nghị người dùng lưu file (từ app) và gửi; khi đó đọc bằng
`video phan-tich` (xem `content-reference.md`). Không tự tải video. Không đăng nhập hộ, không bấm theo dõi/thích/bình luận.
Không đọc được video / chỉ số → ghi "Không truy cập được — <lý do>" / để trống, không tự điền. Chỉ xem được một phần kênh → nói rõ "đã xem N/… video".
Không chỉ chọn video nhiều view. Chỉ số giữa các video chỉ so trong cùng kênh, cùng khoảng tuổi bài; số liệu thiếu / lệch thời điểm → ghi rõ.

## 3. Tổng hợp định hướng kênh — Đầu ra 1
Một dòng `Content tham khảo`, Mức kết luận Tín hiệu lặp lại / Quan sát, Quan sát bắt đầu bằng "Định hướng kênh @x:", Reference ID liên quan = các RS video. Nội dung:
- **A. Định hướng nội dung** — phục vụ nhóm người xem nào · Pillar / nhóm chủ đề chính · chủ đề làm thường xuyên · thông điệp / quan điểm lặp lại ·
  hình ảnh người xuất hiện / thương hiệu · vai trò Biết / Cân nhắc / Chuyển đổi (chỉ khi có căn cứ).
- **B. Cách vận hành** — tần suất đăng trong phạm vi xem · Format · series · cách khai thác lại một chủ đề · cách làm lặp lại · CTA & điểm đến chuyển đổi thấy được.
- **C. Tín hiệu đáng chú ý** — nhóm chủ đề có view nổi bật **so với mặt bằng kênh** · Hook/Format dùng nhiều · kiểu video nhiều câu hỏi/thảo luận · phần chưa đủ dữ liệu.
Không kết luận một dạng kịch bản "giữ chân tốt" / "chuyển đổi tốt" khi không có số liệu tương ứng.

## 4. Thư viện cấu trúc kịch bản — Đầu ra 2
Với video tiêu biểu (đọc đủ nhất): Hook mở đầu (đặt vấn đề / đối lập / tình huống / kết quả trước / câu hỏi…) · cách dẫn dắt (thứ tự hé lộ) · phần chính
(giải thích / hướng dẫn / kể / so sánh / chứng minh) · bằng chứng (ví dụ, số liệu, trải nghiệm, demo, phản hồi) · nhịp (chuyển ý, đổi cảnh, chữ trên màn hình) ·
kết (payoff, kết luận, CTA). Rồi tìm **mẫu cấu trúc lặp lại** trên nhiều video — rút từ chính các video đã xem, không áp công thức có sẵn.
Mỗi cấu trúc một dòng `Content tham khảo` (Mức kết luận Tín hiệu lặp lại), Quan sát bắt đầu "Cấu trúc kịch bản: <Tên>":
tên · các bước · video minh hoạ (Reference ID liên quan) · `Số lần lặp trong mẫu` = x/y video · loại chủ đề hợp · điểm mạnh / hạn chế ·
điều kiện để thương hiệu khác áp dụng (ở Insight / giả thuyết). Không chép nguyên văn kịch bản, câu chuyện, ví dụ hay cách thể hiện đặc trưng của Creator.

## 5. Hướng áp dụng cho thương hiệu — Đầu ra 3
Tách bạch **A. Quan sát về kênh tham khảo** và **B. Đề xuất cho thương hiệu** (đánh giá theo khách mục tiêu, sản phẩm, mục tiêu Content, định vị,
nguồn lực sản xuất, Research & hiệu quả nội bộ — đọc business.md, brand.md, `sheet strategy show`, 01 Research, 06 Performance).
Trả lời: chủ đề nào nên học · cấu trúc nào áp dụng được · phần nào cần đổi · phần nào không hợp · có cần research bổ sung trước khi viết không (nếu có → research
có chọn lọc như `content-reference.md` mục 4). Đổi định hướng chính thức → đề xuất, sang skill strategy và chờ Duyệt 01; chỉ mượn một cách viết / format → không cần Strategy mới.

## 6. Idea & kịch bản — Đầu ra 4
3–5 Idea (hoặc số người dùng yêu cầu): Topic · Angle · Hook · thông điệp · **cấu trúc kịch bản chọn dùng + lý do** · Insight & video tham khảo liên quan (RS) ·
phần còn thiếu căn cứ. Ghi `Cơ hội & Idea` (Idea đề xuất). Người dùng chọn (gate KHO) → viết bằng skill **write** (bài lẻ: `sheet request`; vào kế hoạch: skill calendar
+ Duyệt 02). Kịch bản đủ: Hook · lời thoại · các đoạn chính · cảnh quay/minh hoạ · text trên màn hình · ghi chú dựng · payoff · CTA · caption · Brief Agent Video.
`content-qa` → **Duyệt 03**. Chưa duyệt thì không giao sản xuất, không đăng.

## So sánh nhiều kênh (UC11)
Thống nhất trước khi thu thập: cùng số video mỗi kênh, cùng khoảng thời gian, cùng cách chọn mẫu, cùng bộ tiêu chí (Pillar, Topic, Angle, Hook, Format, CTA, tần suất,
cấu trúc kịch bản). Bảng so sánh (một dòng `Content tham khảo` "So sánh kênh: @a · @b · @c", Reference ID liên quan = dòng định hướng từng kênh):
tiêu chí × kênh · cách làm chung · điểm khác biệt · **khoảng trống** (chủ đề có nhu cầu — dẫn Insight — nhưng ít kênh làm tốt) · cơ hội cho thương hiệu.
Chỉ số giữa các kênh: chỉ so khi cùng định nghĩa và cùng thời điểm xem; khác nền tảng / khác ngày → ghi rõ giới hạn, không xếp hạng bằng một con số.

## Báo cáo
Phạm vi đã xem (kênh, N video, loại mẫu, phần không truy cập được) · Đầu ra 1–3 tóm tắt · Idea / kịch bản · ID đã ghi · việc chờ người dùng.
