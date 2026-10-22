# Chọn hướng viết — bộ điều phối Writing

Writing **không** dùng một công thức cho mọi bài. Trước khi viết, trả lời 5 câu rồi mở **đúng một** hướng dẫn chuyên biệt.
`sheet huong-dan-viet <CT>` tự nhận diện loại viết và liệt kê tài liệu cần đọc. Nếu thấy nhận diện chưa đúng ý người dùng, ghi
`"Loại viết": "<loại>"` vào bài (`sheet update CT-… --json '{"Loại viết":"Facebook – Kể chuyện"}'`) rồi chạy lại.

## 5 câu trước khi viết
| Câu hỏi | Lấy từ đâu | Ví dụ |
|---|---|---|
| 1. **Mục tiêu** — tiếp cận, xây chuyên môn, tạo tin tưởng, thu Lead hay chuyển đổi? | `Mục tiêu Content`, `Giai đoạn phễu`, Campaign | "Inbox đặt combo" → chuyển đổi |
| 2. **Người xem** — nhóm khách nào, đang gặp vấn đề gì, đã biết tới đâu? | `Nhóm khách`, Insight nối với Idea, `brand.md` | "Sinh viên nữ, ngại mua online vì sợ sai size" |
| 3. **Nền tảng** — TikTok, YouTube, Facebook, Threads, quảng cáo, Email/Zalo? | `Kênh chính` | |
| 4. **Format** — video ngắn, video dài, bài chữ, ảnh đơn, carousel? | `Format gốc` | |
| 5. **Cách triển khai** — kể chuyện, hướng dẫn, phân tích, phản biện, so sánh, chứng minh, bán hàng? | `Angle`, `Hook đề xuất`, chất liệu đang có | "So sánh mua lẻ vs combo" |
Bài trong Calendar: dùng thẳng các cột, **không hỏi lại**. Yêu cầu độc lập: đọc Brief + `brand.md` + `business.md`, chỉ hỏi phần thật sự thiếu, gộp
vào một câu ("Bài này để kéo người mới hay để chốt đơn? Có ưu đãi đang chạy không?").

## Bảng loại viết → hướng dẫn
| Loại viết | Khi nào | Đọc |
|---|---|---|
| TikTok – Tiếp cận | Video ngắn, giai đoạn Biết | `tiktok.md` §A |
| TikTok – Chuyên môn | Video ngắn, Cân nhắc / xây kênh chuyên gia | `tiktok.md` §B |
| TikTok – Chuyển đổi | Video ngắn, Chuyển đổi, có sản phẩm/Offer | `tiktok.md` §C |
| (thêm) TikTok – Chuỗi | Bài nằm trong một chuỗi (`Chuỗi / Series`) | `tiktok.md` §D **cộng** mục theo mục tiêu |
| YouTube Shorts | YouTube + Video ngắn | `youtube-shorts.md` |
| YouTube dài | Video dài | `youtube-dai.md` |
| Ads – Meta / TikTok / YouTube | Mục tiêu có "quảng cáo / Ads / Paid" | `quang-cao.md` (bắt buộc kiểm Offer trước) |
| Facebook – Chuyên môn / Kể chuyện / Phân tích tình huống / Bán hàng | Facebook bài chữ | `facebook.md` mục tương ứng |
| Caption ảnh đơn · Caption carousel | Ảnh đơn · Carousel | `facebook.md` + `brief-anh.md` |
| Cộng đồng | Bài đăng group | `facebook.md` §Cộng đồng |
| Threads | Threads | `threads.md` |
| Email / Zalo · Bài blog | Email, Zalo OA · Website | `email-zalo.md` |
Có sản xuất ảnh/video → thêm `brief-anh.md` / `brief-video.md`. Là phiên bản của bài khác → thêm `chuyen-the.md`. Luôn kết bằng `qa-theo-loai.md`.

## Tám tình huống Writing (WR01–WR08)
| Mã | Người dùng nói | Làm |
|---|---|---|
| WR01 | "Lịch tuần tới đã duyệt, viết hết kịch bản" | `sheet get Calendar "Trạng thái Content=Đã lên lịch"` → **mỗi CT một phiếu viết** → `huong-dan-viet` từng bài → viết → `kiem-ban` → content-qa → Duyệt 03 |
| WR02 | "Viết từ ý tưởng / ghi chú / transcript này" | Ý chính + mục tiêu + người xem → kiểm chứng điều cần kiểm → đề xuất Angle nếu chưa rõ → `sheet request` → viết |
| WR03 | "Dùng cấu trúc video mẫu RS-… viết kịch bản mới" | Đọc cấu trúc, nguồn, phạm vi quan sát → cấu trúc có hợp chủ đề/người xem? → viết **ví dụ, bằng chứng, lời riêng** → Ghi chú "Học từ RS-…" (`kiem-ban` bắt câu chép nguyên văn) |
| WR04 | "Viết bài bán sản phẩm / Offer này" | Chỉ dùng thông tin sản phẩm, giá, Offer, bằng chứng **đã xác nhận** → rào cản mua → cách thuyết phục → CTA chuyển đổi |
| WR05 | "Bài này có ổn không? / sao bài này yếu?" | `sheet kiem-ban` + đọc theo 8 mục ở `bien-tap.md` → nêu 3 vấn đề ảnh hưởng lớn nhất trước → sửa phần cần sửa, **không viết lại toàn bộ** nếu không cần |
| WR06 | "Giữ thân, chỉ sửa Hook" | `bien-tap.md` §Sửa theo phản hồi → `sheet sua-phan` (chỉ phần có nhãn) → phiên bản mới → Duyệt 03 lại nếu bài đã duyệt |
| WR07 | "Chuyển bài này sang TikTok / carousel / Threads" | `chuyen-the.md` → mỗi nền tảng một phiên bản (CT-…-XX), viết lại Hook, cấu trúc, độ dài, CTA → Brief riêng nếu Format đổi |
| WR08 | "Giao sản xuất bài đã duyệt" | Đọc **bản đã duyệt** (`sheet phien-ban`) → Agent Ảnh hay Video → Brief đúng loại (`brief-anh.md` / `brief-video.md`) → skill produce |

## Nhãn phần (bắt buộc — để sửa từng phần và so phiên bản)
Viết mọi bản theo nhãn, mỗi nhãn đầu dòng: `HOOK:` `TIÊU ĐỀ:` `MÔ TẢ:` `BÀI VIẾT:` `CAPTION:` `PAYOFF:` `CTA:` `OFFER:` `BẰNG CHỨNG:` `THUMBNAIL:`
và khối có số: `[Cảnh 1]` `[Trang 1]` `[Chương 1]` `[Bản A]` `[Ý 1]`. Không nhãn → `sheet sua-phan` không biết phần nào được đổi.

## Tiếng Việt tự nhiên
Viết như người thật nói với khách: câu ngắn, động từ cụ thể, ví dụ có thật. Tránh: "trong thời đại ngày nay", "hãy cùng khám phá", "bí quyết vàng",
"không thể bỏ qua", "nâng tầm", "hành trình", chuỗi tính từ ("tuyệt vời, hoàn hảo, đẳng cấp"), mở bài vòng vo, kết bài tóm tắt lại điều vừa nói.
Giữ cách xưng hô, từ ngữ riêng trong `brand.md`; thuật ngữ chuyên môn của ngành giữ nguyên, không "dịch cho dễ hiểu" làm sai nghĩa.
