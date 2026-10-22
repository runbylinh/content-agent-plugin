# Đánh giá, chỉnh sửa và phiên bản (WR05, WR06)

## WR05 — Chẩn đoán trước khi sửa
Chạy `sheet kiem-ban <CT>` (cấu trúc, Brief, căn cứ số liệu, chép nguồn, sáo rỗng) rồi đọc theo 8 mục:
| Mục | Câu hỏi |
|---|---|
| Hook / mở đầu | Đúng người xem có dừng lại không? Hook có được phần sau trả lời? |
| Cấu trúc | Thứ tự ý có hợp loại bài (hướng dẫn = bước; so sánh = tiêu chí; bán hàng = vấn đề → giải pháp → bằng chứng → Offer)? |
| Dẫn dắt | Có đoạn hụt, nhảy ý, lặp ý? |
| Độ rõ & giá trị | Người xem nhận được gì cụ thể? Có ví dụ thật? |
| Bằng chứng | Khẳng định quan trọng có nguồn? |
| CTA | Một hành động, hợp mục tiêu và giai đoạn? |
| Hợp nền tảng | Độ dài, cách trình bày, nhịp có đúng nền tảng/Format? |
| Sản xuất được | Quay/thiết kế được với nguồn lực hiện có? Tư liệu có thật? |
Trình **2–3 vấn đề ảnh hưởng lớn nhất trước** (vị trí, vì sao, cách sửa); vấn đề nhỏ gom cuối. Đề xuất sửa phần cần sửa — **không mặc định viết lại toàn bộ**.
Chỉ viết lại toàn bộ khi Angle/mục tiêu sai từ gốc, và nói rõ lý do.

## WR06 — Sửa theo phản hồi
1. **Xác định phạm vi**: người dùng muốn đổi phần nào? Phần nào họ nói giữ? Không chắc → hỏi một câu ("Giữ nguyên CTA chứ?").
2. Bài **đã duyệt chữ** → `sheet move CT-… "Cần sửa chữ" --note "<phản hồi>"` (tạo V mới đang chỉnh sửa; phiếu ảnh/video tạm dừng, vẫn giữ bản cũ).
3. Sửa **chỉ phần có nhãn**: `sheet sua-phan CT-… --noi-dung "HOOK: …" --note "<phản hồi>"` (nhiều phần: `--file sua.md` với các nhãn).
   Lệnh từ chối nếu phần khác bị đổi dù một ký tự. Không đổi dữ kiện, số liệu, thuật ngữ chuyên môn khi không được yêu cầu.
4. `sheet so-sanh CT-…` → trình **bảng thay đổi** (phần đã sửa, phần giữ nguyên) cùng bản mới.
5. Thay đổi ảnh hưởng nội dung đã chốt → `sheet move CT-… "Chờ duyệt chữ"` → Duyệt 03 lại. Duyệt xong, phiếu sản xuất đang giữ bản cũ nhận bản mới bằng `sheet doi-ban TASK-…`.

## Phiên bản
| Trạng thái | Khi nào |
|---|---|
| Bản nháp | V1 vừa tạo phiếu viết |
| Đang chỉnh sửa | Sau phản hồi Duyệt 03, hoặc mở lại bài đã duyệt (V+1) |
| Chờ duyệt | Đã trình Duyệt 03 |
| Đã duyệt | Người dùng duyệt — bản được lưu nguyên văn ở `_Log duyệt` |
| Đã bàn giao sản xuất | Phiếu Ảnh/Video đang dùng bản này |
Ví dụ: V1 duyệt → V2 sửa, duyệt, Agent Video đang dựng V2 → người dùng yêu cầu V3 → phiếu dựng **tạm dừng, vẫn giữ V2**.
V3 không tự thay V2: chỉ khi V3 được duyệt và chạy `sheet doi-ban`, hoặc người dùng quyết làm tiếp bằng V2 (`sheet move TASK-… "Đang thực hiện" --giu-ban --note "<lời người dùng>"`).
`sheet phien-ban CT-…` cho biết: bản đang soạn, bản đã duyệt gần nhất, lịch sử (thời điểm, phản hồi, lời người dùng), phiếu sản xuất nào dùng bản nào.
