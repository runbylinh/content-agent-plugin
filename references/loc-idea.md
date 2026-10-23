# Kho Cơ hội & Idea — phát triển, đánh giá, chọn

Đầu ra quan trọng nhất của Research để chuyển sang Strategy và Calendar. Tab `01 Research · Cơ hội & Idea`.

## 1. Phát triển Cơ hội và Idea
Từ kết luận đáng dùng sau bước đối chiếu hai nhánh (`research/chuan-hoa-ghi-kho.md` bước 4):
**Insight** (khách cần gì, vướng gì) + **Content tham khảo** (thị trường đang làm thế nào, chỗ nào chưa làm tốt / bỏ trống) + **bối cảnh doanh nghiệp**
→ **Cơ hội Content** (vấn đề/khoảng trống muốn khai thác) → 1–3 **Idea** cụ thể.

Mỗi Idea (một dòng):
| Cột | Nội dung |
|---|---|
| Nhóm khách | Idea dành cho ai |
| Insight liên quan | INS ID — **bắt buộc ít nhất một** |
| Content tham khảo | REF ID |
| Cơ hội Content | Vấn đề / khoảng trống muốn khai thác |
| Idea | Ý tưởng cụ thể (không chỉ một tiêu đề) |
| Angle / Hook | Góc và cách mở đầu đề xuất — dùng ngôn ngữ thật của khách; học cách làm từ dòng Content tham khảo, không chép |
| Format | Hình thức gợi ý |
| Kênh đề xuất | Kênh có thể dùng — chưa phải quyết định cuối |
| Vai trò | Biết / Cân nhắc / Chuyển đổi / Giữ chân – Tái mua (dropdown: Sau mua) — xác định bằng người xem + CTA, không theo Format |
| Bằng chứng | RAW / nguồn liên quan |
| Độ tin cậy | Cao / Trung bình / Thấp — không cao hơn Insight căn cứ |
| Mức ưu tiên | Cao / Trung bình / Thấp |
| Lý do | Vì sao nên (hoặc chưa nên) làm |
| Chưa xác nhận | Thông tin doanh nghiệp/thương hiệu còn thiếu (ví dụ "chính sách thu mua của shop") |
Một nhu cầu phổ biến vẫn đáng khai thác nếu doanh nghiệp giải thích, chứng minh hoặc phục vụ tốt hơn — không cần khoảng trống hoàn toàn mới.
Chọn Format theo tính chất nhu cầu và nguồn lực, không vì đối thủ nhiều view.

## 2. Đánh giá theo 4 yếu tố (điểm 1–5)
**Nhu cầu khách hàng × Phù hợp thương hiệu/sản phẩm × Khoảng trống Content × Khả năng triển khai.**
| Cột điểm | Hỏi | Thiếu dữ liệu thì |
|---|---|---|
| Điểm nhu cầu khách hàng | Nhu cầu rõ, lặp lại, đúng nhóm khách trong Brief? (theo Độ tin cậy Insight: Cao 4–5, TB 3, Thấp 1–2) | — |
| Điểm phù hợp thương hiệu / sản phẩm | Doanh nghiệp có sản phẩm/dịch vụ/thế mạnh để nói chủ đề này? Hợp giọng và giới hạn thương hiệu? | Cho 3, ghi `Chưa xác nhận` |
| Điểm khoảng trống Content | Bỏ trống / chưa làm tốt = cao; bão hòa = thấp trừ khi doanh nghiệp làm tốt hơn rõ; đã có trong Calendar/bài đã đăng = thấp | — |
| Điểm khả năng triển khai | Làm được với nhân sự, tư liệu, ngân sách hiện có? | Cho 3, ghi `Chưa xác nhận` |
`Tổng điểm` = cộng 4 điểm (tối đa 20). Trọng số mặc định bằng nhau — người dùng muốn đổi thì ghi vào Strategy.

**Mức ưu tiên:** Cao khi Tổng ≥ 15 và Điểm nhu cầu ≥ 4 · Trung bình 11–14 · Thấp ≤ 10.
**Trạng thái sau đánh giá:** đủ lý do → giữ `Idea đề xuất`; thiếu dữ liệu, bằng chứng mỏng → `sheet move RS-… "Cần kiểm chứng"` kèm câu hỏi research bổ sung
trong `Lý do`. Chỉ ưu tiên ý tưởng có lý do rõ ràng.

## 3. Người dùng chọn (gate KHO)
Trình theo Mức ưu tiên: ID · nhóm khách · cơ hội · Idea · angle/hook · format · kênh · tổng điểm · độ tin cậy · INS/REF căn cứ · chưa xác nhận.
Người dùng chọn Idea đáng ưu tiên, cần kiểm chứng thêm, hoặc không phù hợp.
- Ưu tiên → `sheet approve RS-2611-017,RS-2611-019 --gate KHO --decision duyet --xac-nhan "<lời người dùng>"` → **Idea ưu tiên**.
- Không phù hợp / để sau → `--decision khong-chon` → **Chưa chọn** (giữ trong kho).
- Cần kiểm chứng thêm → `sheet move RS-… "Cần kiểm chứng"`.
Chỉ Idea **Ưu tiên** (hoặc đã **Đã chọn**) mới đưa được vào Calendar. Khi Calendar được duyệt (Duyệt 02), Idea trong lịch tự chuyển **Đã chọn**.
