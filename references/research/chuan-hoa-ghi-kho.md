# Xử lý dữ liệu sau khi quét → tab 01 Research

Research không kết thúc khi đã mở đủ website. Quan trọng nhất là biến thông tin thu thập thành kết luận dùng được cho Content.
Cả ba kho nằm **chung tab 01 Research**, phân biệt bằng cột **Nhóm kho**: `Insight khách hàng` · `Content tham khảo` · `Cơ hội & Idea`.
Mọi dòng có `Brief ID` (Brief phải Đã chốt — lệnh tự chặn) và `Research ID` (RS-…, lệnh tự cấp).

## Bước 1 — Ghi dữ liệu có thể truy xuất (`Mức kết luận = Dữ liệu gốc`)
Mỗi quan sát một dòng: `Nhánh nghiên cứu` · `Nguồn / nền tảng` · `Link nguồn` · `Ngày thu thập` (YYYY-MM-DD) · `Quan sát / trích dẫn gốc` (nguyên văn) ·
`Chỉ số công khai` (chỉ số thực sự thấy) · `Số mẫu đã xem` · `Ghi chú / giới hạn` (phạm vi truy vấn, trạng thái truy cập, dữ liệu còn thiếu).
Ghi theo lô: `<workspace>/nhap/raw-<nhánh>-<ngày>.json` (mảng) → `sheet add Research --file …` (trả RS ID đúng thứ tự).

## Bước 2 — Làm sạch và chống trùng
- Đọc kho trước:
  `sheet get Research "Nhóm kho=Insight khách hàng" --json --cols "Research ID,Mức kết luận,Vấn đề / nhu cầu,Số lần lặp trong mẫu,Reference ID liên quan,Trạng thái Research"`,
  `sheet get Research "Nhóm kho=Content tham khảo" --json --cols "Research ID,Link nguồn,Nguồn / nền tảng,Topic / Hook / Angle / Format"`,
  `sheet get Research "Nhóm kho=Cơ hội & Idea" --json --cols "Research ID,Trạng thái Research,Vấn đề / nhu cầu,Cơ hội / Idea"`.
  Kỳ trước: thêm `--ky <YYMM>` (`sheet ky` để xem các kỳ).
- Gộp phát hiện trùng; **cập nhật bằng chứng mới** (`sheet update RS-… …`) thay vì tạo dòng giống nhau. Cùng Link nguồn đã có → không thêm.
- **Giữ riêng quan sát và nhận định của AI**: `Quan sát / trích dẫn gốc` = điều thấy được; `Insight / giả thuyết` = nhận định.
  Ví dụ quan sát: "7 trong 30 bình luận đã đọc hỏi về size". Nhận định: "Khách lo đồ second hand không đúng size" → giả thuyết cần đối chiếu.

## Bước 3 — Tìm mẫu lặp
Nhóm dữ liệu cùng phản ánh một nhu cầu/vấn đề thành một dòng tổng hợp, `Reference ID liên quan` = các RS dữ liệu gốc làm bằng chứng,
`Số lần lặp trong mẫu` = bao nhiêu lần / bao nhiêu mẫu. `Mức kết luận`:
**Dữ liệu gốc → Quan sát → Tín hiệu lặp lại → Giả thuyết → Insight đã kiểm chứng.**
Vấn đề xuất hiện ở nhiều người hoặc nhiều nguồn độc lập đáng chú ý hơn một bình luận đơn lẻ. Số mẫu ít → ghi là tín hiệu, chưa kết luận.

## Bước 4 — Đối chiếu giữa hai nhánh (quan trọng nhất)
So sánh:
- Khách **đang tìm gì** (tìm kiếm) với điều họ **thực sự nói** (review, bình luận).
- Vấn đề khách quan tâm với **chủ đề đối thủ đang triển khai**.
- Điều khách **lo ngại** với **thông điệp và Offer** đối thủ đang dùng.
- Chủ đề **đang có nhu cầu** với **khoảng trống Content** tìm thấy.
Ghi liên kết hai chiều: dòng Insight → `Reference ID liên quan` thêm RS Content tham khảo liên quan; dòng Content tham khảo → `Insight ID liên quan`.
Vùng khoảng trống ghi ở đầu `Ghi chú / giới hạn` của dòng Content tham khảo: **Đã bão hòa / Chưa được làm tốt / Đang bị bỏ trống**.
Ví dụ: tìm kiếm có câu hỏi phối đồ second hand + bình luận lo khó chọn đồ hợp dáng + đối thủ chủ yếu giới thiệu sản phẩm, ít hướng dẫn theo dáng
→ **cơ hội cần đánh giá**: hướng dẫn chọn đồ second hand theo dáng người và ngân sách. Chưa phải kết luận chủ đề sẽ ra đơn.

## Bước 5 — Đánh giá độ tin cậy (`Độ tin cậy`)
| Mức | Điều kiện |
|---|---|
| **Cao** | Nhiều bằng chứng phù hợp từ các nguồn hoặc nhóm dữ liệu độc lập |
| **Trung bình** | Bằng chứng rõ nhưng chủ yếu từ một nguồn hoặc mẫu hạn chế |
| **Thấp** | Tín hiệu đơn lẻ, chưa đủ căn cứ, cần kiểm chứng |
Không nâng độ tin cậy chỉ vì một bài nhiều view hoặc một quảng cáo chạy lâu.

## Bước 6 — Phát triển Cơ hội & Idea
Theo `../loc-idea.md`. Dòng `Nhóm kho = Cơ hội & Idea`, `Trạng thái Research = Idea đề xuất`. Chỉ ưu tiên ý tưởng có lý do rõ; thiếu dữ liệu → `Cần kiểm chứng`.

## Cột dùng theo nhóm kho
| Nhóm kho | Cột chính |
|---|---|
| Insight khách hàng | Nhánh nghiên cứu (Nhu cầu tìm kiếm / Tiếng nói khách hàng) · Nhóm khách · Quan sát / trích dẫn gốc · Vấn đề / nhu cầu · Insight / giả thuyết · Mức kết luận · Số lần lặp trong mẫu · Reference ID liên quan · Độ tin cậy |
| Content tham khảo | Nhánh nghiên cứu (Content đối thủ / Creator / Quảng cáo & Offer) · Nguồn / nền tảng (thương hiệu · kênh) · Link nguồn · Chỉ số công khai · Topic / Hook / Angle / Format · Quan sát (mô tả cách làm, không chép chữ) · Insight ID liên quan · Ghi chú (vùng khoảng trống, Offer) |
| Cơ hội & Idea | Vấn đề / nhu cầu (cơ hội) · Cơ hội / Idea · Topic / Hook / Angle / Format (Angle, Hook, Format, kênh, vai trò phễu) · Insight ID liên quan · Reference ID liên quan · Độ tin cậy · Mức ưu tiên · Ghi chú (chấm 4 yếu tố) |

## Trạng thái Research
- `Mới thu thập` → `Đã tổng hợp` (đủ căn cứ) · `Cần kiểm chứng` (thiếu căn cứ, mâu thuẫn) · `Không phù hợp`. Không cần người dùng duyệt từng Insight.
- Idea: `Idea đề xuất` / `Cần kiểm chứng` → người dùng chọn **Idea ưu tiên** hoặc **Chưa chọn** (gate KHO; người dùng cũng có thể tự chọn trong Sheets).
- Chạy định kỳ: không ghi đè kết quả đã có; dữ liệu mới mâu thuẫn → `Cần kiểm chứng`.

## Báo cáo cuối mỗi lần Research (kèm link Google Sheets)
| Nội dung | Thể hiện |
|---|---|
| Phạm vi đã quét | Nguồn, đối thủ, khoảng thời gian, số bài / review / truy vấn đã xem |
| Dữ liệu được cập nhật | Số dòng mới, số dòng bổ sung hoặc gộp |
| Phát hiện đáng chú ý | Nhu cầu, mẫu Content hoặc thay đổi nổi bật (kèm RS ID) |
| Cơ hội Content | Idea đáng cân nhắc và lý do |
| Chưa đủ căn cứ | Điều cần kiểm chứng, nguồn thiếu hoặc bị chặn |
| Việc cần người dùng quyết định | Chọn Idea, bổ sung dữ liệu, mở rộng phạm vi |
Báo cáo là bản tóm tắt để quyết định — **dữ liệu chi tiết và bằng chứng nằm trong Google Sheets**.
Subagent trả về bản rút gọn của báo cáo này cho phần mình (kèm RS ID và nguồn không truy cập được).
