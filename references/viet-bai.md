# Content Writing & Reformat

**Nhiệm vụ:** chuyển ý tưởng đã chọn thành bài viết, caption, kịch bản, nội dung hoàn chỉnh cho từng kênh, rồi chuẩn bị Brief để Agent Ảnh và
Agent Video sản xuất. Writing là chức năng của Agent Content, không phải agent thứ tư. **Writing không tự đăng bài, không thiết kế ảnh, không dựng video.**

**Thư viện viết theo nền tảng (bắt buộc):** quy trình 7 bước dưới đây là khung chung; **cách viết cụ thể** lấy từ `viet/` — chạy
`sheet huong-dan-viet <CT>` để biết loại viết và tài liệu phải đọc (TikTok tiếp cận/chuyên môn/chuyển đổi/chuỗi, YouTube Shorts/dài, Ads Meta/TikTok/YouTube,
Facebook các loại, Threads, Email/Zalo/Blog, Brief ảnh/video, chuyển thể, biên tập, QA theo loại). Không viết mọi nền tảng bằng một công thức.

## Chế độ
| Chế độ | Người dùng giao | Agent lấy đầu vào | Cách ghi vào kho |
|---|---|---|---|
| Viết theo Calendar | Viết bài đã duyệt trong lịch | Content ID, Strategy, Calendar, Research | CT Đã lên lịch / Cần sửa chữ → phiếu viết (TASK-) ở 04 Production |
| Viết một bài riêng | "Viết bài Facebook / kịch bản TikTok về…" | Brief, mục tiêu, chủ đề, dữ liệu đã có | `sheet request --json '{…}' --xac-nhan "<yêu cầu>"` → CT mới ở Đã lên lịch |
| Biên tập | Sửa bài, thay Hook, rút ngắn, chỉnh giọng | Bản cũ + yêu cầu sửa | Bài trong kho: mở lại (Cần sửa chữ) rồi sửa; bài ngoài kho: `request` |
| Tái định dạng | Video → carousel, bài viết → video… | Nội dung gốc, kênh, định dạng đích | Phiên bản con (`Parent Content ID`) hoặc `request` cho nội dung ngoài kho |
| Nhân rộng | Phát triển nội dung đã hiệu quả thành hướng mới | Content gốc, kết quả, Insight | Phiên bản Repurpose — qua Calendar (Duyệt 02) |
Yêu cầu độc lập: chỉ kiểm thông tin còn thiếu cho đúng bài đó — **không** đòi xây Strategy hay Calendar.

## Đầu vào
**Từ Calendar:** Content ID, Parent · mục tiêu (thu hút / cân nhắc / hành động) · nhóm khách · Topic, Angle, thông điệp, Hook đề xuất · Pillar,
giai đoạn · kênh, Format, CTA, ngày đăng · Insight, Idea, nguồn Research · tư liệu (thông tin sản phẩm, ảnh/video gốc, bài cũ, ví dụ thật).
Phải hiểu **bài này làm ra để làm gì** trước khi viết. Không tự đổi Angle hay hướng bài vì thấy ý khác hấp dẫn hơn.
**Thương hiệu (brand.md):** giọng văn, xưng hô, cách muốn được nhớ, thông điệp ưu tiên, từ/kiểu nội dung tránh, thông tin và cam kết được phép dùng.
Chưa có → tham khảo bài mẫu người dùng xác nhận, hoặc hỏi ngắn phong cách.
**Research:** Insight, câu hỏi khách (`Quan sát / trích dẫn gốc`), mẫu Content tham khảo, dữ liệu hiệu quả cũ — để mở bài sát vấn đề, lấy câu hỏi thật làm chất liệu,
chọn cách thuyết phục, tham khảo cấu trúc. **Không sao chép đối thủ.**

## Bước 1 — Kiểm tra yêu cầu
Mục tiêu rõ? Topic, Angle, thông điệp thống nhất? Đối tượng, kênh? Đủ thông tin sản phẩm và bằng chứng? CTA hợp hành động doanh nghiệp muốn?
Thuộc Calendar hay yêu cầu riêng? Thiếu → chỉ hỏi thông tin **thực sự ảnh hưởng** bài (ví dụ bài ưu đãi chưa có giá/điều kiện → phải hỏi;
không tự tạo ưu đãi hay cam kết).

## Bước 2 — Bố cục (đầu phần chữ trong phiếu viết, hoặc đầu Google Doc)
Hook (vấn đề, câu hỏi, tình huống, điểm đáng chú ý) → nội dung chính (giải thích, chứng minh, kể) → cách dẫn dắt → thông điệp cần nhớ → CTA.
Không có cấu trúc cố định: hướng dẫn = các bước rõ · so sánh = tiêu chí · giải đáp rào cản = lý do + bằng chứng · bán hàng = sản phẩm, lợi ích,
Offer thực tế, hướng dẫn hành động · video ngắn = vào vấn đề nhanh, giữ chú ý.

## Bước 3 — Viết Content gốc (phiếu viết ở tab `04 Production`: Loại nhiệm vụ Writing, cột `Hook / Caption / Kịch bản`)
**A. Bài viết & caption** (Facebook, Threads, cộng đồng, website): Hook/tiêu đề, nội dung chính, ví dụ/bằng chứng, biên tập dễ đọc đúng giọng, CTA.
Có thể đăng trực tiếp nếu không cần hình/video.
**B. Kịch bản video** — đủ để người quay và Agent Video hiểu cách triển khai, mỗi đoạn:
`[Cảnh n] Hook/lời thoại: … | Cảnh quay: … | Text trên màn hình: … | Tư liệu: … | Ghi chú dựng: …` và đoạn CTA kết.
Video nói trước máy quay: lời thoại tự nhiên theo đoạn. Video demo/sản phẩm: ghi rõ hình xuất hiện tương ứng lời thoại nào.
**C. Carousel / bài ảnh** (chia rõ `[Trang 1]`, `[Trang 2]`…): trang mở đầu (tiêu đề/Hook) · các trang nội dung (mỗi trang một ý, có thứ tự) · trang kết (kết luận/CTA);
có thể ghi hướng minh hoạ từng trang. Đây là chữ — chưa phải file ảnh.
**D. Dạng khác** (email, cộng đồng, chuỗi bài, bài chuyên sâu): theo mục tiêu và cách dùng riêng; không dùng một mẫu caption chung cho mọi nền tảng.
Ghi các phần theo nhãn trong cùng ô: `HOOK: … / BÀI VIẾT: … / CAPTION: … / CTA: …` (hoặc `[Cảnh n]`, `[Trang n]`).
**Nơi lưu — hỏi người dùng trước mỗi đợt viết** (trừ khi `luu_ban_viet` trong `content-studio.json` đã là `o` hoặc `doc`):
- Trong ô: `sheet update TASK-… --json '{"Hook / Caption / Kịch bản":"…"}'` (ô Sheets chứa tối đa ~50.000 ký tự).
- Google Doc: viết `nhap/<CT>.md` → `sheet doc TASK-… --file nhap/<CT>.md` (Doc vào thư mục Drive "05 Nội dung dài", link ghi vào `Link bản viết / kịch bản`);
  ô vẫn giữ Hook + caption ngắn để xem nhanh.

## Bước 4 — Biên tập & tự kiểm tra (tóm tắt vào `Ghi chú` của phiếu; subagent `content-qa` kiểm độc lập)
**Nội dung:** đúng Topic, Angle, thông điệp · không lệch mục tiêu · đủ thông tin và bằng chứng · **không tự tạo số liệu, đánh giá khách, kết quả, cam kết** ·
không đưa chi tiết của đối thủ vào bài khi chưa xác nhận.
**Cách viết:** tự nhiên, dễ hiểu, hợp nhóm khách · không lặp ý, không dài dòng · Hook liên quan trực tiếp phần sau · dẫn dắt hợp định dạng · CTA rõ, không gượng.
**Khả năng sản xuất:** quay/thiết kế được với nguồn lực hiện có · cảnh quay, tư liệu, minh hoạ đã xác định · không mô tả cảnh hoặc đặc tính sản phẩm chưa có căn cứ.

## Bước 5 — Tái định dạng & nhân rộng
Tận dụng tốt một nội dung gốc thay vì viết lại từ đầu cho từng kênh — nhưng không mặc định đăng mọi nền tảng.
- **Reformat** (video → carousel, video → bài viết, bài viết → kịch bản, bài chuyên sâu → chuỗi bài ngắn): giữ ý chính và bằng chứng, viết lại cấu trúc
  hợp định dạng mới. Không bê nguyên lời thoại thành chữ trên ảnh.
- **Repurpose** (angle mới, tách một phần thành bài riêng, hướng dẫn → giải đáp câu hỏi, giải thích → so sánh/tình huống nếu dữ liệu hỗ trợ):
  nội dung mới phải có mục đích và giá trị riêng — không chỉ rút ngắn hay đổi tiêu đề.
- **Resize** là việc của Agent Ảnh/Video. Agent Content chỉ xác định: nội dung giữ nguyên · kênh và tỷ lệ xuất · yêu cầu bố cục/thay đổi chữ · phần được cắt/phải giữ.
Mỗi phiên bản (phiếu Reformat của CT phiên bản, ví dụ CT-2611-001-FB): kênh, Format, mục tiêu, chữ/kịch bản phù hợp, CTA theo kênh, yêu cầu ảnh/video nếu cần.
Không tạo phiên bản chỉ khác tên nền tảng mà nội dung giống hệt. Thiếu nguồn lực → ưu tiên bản gốc và phiên bản có giá trị nhất.

## Bước 6 — Brief cho Agent Ảnh / Video (cột `Brief ảnh / video`, `Kích thước / tỷ lệ`, `Link tư liệu / Brand Kit` — mẫu ở `content-package.md`)
Brief ảnh: Content ID · kênh, Format, kích thước · nội dung chữ hoàn chỉnh · chữ trên từng trang/ảnh · bố cục, phong cách, tham khảo · logo, màu, font,
tài nguyên · yêu cầu Resize/chỉnh sửa/tạo mới.
Brief video: Content ID · kênh, Format, thời lượng · kịch bản, lời thoại, cảnh quay · text xuất hiện · footage/hình cần dùng · phụ đề, nhịp dựng, cắt clip ·
Resize/Reformat và file cần xuất.
Đủ để nhận việc **không phải hỏi lại toàn bộ nội dung**. Thiếu footage/ảnh sản phẩm thật → ghi rõ "Tư liệu còn thiếu: …" trong Brief, không tự tạo tư liệu thay thế.

## Bước 7 — DUYỆT 03 (nội dung chữ & Brief)
`sheet move CT-… "Chờ duyệt chữ"` (lệnh chặn nếu phiếu viết chưa có chữ/link; tự đặt Trạng thái duyệt chữ = Chờ duyệt). Người dùng kiểm: đúng ý chưa? Hook, thông điệp, CTA? đúng giọng thương hiệu?
phiên bản đa kênh hợp lý? Brief đủ để thiết kế/dựng? **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve CT,… --gate 03 --decision duyet --xac-nhan "<lời người dùng>"`.
- Sửa → `--decision sua --note "<phản hồi>"` (ghi vào `Phản hồi sửa`, +1 `Số lượt sửa`) → `Đang viết` → cập nhật đúng phần được phản hồi → `Chờ duyệt chữ` → trình lại phần đã đổi.
- Người dùng có thể tự chọn "Đã duyệt" ở cột Trạng thái duyệt chữ trong Sheets → `sheet sync`.
Sau duyệt: **bài chữ** → hỏi "đăng được luôn chứ?" rồi `--gate 04` (Chờ đăng) · **bài ảnh** → chờ Agent Ảnh · **bài video** → chờ Agent Video ·
**cả hai** → phiếu sản xuất độc lập (skill produce).
Chữ đã duyệt bị đổi sau khi giao sản xuất → `sheet move CT-… "Cần sửa chữ" --note` (phiếu ảnh/video tự **Tạm dừng** — không dựng tiếp bản cũ), duyệt lại.

## Trạng thái Writing ↔ trạng thái Content
Chờ viết = `Đã lên lịch` · `Đang viết` · `Chờ duyệt chữ` · `Cần sửa chữ` · `Đã duyệt chữ` (phiếu viết Hoàn thành) · `Chờ sản xuất` ·
Hoàn thành phần chữ = đã duyệt chữ và đã giao phiếu (hoặc bài chữ sang `Chờ đăng`). Phiếu ảnh/video có trạng thái riêng —
hoàn thành phần chữ **không** có nghĩa toàn bộ Content đã xong.

## Tình huống
1. **Calendar có chủ đề nhưng thiếu dữ liệu** → đọc lại Research liên quan; vẫn thiếu → hỏi bổ sung hoặc đưa Idea về `Cần kiểm chứng`. Không bịa.
2. **Người dùng muốn đổi Angle khi đang viết** → chỉnh nhỏ thì làm; ảnh hưởng mục tiêu/thông điệp chính → xác nhận trước khi cập nhật Calendar.
3. **Không hợp giọng thương hiệu** → đọc lại brand.md hoặc bài mẫu đã xác nhận, sửa theo phản hồi cụ thể, giữ thống nhất các phiên bản.
4. **Nhiều kênh nhưng thiếu nguồn lực** → ưu tiên bản gốc và phiên bản giá trị nhất; không nhân rộng chỉ để tăng số lượng.
5. **Nội dung có sẵn cần chuyển định dạng** → phân tích phần giữ, phần viết lại, tạo phiên bản mới. Không chạy lại Research/Strategy nếu mục tiêu đã rõ.

## Ranh giới
| Agent Content – Writing | Agent Ảnh / Video |
|---|---|
| Viết nội dung từng trang carousel | Thiết kế các trang |
| Viết lời thoại và kịch bản | Dựng video theo kịch bản |
| Gợi ý cảnh quay, tư liệu cần có | Dùng footage, cắt dựng, ghép cảnh |
| Viết chữ trên ảnh/video | Đặt và xử lý chữ trong file |
| Chọn nội dung cần chuyển thành phiên bản | Resize, chỉnh sửa file |
| Brief và cập nhật nội dung chữ | Trả file hoàn chỉnh, link, trạng thái |

## Báo cáo sau Writing
Content đã viết xong · phiên bản đã tạo cho từng kênh · bài/kịch bản đang chờ duyệt · Brief sẵn sàng giao sản xuất · tư liệu/thông tin còn thiếu ·
link nội dung và phiếu trên Google Sheets.
