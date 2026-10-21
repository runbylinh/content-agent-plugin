# Trạng thái và điểm duyệt — cách dùng lệnh `sheet`

Máy trạng thái đầy đủ nằm trong `schema.json` (`sheet schema <tab>` để xem). Lệnh `sheet` tự chặn bước sai — đây là bản tóm tắt để
biết **ai** được chuyển **gì**.

## Agent tự chuyển (`sheet move <ID> "<trạng thái>"`)
| Tab | Các bước |
|---|---|
| Insight, Content_tham_khao | Mới → Đã tổng hợp / Cần kiểm chứng / Lưu trữ |
| Idea | Mới ↔ Cần kiểm chứng · Ưu tiên → Cần kiểm chứng · Chưa chọn → Mới (Ưu tiên/Chưa chọn qua gate KHO; Đã chọn tự động khi Duyệt 02) |
| Strategy_kenh, Strategy_pillar | Thêm/sửa chỉ khi Strategy cha ở Bản nháp / Cần chỉnh sửa |
| Strategy | Bản nháp → Chờ duyệt · Cần chỉnh sửa → Chờ duyệt · Đã duyệt → Cần xem xét lại |
| Lich_phien_ban | Đang lập → Chờ duyệt · Cần chỉnh sửa → Chờ duyệt · Đã duyệt → Cần xem xét lại |
| Calendar | 01 → 02 Đang viết → 03 Chờ duyệt chữ · 04 → 02/03 · 05 → 06 → 07 → 08 → 09 · 10 → 11 → 12 · 00/01 → Đã huỷ |
| Production | Chờ nhận việc → Đang thực hiện → Đã xuất bản thử → Đạt QA / Cần chỉnh sửa → Hoàn thành; Thiếu tư liệu; Cần cập nhật → Chờ nhận việc |
| Performance | Chưa đến hạn → Chờ số liệu → Đã đo |

Các điều kiện lệnh `sheet` tự kiểm tra:
- Calendar chỉ nhận Idea `Ưu tiên` / `Đã chọn` (gate KHO). Content theo kế hoạch phải có `Lịch phiên bản`; bài riêng tạo bằng `sheet request` (cần lời yêu cầu của người dùng).
- `02 → 03` cần bản viết trong `Ban_viet`. Bản viết chỉ sửa được khi Content ở 01 / 02 / 04.
- `05 → 06` cần ít nhất 1 phiếu Production; bài **Chỉ chữ** không vào sản xuất.
- `08 → 09` chỉ khi **mọi** phiếu của Content đó đã Hoàn thành.
- Phiếu → Hoàn thành cần `Link file`. Phiếu sửa quá **2 lượt** → tự sang "Dừng - chờ quyết định".
- `10 → 11` qua `sheet posted <ID> <link>` (tự ghi Distribution và tạo mốc đo 48 giờ, 7 ngày).
- Mở lại chữ đã duyệt: `sheet move <ID> "04. Cần sửa chữ" --note "lý do"` (từ 05–10) → phiếu liên quan tự sang "Cần cập nhật".

## Chỉ người dùng mở khoá (`sheet approve`)
| Gate | Đối tượng | Khi nào | duyet → | sua → |
|---|---|---|---|---|
| BRIEF | BR-xx | Nháp / Cần cập nhật | Đã chốt | Nháp |
| KHO | IDEA-… (nhiều ID ngăn bằng dấu phẩy) | Mới / Cần kiểm chứng / Chưa chọn | Ưu tiên | Chưa chọn (`--decision khong-chon`) |
| 01 | ST-vN | Chờ duyệt / Cần xem xét lại | Đã duyệt (bản cũ → Đã thay thế) | Cần chỉnh sửa |
| 02 | LICH-vN | Chờ duyệt / Cần xem xét lại (thêm `--items CT-…` để duyệt một nhóm bài; nhóm sau duyệt tiếp khi đã Đã duyệt) | Đã duyệt (Content 00 → 01, Idea → Đã chọn) | Cần chỉnh sửa |
| 03 | CT-… | 03. Chờ duyệt chữ | 05. Đã duyệt chữ (Bản viết: Đã duyệt) | 04. Cần sửa chữ (`--note` ghi vào Phản hồi) |
| 04 | CT-… | 09. Chờ duyệt cuối (bài chỉ chữ: từ 05) | 10. Chờ đăng | 07. Đang sản xuất + `--task PT-…` phải sửa |
| SX | PT-… | Dừng - chờ quyết định | Hoàn thành (chấp nhận) | Đang thực hiện (cho sửa thêm) |

## Quy trình một điểm duyệt
1. Đưa đối tượng về trạng thái chờ (ví dụ `sheet move ST-v1 "Chờ duyệt"`).
2. Trình bày ngắn gọn trong chat (bảng), kết thúc bằng câu hỏi rõ: "Duyệt <cái gì> chứ? Trả lời **duyệt** hoặc nói chỗ cần sửa."
3. **Dừng lượt, chờ người dùng trả lời.** Không làm bước sau trong cùng lượt.
4. Người dùng đồng ý rõ ràng → `sheet approve <ID> --gate <G> --decision duyet --xac-nhan "<chép nguyên lời người dùng>" --by "<tên nếu biết>"`.
   Người dùng yêu cầu sửa → `--decision sua --xac-nhan "<lời người dùng>" --note "<tóm tắt yêu cầu>"`, sửa, trình lại.
5. Duyệt nhiều mục một lần được (ví dụ "duyệt hết trừ CT-004") — chạy approve cho từng ID, cùng lời xác nhận.

Lời đồng ý phải nói về **đúng đối tượng đang trình**. "ok" khi đang hỏi Strategy không phải là duyệt Calendar.
