---
name: write
description: >-
  Content Writing & Reformat — viết bài viết, caption, kịch bản video (lời thoại, cảnh quay, text màn hình, ghi chú dựng), nội dung từng trang carousel cho các Content đã lên lịch hoặc một yêu cầu viết riêng; biên tập, tự kiểm tra, tái định dạng theo kênh, tạo Brief cho Agent Ảnh và Agent Video, ghi vào phiếu viết ở tab 04 Production (trong ô hoặc Google Doc — hỏi người dùng trước) và trình Duyệt 03. Dùng khi người dùng gõ /content-agent:write, nói "viết bài CT-…", "viết content tuần này", "viết kịch bản TikTok về…", "viết caption", "sửa bài này", "đổi hook", "chuyển video này thành carousel", "tái định dạng", "nhân rộng bài này", "viết kịch bản YouTube dài", "viết kịch bản quảng cáo", "viết bài Threads", "bài này ổn chưa", "giữ thân chỉ sửa Hook", "YouTube thành 3 TikTok và carousel". Chọn hướng dẫn riêng theo nền tảng × mục tiêu × Format, quản lý phiên bản.
argument-hint: "[CT-ID | tuan-NN | yêu cầu viết]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Writing & Reformat → DUYỆT 03

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `trang-thai.md`, `viet-bai.md`,
`kien-thuc/trien-khai-noi-dung.md` (Idea → Hook → Message → CTA, bố cục ảnh, kịch bản 5 bước, gộp phễu Hook–Story–Value–CTA); vai trò bài theo
giai đoạn & tuyến Content: `pheu.md` mục 1, 6 (đọc `Tuyến Content`, `Giai đoạn phễu` của bài để chọn mở bài và CTA hợp)
(làm đúng 7 bước), `kenh-format.md`, `content-package.md`, và thư viện `viet/` theo loại viết. Có `brand.md` thật thì đọc. Luôn nói tiếng Việt.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

Bản viết nằm ở **phiếu viết** trong `04 Production` (Loại nhiệm vụ `Writing` cho bài gốc, `Reformat` cho phiên bản CT-…-FB), mỗi Content một phiếu.
Cột: `Hook / Caption / Kịch bản` (toàn bộ chữ), `Link bản viết / kịch bản` (Google Doc nếu dài), `Brief ảnh / video`, `Link tư liệu / Brand Kit`, `Kích thước / tỷ lệ`.

## Chọn hướng viết trước (`${CLAUDE_PLUGIN_ROOT}/references/viet/chon-huong-viet.md`)
Mỗi Content: `sheet huong-dan-viet CT-…` → loại viết (nền tảng × mục tiêu × Format) + **tài liệu phải đọc** + thông tin còn thiếu + điều cần xác nhận
(Offer/giá cho bài chuyển đổi, quảng cáo). Đọc đúng tài liệu đó (`viet/tiktok.md` §A/B/C/D, `youtube-shorts.md`, `youtube-dai.md`, `quang-cao.md`, `facebook.md`,
`threads.md`, `email-zalo.md`, `brief-anh.md`, `brief-video.md`, `chuyen-the.md`). Nhận diện sai ý người dùng → `sheet update CT-… "Loại viết=<loại>"`.
Viết theo **nhãn phần** (`HOOK:`, `[Cảnh 1]`, `[Trang 1]`, `[Chương 1]`, `CAPTION:`, `CTA:`…) — để sửa từng phần và so phiên bản.

| Tình huống | Làm |
|---|---|
| WR01 Viết theo lịch | Mỗi CT một phiếu, không gộp. `huong-dan-viet` từng bài (TikTok tiếp cận ≠ chuyên môn ≠ chuyển đổi) |
| WR02 Idea / tài liệu → bài | Ý chính, mục tiêu, người xem → kiểm chứng → đề xuất Angle nếu chưa rõ → `sheet request` → viết |
| WR03 Cấu trúc tham khảo → kịch bản mới | Đọc cấu trúc + phạm vi quan sát; viết ví dụ, bằng chứng, lời riêng; Ghi chú "Học từ RS-…" |
| WR04 Sản phẩm / Offer → chuyển đổi | Chỉ thông tin đã xác nhận; rào cản mua → cách thuyết phục → CTA |
| WR05 Đánh giá & cải thiện | `sheet kiem-ban` + `viet/bien-tap.md` §WR05 — vấn đề lớn trước, không mặc định viết lại cả bài |
| WR06 Sửa theo phản hồi | `viet/bien-tap.md` §WR06: `sheet sua-phan` (chỉ phần có nhãn) → `sheet so-sanh` → Duyệt 03 lại nếu đã duyệt |
| WR07 Một bài → nhiều nền tảng | `viet/chuyen-the.md`: phiên bản CT-…-XX (Duyệt 02 nếu chưa có), viết lại Hook/cấu trúc/độ dài/CTA, Brief riêng |
| WR08 Bản đã duyệt → Brief sản xuất | `sheet phien-ban` (bản đã duyệt) → Brief đúng loại → skill **produce** |

## Xác định chế độ (`viet-bai.md` — bảng Chế độ)
- **Theo lịch:** `sheet get Calendar "Trạng thái Content=Đã lên lịch|Cần sửa chữ" --json`. Bài chưa qua Duyệt 02 → không viết.
- **Bài riêng / biên tập nội dung ngoài lịch / tái định dạng nội dung có sẵn:** kiểm thông tin còn thiếu cho đúng bài đó (không đòi Strategy/Calendar), rồi
  `sheet request --json '{"Chủ đề (Topic)":…,"Kênh chính":…,"Format gốc":…,"Mục tiêu Content":…,"CTA":…}' --xac-nhan "<yêu cầu của người dùng>"`.
- **Nhân rộng:** thêm phiên bản qua skill calendar (Duyệt 02), rồi viết.
- **Từ Content tham khảo / nghiên cứu kênh** (skill content-reference hoặc research chế độ kênh TikTok gọi sang): đọc `phan-tich.md` / dòng RS tham khảo, hướng đã chọn,
  cấu trúc kịch bản đã chọn. Học kỹ thuật (cách mở, trình tự, nhịp) — **không** dùng lại lời thoại, câu chuyện, ví dụ, hình ảnh đặc trưng của mẫu.
  Ghi `Ghi chú` phiếu viết: "Học từ RS-… (kỹ thuật …). Khác mẫu: …".
- **Sửa bài đã duyệt chữ:** `sheet move CT-… "Cần sửa chữ" --note "lý do"` (phiếu ảnh/video đang làm sẽ Tạm dừng) rồi viết lại.

## Chế độ theo nguồn (đọc `${CLAUDE_PLUGIN_ROOT}/references/dieu-phoi.md`)
Trước khi viết mới: `sheet tim-lien-quan <chủ đề> --tat-ca-ky` — có bài cùng chủ đề đã viết/duyệt, kịch bản cũ, kết quả đăng → dùng lại, tránh trùng.
- **Video dài → bộ Content đa kênh (UC06):** `${CLAUDE_PLUGIN_ROOT}/bin/video phan-tich <file> --dai --out <workspace>/nhap/nguon` (hoặc đọc transcript người dùng gửi;
  link YouTube → nhờ người dùng mở "Hiện bản chép lời" trong Chrome hoặc gửi file/transcript). Lưu nguồn: `sheet brief-nhanh` + 1 dòng Research (Nhóm kho Content tham khảo,
  Nhánh Content nội bộ đã đăng nếu là của thương hiệu). Chọn **đoạn đứng độc lập được** (có vấn đề, ý chính, ví dụ, kết) — không cắt ngẫu nhiên; mỗi đoạn:
  mốc bắt đầu–kết thúc, ý chính, vì sao đáng làm, hợp kênh/format nào. Trình danh sách đoạn → người dùng chọn → mỗi bài `sheet request` → viết với Hook, thông điệp, kết riêng.
  Brief Agent Video ghi rõ: file nguồn + **timestamp** từng đoạn footage dùng.
- **Ý tưởng thô → Content hoàn chỉnh (UC07):** ghi âm → `bin/video phan-tich <file.m4a>` lấy lời; ghi chú/vài dòng → đọc thẳng. Xác định ý chính & điều người dùng muốn
  truyền tải; đọc brand.md; hỏi gộp thông tin **thật sự thiếu**; khẳng định cần kiểm chứng → research có chọn lọc. **Giữ giọng và trải nghiệm của chính người dùng** —
  không biến thành bài lý thuyết, văn máy. 1–2 Angle/Hook → viết → QA → Duyệt 03.
- **Content chuyển đổi từ Inbox/CSKH (UC08):** từ rào cản đã nhóm (research Customer Voice) → bài FAQ, so sánh, giải thích sản phẩm, bằng chứng, xử lý phản đối;
  chỉ dùng giá, ưu đãi, testimonial, cam kết **người dùng đã cung cấp**.
- **Phát triển / cải thiện từ kết quả (UC04, UC05):** nhận hướng từ skill track; bài mới đặt `Parent Content ID` = bài gốc nếu là phiên bản cùng nội dung, hoặc ghi
  "Phát triển từ CT-…" ở Ghi chú nếu là bài mới; bản thử nghiệm ghi rõ **giả thuyết đang kiểm** (vd "đổi Hook dạng câu hỏi → kỳ vọng tăng giữ chân 3s").

## Hỏi nơi lưu bản viết (trước mỗi đợt viết)
Nếu `sheet info` có `"luu_ban_viet": "o"` hoặc `"doc"` thì làm theo, không hỏi. Còn lại hỏi một câu cho cả đợt:
"Bản viết lưu thẳng trong ô của Sheets, hay tạo Google Doc riêng cho từng bài (hợp bài dài, dễ góp ý)?" **Chờ trả lời.**
- Trong ô → ghi toàn bộ chữ vào `Hook / Caption / Kịch bản`.
- Google Doc → viết ra `nhap/<CT>.md`, `sheet doc TASK-… --file nhap/<CT>.md` (tự ghi link vào phiếu), và vẫn ghi Hook + caption ngắn vào ô để xem nhanh.

## Viết (mỗi Content)
1. Tạo phiếu (nếu chưa có): `sheet add Production --json '{"Content ID":"CT-2611-001"}'` → TASK-…; `sheet move CT-2611-001 "Đang viết"`.
   Đọc: `sheet show CT-2611-001`, `sheet trace CT-2611-001`, dòng Research liên quan (câu nói nguyên văn của khách), Content tham khảo (chỉ học cách làm), brand.md.
2. Kiểm yêu cầu (Bước 1) → bố cục (Bước 2) → viết gốc (Bước 3) → `sheet update TASK-… --json '{"Hook / Caption / Kịch bản":"…"}'`.
3. Biên tập & tự kiểm tra 3 nhóm (Bước 4) → ghi tóm tắt tự kiểm vào `Ghi chú` của phiếu.
4. Phiên bản (Bước 5): mỗi CT-…-XX → phiếu Reformat riêng, viết theo `kenh-format.md`.
5. Brief (Bước 6): `Brief ảnh / video` theo mẫu `content-package.md`, `Kích thước / tỷ lệ`, `Link tư liệu / Brand Kit`; tư liệu còn thiếu ghi rõ trong Brief.
Hơn 3 Content gốc → có thể giao subagent `content-agent:writer` (mỗi lượt một gốc kèm phiên bản, tối đa 3 song song): đường dẫn plugin
`${CLAUDE_PLUGIN_ROOT}`, workspace, CT ID, nơi lưu bản viết người dùng đã chọn.

## QA và DUYỆT 03
`sheet kiem-ban CT-…` (kiểm theo loại: cấu trúc, Brief, số liệu không nguồn, chép bài gốc / nguồn tham khảo, sáo rỗng) — hết "PHẢI SỬA" rồi mới gọi
`content-agent:content-qa` (đường dẫn plugin, workspace, danh sách CT). Lỗi "phải sửa" → sửa (tối đa 2 vòng). Bài sửa lại: kèm `sheet so-sanh CT-…` khi trình. Đạt → `sheet move CT-… "Chờ duyệt chữ"`.
Trình từng Content gốc kèm phiên bản: Hook · thông điệp · bài/kịch bản (rút gọn nếu dài, kèm link Doc) · nội dung từng trang · caption · CTA · Brief tóm tắt ·
tư liệu còn thiếu · ghi chú QA. Hỏi "Duyệt chữ & Brief của …? Có thể duyệt từng bài." **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve CT-2611-001,CT-2611-001-FB --gate 03 --decision duyet --xac-nhan "<lời người dùng>"`.
- Sửa → `--decision sua --note "<phản hồi>"` (lưu bản bị yêu cầu sửa, mở V mới) → `sheet move CT-… "Đang viết"` → `sheet sua-phan` đúng phần đó → `"Chờ duyệt chữ"` → trình lại phần đã đổi (`sheet so-sanh`).
- Người dùng cũng có thể tự chọn "Đã duyệt" ở cột Trạng thái duyệt chữ trong Sheets → `sheet sync` áp dụng.
- Bài **chỉ chữ** đã duyệt → hỏi "đăng được luôn chứ?" → đồng ý: `sheet approve CT-… --gate 04 --decision duyet --xac-nhan "…"` (Chờ đăng).
Bài cần ảnh/video → gợi ý `/content-agent:produce`.

## Báo cáo
Theo cuối `viet-bai.md`. Writing không tự đăng, không thiết kế, không dựng video.
