---
name: content-reference
description: >-
  Content Reference — phân tích một (hoặc vài) video / Reel / bài / link / transcript tham khảo mà người dùng thấy hay: đọc file video (lời thoại có mốc thời gian, khung hình, nhịp cắt), bóc Topic, Angle, Hook, cấu trúc, thiết kế giữ chân, visual, CTA; đối chiếu thương hiệu; research bổ sung đúng chỗ thiếu; đề xuất 2–3 hướng hoặc nhiều Idea; viết kịch bản/bài/carousel mới cho thương hiệu qua quy trình write và Duyệt 03. Lưu vào tab 01 Research (Content tham khảo, Idea) và 04 Production. Dùng khi người dùng gửi file video hoặc link và nói "phân tích video này", "video này hay, làm cho thương hiệu tôi", "học cách mở đầu video này nhưng viết cho brand tôi", "chuyển video này thành carousel", "tạo 5 Idea từ video tôi gửi", "research thêm về chủ đề trong video", hoặc /content-agent:content-reference.
argument-hint: "[file video | link | transcript] [yêu cầu]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/video:*), Read, Write
---

# Content Reference — từ mẫu tham khảo đến nội dung mới

**Lệnh** `sheet` = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`, `video` = `${CLAUDE_PLUGIN_ROOT}/bin/video` (Windows: `.cmd`).
Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/content-reference.md` (làm đúng các mục), `nguyen-tac.md`, `trang-thai.md`. Luôn nói tiếng Việt.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — pull trước khi đọc, push sau mỗi nhóm thay đổi và trước khi trình duyệt.
Đây là chức năng của Agent Content — dùng lại research / write / calendar / produce, không viết đường riêng. **Không** bắt người dùng chạy Research → Strategy → Calendar trước.

## 1. Hiểu yêu cầu
Chọn chế độ A / B / C theo bảng mục 0 của `content-reference.md`. Ghi lại điều người dùng thích ("cách mở đầu", "cách dẫn dắt") làm trọng tâm.
Chỉ hỏi khi thật sự không rõ, một câu. Đã nói rõ hướng / format đích (vd "chuyển thành carousel") → không hỏi lại.

## 2. Đọc nội dung
1. Workspace: `sheet info` (lỗi → skill setup). Đọc cái đã có: `sheet tim-lien-quan <chủ đề/kênh> --tat-ca-ky`. Kiểm trùng: `sheet tim-nguon "<link>"` / `sheet tim-nguon --file <video> --tat-ca-ky`.
   Đã có → dùng dòng cũ, chỉ bổ sung; phân tích lại ở thời điểm khác (số liệu mới) → `sheet add Research --lan-moi …` (phiên bản mới nối dòng cũ).
2. File video: `video kiem-tra` (lần đầu trong phiên) → `video phan-tich <file…> --out <workspace>/nhap/tham-khao`.
   Đọc `ban-ghi.md`; **xem** `luoi_*.jpg` và các khung cần soi (Read ảnh). Lỗi file / không tiếng / không có công cụ / model chưa tải → xử lý theo mục 1
   của `content-reference.md` (nói rõ, xin transcript, hỏi trước khi tải model). Link → Claude in Chrome (chỉ đọc). Transcript → đọc thẳng.
3. Viết **Bản phân tích** (mục 2) ra `nhap/tham-khao/<tên>/phan-tich.md`.

## 3. Lưu Content tham khảo
`sheet brief-nhanh --json '{"Mục tiêu đợt research":"Phân tích Content tham khảo: <tên> — <trọng tâm>","Nhánh 2 – Đối thủ, Creator × Keyword":"<nguồn>",
"Nhánh 1 – Kênh × Keyword (tiếng nói khách hàng)":"<câu hỏi research bổ sung nếu có>"}' --xac-nhan "<lời yêu cầu của người dùng>"` → RB-….
File gốc lên Drive nếu đã nối Sheets: `sheet upload <file>` (≤30MB; lớn hơn → nhờ người dùng tự tải, gửi link).
`sheet add Research --json '{…}'` theo bảng mục 7 (Nhóm kho Content tham khảo; Ghi chú có `Mã tệp:` để lần sau chống trùng).
**Chế độ A dừng ở đây:** trình bản phân tích gọn (kỹ thuật đáng học · không nên sao chép · chưa đủ dữ liệu) + RS ID. Không viết.

## 4. Đối chiếu thương hiệu & research có chọn lọc (B, C)
Mục 3–4 của `content-reference.md`. Không có Strategy → vẫn làm, ghi giả định. Research bổ sung chỉ cho câu hỏi còn thiếu — đọc kho trước;
cần nguồn mạng xã hội → giao `content-agent:research-insight` / `research-content` với phạm vi hẹp (Brief nhanh vừa tạo). Ghi kết quả vào đúng nhóm kho.
Người dùng chỉ yêu cầu research → báo cáo phát hiện rồi dừng.

## 5. Hướng / Idea
- **B:** trình 2–3 hướng (mục 5). **Dừng, chờ người dùng chọn** (trừ khi đã chỉ định). Đã chọn → mục 6.
- **C:** ghi Idea: `sheet add Research --file nhap/ideas.json` (Nhóm kho Cơ hội & Idea, Trạng thái Idea đề xuất, Reference ID liên quan = RS video).
  Trình theo `loc-idea.md` mục 3; người dùng chọn → `sheet approve RS-… --gate KHO …`. Muốn đưa vào lịch → skill **calendar** (Duyệt 02).
  Muốn viết luôn một Idea → mục 6.

## 6. Viết → QA → Duyệt 03 (gọi skill write)
Bài lẻ: `sheet request --json '{"Chủ đề (Topic)":…,"Angle":…,"Kênh chính":…,"Format gốc":…,"Idea / Research ID":"<RS idea nếu đã chọn ưu tiên>",
"Ghi chú":"Từ Content tham khảo RS-…"}' --xac-nhan "<yêu cầu của người dùng>"` → rồi chạy skill **write** cho CT đó (Skill tool `content-agent:write`, truyền CT ID,
hướng đã chọn, đường dẫn `phan-tich.md`, nhắc: học kỹ thuật, không chép lời/câu chuyện/hình đặc trưng). Skill write lo hỏi nơi lưu bản viết, `content-qa`, Duyệt 03.
Sau Duyệt 03 → skill **produce** nếu cần ảnh/video (Agent Ảnh/Video chỉ nhận việc sau duyệt).

## Báo cáo
Chế độ · nguồn đã đọc (phần nào chưa đọc được) · kỹ thuật đáng học · hướng/Idea · ID đã ghi (RB, RS, CT, TASK) · việc chờ người dùng.
