# Content Reference — Phân tích & phát triển nội dung từ mẫu tham khảo

Marketer gửi một video / bài / link / transcript họ thấy hay → Agent phân tích **cách triển khai**, đối chiếu thương hiệu, research bổ sung **đúng chỗ thiếu**,
rồi phát triển thành nội dung mới của thương hiệu. Học cách làm, **không** chép lời, câu chuyện, hình ảnh đặc trưng hay kết cấu sáng tạo một cách máy móc.

## 0. Chế độ — tự nhận ra từ lời người dùng (không bắt nhớ lệnh)
| Người dùng nói | Chế độ | Dừng ở đâu |
|---|---|---|
| "Phân tích video này", "video này hay ở đâu", "bóc cấu trúc giúp tôi" | **A — Chỉ phân tích** | Báo cáo + lưu Content tham khảo. Không viết. |
| "Làm cho thương hiệu tôi", "học cách mở đầu nhưng viết cho brand tôi", "viết kịch bản mới từ video này", "chuyển video này thành carousel" | **B — Phân tích → (Research) → Viết** | Chọn hướng → viết → QA → **Duyệt 03** |
| "Tạo 5 Idea từ video này", "phát triển thành series", "nhiều format từ video này" | **C — Phân tích → nhiều Idea** | Lưu Idea (Idea đề xuất) → người dùng chọn (gate KHO). Vào lịch chỉ khi họ yêu cầu + Duyệt 02. |
Không rõ → hỏi đúng một câu: "Bạn muốn mình chỉ phân tích, hay phát triển thành nội dung mới cho thương hiệu (viết luôn / ra nhiều Idea)?"
"Research thêm về chủ đề trong video" = chế độ B/C có bước research (mục 3), dừng sau research nếu người dùng chỉ yêu cầu vậy.

## 1. Tiếp nhận & đọc nội dung
| Đầu vào | Cách đọc |
|---|---|
| File video (MP4/MOV…) | `video phan-tich <file> --out nhap/tham-khao` → đọc `ban-ghi.md`, xem `luoi_*.jpg` (9 khung/ảnh) và khung lẻ cần soi kỹ (`khung/k_###.jpg`). |
| Nhiều file | Truyền tất cả vào một lệnh; phân tích từng video, rồi so sánh điểm chung. |
| Link TikTok/YouTube/Facebook/Instagram | Claude in Chrome: đọc caption, chữ hiển thị, chỉ số **đang hiển thị**, bình luận nổi bật; chụp màn hình ở đoạn mở đầu. **Không nghe được tiếng qua trình duyệt** → lời thoại = "chưa đọc" trừ khi trang có phụ đề/transcript hiển thị. Muốn phân tích đủ → xin người dùng file video (tự lưu từ app) hoặc transcript. Không tự tải video. |
| Transcript / kịch bản / bài viết | Đọc trực tiếp; phần hình ảnh = "chưa đọc" (hỏi mô tả nếu cần). |
| Lời người dùng "tôi thích cách mở đầu…" | Ghi lại là **trọng tâm phân tích**. |
Trước khi phân tích sâu: **kiểm trùng** `sheet tim-nguon "<link>"` hoặc `sheet tim-nguon --file <video>` (`--tat-ca-ky` để xem tháng trước).
Đã có → đọc dòng cũ (`sheet show RS-…`), chỉ bổ sung phần mới (`sheet update`), không tạo dòng trùng.

**Trung thực về dữ liệu:** `ban-ghi.md` có mục "CHƯA đọc được" và "Lưu ý" — chép nguyên các giới hạn đó vào báo cáo. Không mô tả khung hình chưa xem, không bịa lời thoại
khi trạng thái lời thoại ≠ ok. Lời thoại máy chép có thể sai chính tả — không trích dài. Lời Creator nói **không phải sự thật đã kiểm chứng**.
Video quá dài → mặc định 10 phút đầu (ghi rõ); hỏi người dùng nếu cần đọc hết (`--ca-video`).
Thiếu công cụ (`video kiem-tra`): không có FFmpeg / bộ chép lời → nói rõ phần không đọc được, đề nghị cài plugin video-edit ("cài đặt video agent")
hoặc gửi transcript. Model chép lời chưa tải → **hỏi trước** khi tải (1,5–3GB), rồi `--cho-tai-model`.

## 2. Phân tích (giải thích VÌ SAO, không chỉ tóm tắt)
- **A. Topic & Angle** — nói về vấn đề gì, tiếp cận theo góc nào, đánh vào nhu cầu / mâu thuẫn / tò mò / động cơ nào.
- **B. Hook** (3–5 giây đầu) — đến từ lời thoại, hình hay chữ trên màn hình? Cơ chế: câu hỏi, đối lập, kết quả trước, tình huống, lời hứa…
- **C. Cấu trúc** — chia theo mốc thời gian: mở → phát triển → kết; trình tự hé lộ thông tin; ví dụ / bằng chứng / demo / câu chuyện.
- **D. Thiết kế giữ chân** — điểm đổi hình/góc/nhịp (dùng số đo nhịp cắt của `video`), câu hỏi treo, trì hoãn câu trả lời, chuyển ý.
  Đây là phân tích **thiết kế**; không kết luận retention thật khi không có số liệu.
- **E. Visual & Format** — Talking head / POV / demo / review / storytelling…; chữ trên màn hình, bố cục, phụ đề, nhịp dựng.
- **F. CTA & mục tiêu** — muốn người xem hiểu / cảm / làm gì; CTA trực tiếp hay gián tiếp; vai trò Biết / Cân nhắc / Chuyển đổi.

**Bản phân tích Content tham khảo** (ghi `nhap/tham-khao/<tên>/phan-tich.md`, trình người dùng bản gọn):
1. Thông tin video & nguồn (link/file, nền tảng, thời lượng, tỷ lệ, chỉ số công khai **đã thấy**, ngày phân tích)
2. Topic · Angle · Hook · Format
3. Cấu trúc theo đoạn thời gian (bảng: mốc · lời/hình/chữ · chức năng của đoạn)
4. Cách dùng hình ảnh, lời thoại, chữ, CTA
5. Kỹ thuật đáng học (mỗi cái: là gì · vì sao hiệu quả về mặt thiết kế · áp dụng khi nào)
6. Không nên sao chép (lời thoại đặc trưng, câu chuyện riêng, hình ảnh/nhân vật nhận diện, tuyên bố chưa kiểm chứng)
7. Chưa đủ dữ liệu để kết luận

## 3. Đối chiếu thương hiệu
Đọc: `business.md`, `brand.md`, `sheet strategy show` (nếu có), `sheet get Research --json` (Insight, Content tham khảo, Idea liên quan), Performance gần đây.
Không có Strategy / Calendar **vẫn làm tiếp** — dùng business/brand và ghi rõ giả định.
Trả lời: chủ đề có liên quan khách mục tiêu? hợp sản phẩm/dịch vụ? hợp định vị & giọng? nên học **Hook / Angle / cấu trúc / Format** nào?
cần thay đổi gì để thành nội dung riêng? đủ tư liệu & khả năng sản xuất?
Ba cột kết luận: **Có thể học** (cách mở, cấu trúc, dẫn dắt, kỹ thuật) · **Cần thay đổi** (góc nhìn, ví dụ, bằng chứng, lời thoại, thông điệp, CTA) ·
**Không nên áp dụng** (sai định vị, không hợp khách, thiếu bằng chứng). Không tự sửa Strategy vì một video hay — nếu thấy cần, đề xuất và chờ người dùng.

## 4. Research bổ sung có chọn lọc
Trước hết liệt kê **câu hỏi còn thiếu** để phát triển nội dung mới (vd: "khách của brand có thật sự gặp vấn đề X?", "khẳng định Y trong video có đúng?").
Mỗi câu → đọc 01 Research trước (`sheet get Research "Vấn đề / nhu cầu~<từ khoá>" --json`) → chỉ tìm nguồn mới khi kho chưa trả lời được,
và chỉ đúng nguồn hợp câu hỏi (theo `research/nhanh-1-…`, `nhanh-2-…`; không quét mọi nền tảng). Cần Chrome → subagent research như skill research.
Ghi phát hiện (nguồn, ngày, quan sát, nhận định, độ tin cậy) vào đúng nhóm kho. Chế độ A hoặc "chỉ đổi định dạng" → không mở rộng research.

## 5. Phát triển hướng & Idea
2–3 hướng **khác nhau thật** (không phải 3 cách diễn đạt một ý). Mỗi hướng: Topic · Angle · Insight/vấn đề liên quan (RS-…) · Hook đề xuất · Thông điệp ·
Format · lý do nên làm · bằng chứng & điểm cần kiểm chứng · học kỹ thuật nào từ mẫu (và **khác mẫu ở đâu**).
Người dùng chọn hướng trước khi viết (trừ khi đã chỉ định rõ). Chế độ C: ghi mỗi Idea một dòng `Cơ hội & Idea` (Idea đề xuất), có thể kèm chuỗi/series,
nhiều format; `Reference ID liên quan` = dòng Content tham khảo của video.

## 6. Viết & duyệt — dùng lại quy trình hiện có
Viết = skill **write** (`viet-bai.md`, `content-package.md`), không viết theo đường riêng:
- Bài độc lập: `sheet request` (lời người dùng là xác nhận) → phiếu viết → `content-qa` → **Duyệt 03**. Bài muốn đưa vào kế hoạch → skill calendar → **Duyệt 02**.
- Video: Hook · lời thoại hoàn chỉnh · cảnh/đoạn · cảnh quay/minh hoạ · text trên màn hình · footage/tư liệu cần chuẩn bị · ghi chú dựng · payoff · CTA · caption · Brief Agent Video.
- Carousel: nội dung từng trang · gợi ý minh hoạ · caption · Brief Agent Ảnh. Bài viết: nội dung hoàn chỉnh theo kênh.
- Ghi chú phiếu viết: "Học từ RS-… (kỹ thuật: …). Khác mẫu: …". `content-qa` đối chiếu bản ghi video để bắt câu trùng/gần trùng.
- Không giao Agent Ảnh/Video, không đăng khi chưa Duyệt 03 / 04 (lệnh `sheet` chặn).

## 7. Lưu vào Google Sheets (file kỳ đang kết nối — không tạo file / tab mới)
**00 Research Brief** — `sheet brief-nhanh` (Mục tiêu: "Phân tích Content tham khảo: <tên> — <trọng tâm người dùng>"; Nhánh 2: nguồn; Nhánh 1: các câu hỏi research
bổ sung nếu có; `--xac-nhan` = lời yêu cầu của người dùng).
**01 Research — dòng Content tham khảo của video:**
| Cột | Ghi |
|---|---|
| Nhóm kho / Nhánh nghiên cứu | Content tham khảo / Content đối thủ / Creator (kênh của chính brand → Content nội bộ đã đăng) |
| Nguồn / nền tảng | "@kênh · TikTok" hoặc "File người dùng gửi" |
| Ngày thu thập | ngày phân tích |
| Link nguồn | link gốc nếu có; không có → link file Drive (`sheet upload`) |
| Quan sát / trích dẫn gốc | cấu trúc theo mốc thời gian (tóm tắt, trích ngắn) |
| Chỉ số công khai | chỉ số **thấy được**, kèm ngày xem; không có → để trống |
| Topic / Hook / Angle / Format | "Chủ đề: … · Hook: … · Angle: … · Format: …" |
| Insight / giả thuyết | kỹ thuật đáng học + vì sao (nhận định của AI) |
| Mức kết luận / Độ tin cậy | Quan sát / theo mức đọc được (thiếu lời thoại → Thấp/Trung bình) |
| Insight ID / Reference ID liên quan | dòng Insight liên quan / dòng research bổ sung |
| Ghi chú / giới hạn | `Phân tích tham khảo · Mã tệp: sha256:… · File: <link Drive> · Bản phân tích: nhap/tham-khao/<tên>/phan-tich.md · Không nên sao chép: … · Chưa đọc được: …` |
Research bổ sung → đúng nhóm kho. Idea → `Cơ hội & Idea`. **02 Strategy**: chỉ đọc. **03 Calendar**: chỉ khi người dùng muốn đưa vào kế hoạch (hoặc `sheet request` cho bài lẻ).
**04 Production**: phiếu viết (Hook / Caption / Kịch bản, Link bản viết, Brief ảnh / video, tư liệu cần có trong Brief, Agent phụ trách, trạng thái duyệt chữ & sản xuất).
File video gốc: `sheet upload <file>` (≤30MB → thư mục Drive "06 Content tham khảo"); lớn hơn → nhờ người dùng tự kéo vào Drive và gửi link.

## 8. Tiếp tục ở phiên mới
Mọi thứ nằm trong Sheets + `nhap/tham-khao/<tên>/` (bản ghi, khung hình, phân tích). Phiên mới: `sheet get Research "Ghi chú / giới hạn~Phân tích tham khảo" --json`
→ đọc `Bản phân tích` → tiếp từ bước đang dở (hướng đã chọn? phiếu viết đang ở đâu? `sheet status`).
