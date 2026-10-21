# Xử lý dữ liệu sau khi quét → ba kho

Research không kết thúc khi đã mở đủ website. Quan trọng nhất là biến thông tin thu thập thành kết luận dùng được cho Content.

## Bước 1 — Ghi dữ liệu có thể truy xuất (`Du_lieu_goc`)
Mỗi quan sát: nguồn/nền tảng, URL, ngày thu thập · bài/video/bình luận hoặc ID nguồn · nội dung gốc hoặc trích dẫn quan trọng ·
chỉ số thực tế quan sát được · phạm vi và số mẫu đã xem · trạng thái truy cập và dữ liệu còn thiếu.
Ghi theo lô: viết `<workspace>/nhap/raw-<nhánh>-<ngày>.json` rồi `sheet add Du_lieu_goc --file …` (trả RAW ID đúng thứ tự). Ngày `YYYY-MM-DD`.

## Bước 2 — Làm sạch và chống trùng
- Đọc kho trước:
  `sheet get Insight --json --cols "ID,Trạng thái,Vấn đề / nhu cầu,Mức độ lặp lại,Bằng chứng"`,
  `sheet get Content_tham_khao --json --cols "ID,URL,Thương hiệu / Creator,Chủ đề,Loại bản ghi"`,
  `sheet get Idea --json --cols "ID,Trạng thái,Cơ hội Content,Idea"`.
- Gộp phát hiện trùng; **cập nhật bằng chứng mới** (`sheet update INS-xxx …`) thay vì tạo dòng giống nhau. Cùng URL đã có → không thêm.
- **Giữ riêng dữ liệu quan sát và nhận định của AI** — cột `Dữ liệu quan sát` vs `Nhận định của AI`.
  Ví dụ quan sát: "7 trong 30 bình luận đã đọc hỏi về size". Nhận định: "Khách lo đồ second hand không đúng size" → giả thuyết cần đối chiếu.

## Bước 3 — Tìm mẫu lặp
Nhóm dữ liệu cùng phản ánh một nhu cầu/vấn đề. Bốn mức (`Mức xử lý`):
**Dữ liệu gốc → Mẫu lặp → Giả thuyết → Kết luận có căn cứ.**
Vấn đề xuất hiện ở nhiều người hoặc nhiều nguồn độc lập đáng chú ý hơn một bình luận đơn lẻ.

## Bước 4 — Đối chiếu giữa hai nhánh (quan trọng nhất)
So sánh:
- Khách **đang tìm gì** (tìm kiếm) với điều họ **thực sự nói** (review, bình luận).
- Vấn đề khách quan tâm với **chủ đề đối thủ đang triển khai**.
- Điều khách **lo ngại** với **thông điệp và Offer** đối thủ đang dùng.
- Chủ đề **đang có nhu cầu** với **khoảng trống Content** tìm thấy.
Ghi kết quả vào `Insight` → cột `Đối chiếu Nhánh 2` (REF liên quan) và `Content_tham_khao` → `Insight liên quan`.
Ví dụ: tìm kiếm có câu hỏi phối đồ second hand + bình luận lo khó chọn đồ hợp dáng + đối thủ chủ yếu giới thiệu sản phẩm, ít hướng dẫn theo dáng
→ **cơ hội cần đánh giá**: hướng dẫn chọn đồ second hand theo dáng người và ngân sách. Chưa phải kết luận chủ đề sẽ ra đơn.

## Bước 5 — Đánh giá độ tin cậy
| Mức | Điều kiện |
|---|---|
| **Cao** | Nhiều bằng chứng phù hợp từ các nguồn hoặc nhóm dữ liệu độc lập |
| **Trung bình** | Bằng chứng rõ nhưng chủ yếu từ một nguồn hoặc mẫu hạn chế |
| **Thấp** | Tín hiệu đơn lẻ, chưa đủ căn cứ, cần kiểm chứng |
Không nâng độ tin cậy chỉ vì một bài nhiều view hoặc một quảng cáo chạy lâu.

## Bước 6 — Phát triển Cơ hội & Idea
Theo `../loc-idea.md`. Chỉ ưu tiên ý tưởng có lý do rõ; thiếu dữ liệu → `Cần kiểm chứng`.

## Trường của ba kho
**01. Kho Insight** (`Insight`): ID · Nhóm khách hàng · Vấn đề / nhu cầu · Hoàn cảnh · Mong muốn · Rào cản · (Động lực, Ý định, Thời điểm,
Tín hiệu quan tâm) · Insight / giả thuyết · Câu nói nguyên văn · Bằng chứng (RAW) · Mức độ lặp lại · Độ tin cậy ·
Trạng thái **Mới / Cần kiểm chứng / Đã tổng hợp**.
**02. Thư viện Content tham khảo** (`Content_tham_khao`): ID · Thương hiệu / Creator · Nền tảng / URL · Ngày đăng / ngày quét · Chủ đề ·
Hook / Angle · Format · Key Message / CTA · Chỉ số công khai (chỉ số thực sự có) · Nhận xét cách làm · Nhóm tham khảo **Organic / Ads / Offer** ·
Insight liên quan.
**03. Kho Cơ hội & Idea** (`Idea`): xem `../loc-idea.md`.

## Trạng thái
- Insight: `Mới` → `Đã tổng hợp` (đủ căn cứ) · `Cần kiểm chứng` (thiếu căn cứ, mâu thuẫn). Không cần người dùng duyệt từng Insight.
- Thư viện: `Mới` → `Đã tổng hợp` · `Cần kiểm chứng`.
- Idea: `Mới` / `Cần kiểm chứng` → người dùng chọn **Ưu tiên** hoặc **Chưa chọn** (gate KHO) → **Đã chọn** khi vào Calendar đã duyệt.
- Chạy định kỳ: không ghi đè kết quả đã có; dữ liệu mới mâu thuẫn → `Cần kiểm chứng`.

## Báo cáo cuối mỗi lần Research (kèm link Google Sheets)
| Nội dung | Thể hiện |
|---|---|
| Phạm vi đã quét | Nguồn, đối thủ, khoảng thời gian, số bài / review / truy vấn đã xem |
| Dữ liệu được cập nhật | Số bản ghi mới, số bản ghi bổ sung hoặc gộp |
| Phát hiện đáng chú ý | Nhu cầu, mẫu Content hoặc thay đổi nổi bật (kèm ID) |
| Cơ hội Content | Idea đáng cân nhắc và lý do |
| Chưa đủ căn cứ | Điều cần kiểm chứng, nguồn thiếu hoặc bị chặn |
| Việc cần người dùng quyết định | Chọn Idea, bổ sung dữ liệu, mở rộng phạm vi |
Báo cáo là bản tóm tắt để quyết định — **dữ liệu chi tiết và bằng chứng nằm trong Google Sheets**.
Subagent trả về bản rút gọn của báo cáo này cho phần mình (kèm RAW/INS/REF ID và nguồn không truy cập được).
