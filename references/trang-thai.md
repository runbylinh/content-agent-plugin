# Trạng thái, ID và điểm duyệt — theo file Google Sheets mẫu RBL

Mỗi kỳ (thường 1 tháng) là **một file Sheets** gồm 8 tab, tiêu đề cột ở dòng 3. Lệnh `sheet` tìm cột theo **tên**,
nên người dùng thêm/đổi chỗ cột không sao; đổi tên cột → `sheet check` gợi ý, `sheet map` ghi nhớ.
Hai tab ẩn do agent tạo khi người dùng đồng ý (`sheet init --dong-y`): `_Config`, `_Log duyệt`.

| Tab | Mỗi dòng là | ID | Cột trạng thái |
|---|---|---|---|
| 00 Research Brief | một đợt research | `RB-2611-01` | Trạng thái brief |
| 01 Research | một phát hiện / mẫu tham khảo / Idea (cột **Nhóm kho**) | `RS-2611-001` | Trạng thái Research |
| 02 Strategy | **biểu mẫu** một Strategy của kỳ (nhãn cột A, giá trị cột C) + bảng Pillar × Kênh | `ST-2611` | Trạng thái duyệt Strategy |
| 03 Calendar | một Content (gốc hoặc phiên bản theo kênh) | `CT-2611-001`, `CT-2611-001-FB` | Trạng thái Content **và** Trạng thái duyệt Calendar |
| 04 Production | một phiếu việc: Writing, Reformat, Ảnh đơn, Carousel, Thumbnail, Dựng video, Resize… | `TASK-2611-001` | Trạng thái sản xuất (+ duyệt chữ, duyệt cuối) |
| 05 Distribution | **một lần đăng** trên một kênh (một Content đăng nhiều lần = nhiều dòng) | `DIS-2611-001` | Trạng thái đăng |
| 06 Performance | một kết quả tại một mốc đo | `PER-2611-001` | — |

Mã tháng (2611) = kỳ của file, lệnh tự cấp. Dòng chuyển từ tháng trước (`sheet chuyen-ky`) **giữ ID cũ** (vd RS-2610-005 nằm trong file T11).

Mã kênh cho phiên bản: Facebook FB · TikTok TT · Instagram IG · Threads TH · YouTube YT · Zalo OA ZL · Website / Blog WEB · Email EM · Khác KH.

## 4 điểm duyệt (+ 3 điểm chọn) — chỉ `sheet approve` sau khi người dùng đồng ý trong chat

| Gate | Đối tượng | Từ | Duyệt → | Sửa → | Kèm theo |
|---|---|---|---|---|---|
| BRIEF | Brief | Bản nháp / Chờ chốt | Đã chốt | Bản nháp | Người chốt, Ngày chốt |
| KHO | dòng Research nhóm "Cơ hội & Idea" | Idea đề xuất / Cần kiểm chứng / Chưa chọn | Idea ưu tiên | Chưa chọn (`--decision khong-chon`) | Người kiểm tra |
| **01** | Strategy `ST-…` | Chờ duyệt | Đã duyệt | Cần chỉnh sửa | |
| **02** | Calendar — ID = `ST-…` (cả lịch, hoặc `--items CT-2611-001,CT-2611-004`) hoặc một `CT-…` | Trạng thái duyệt Calendar = Chờ duyệt | Đã duyệt + Trạng thái Content = Đã lên lịch | Cần chỉnh sửa (`--note`) | Duyệt gốc là duyệt luôn phiên bản |
| **03** | `CT-…` | Chờ duyệt chữ | Đã duyệt chữ; phiếu viết: duyệt chữ Đã duyệt, Hoàn thành | Cần sửa chữ; phiếu viết Cần sửa, +1 lượt (`--note`) | |
| **04** | `CT-…` | Chờ duyệt cuối (bài chữ: Đã duyệt chữ) | Chờ đăng; phiếu: duyệt cuối Đã duyệt | Đang sản xuất; `--task TASK-…` → Cần sửa | |
| SX | `TASK-…` quá 2 lượt sửa (Tạm dừng) | Tạm dừng | Hoàn thành | Đang thực hiện (cho sửa thêm) | |

Bài chữ = Format gốc là Bài chữ / Email / Bài blog **và** không có phiếu sản xuất ảnh/video.

## Trạng thái Content (03 Calendar) — agent được tự chuyển

(trống, chờ Duyệt 02) → **Đã lên lịch** → Đang viết → Chờ duyệt chữ → *[Duyệt 03]* → **Đã duyệt chữ** → Chờ sản xuất → Đang sản xuất → QA →
Chờ duyệt cuối → *[Duyệt 04]* → **Chờ đăng** → Đã đăng (`sheet posted`) → Đã đo (có kết quả ở 06). Tạm hoãn ↔ Đã lên lịch.

Điều kiện lệnh tự kiểm:
- Thêm Content: Strategy của kỳ **đã duyệt**, Strategy ID khớp, Content Pillar có trong bảng kế hoạch; Idea (RS-… nhóm Cơ hội & Idea) phải là **Idea ưu tiên**.
  Người dùng chủ động chạy không qua Strategy → `--xac-nhan-dinh-huong "<lời người dùng>"` (ghi nhật ký). Viết bài lẻ theo yêu cầu → `sheet request`.
- → Chờ duyệt chữ: phiếu viết có chữ hoặc link bản viết. → Chờ sản xuất: có phiếu ảnh/video. → Chờ duyệt cuối: mọi phiếu ảnh/video Hoàn thành + Kết quả QA = Đạt.
- Mở lại nội dung đã duyệt chữ (đến Chờ đăng): `sheet move CT-… "Cần sửa chữ" --note "lý do"` → phiếu ảnh/video **Tạm dừng** (không dựng tiếp bản cũ), phải Duyệt 03 lại.
- Sau Duyệt 02 không sửa âm thầm Topic/Angle/Thông điệp/Format/Kênh/CTA/Pillar: `sheet move CT-… "Cần xem xét lại" --note` (chỉ khi chưa viết) → sửa → "Chờ duyệt" → Duyệt 02.

## Phiếu việc (04 Production)

Chờ nhận việc → Đang thực hiện → Đã xuất file thử → Đạt QA → Hoàn thành (cần Link file hoàn chỉnh + Kết quả QA = Đạt) · Thiếu tư liệu · Tạm dừng.
Cần sửa (cần `--note`) tối đa **2 lượt tự động**; lượt 3 lệnh tự chuyển Tạm dừng → người phụ trách quyết định (gate SX).
Phiếu viết (Writing/Reformat): kết quả do Duyệt 03; chữ chỉ sửa khi Content ở Đã lên lịch / Đang viết / Cần sửa chữ.
Phiếu ảnh/video tự nhận chữ & Brief đã duyệt từ phiếu viết; không sửa chữ/Brief khi agent sản xuất đang làm.

## Đăng & đo
- `sheet posted CT-… <link> --kenh …` sau Duyệt 04: cập nhật dòng Distribution đang chờ của kênh đó hoặc tạo `DIS-` mới. Đăng lại / kênh khác / Paid = thêm dòng.
- Link bài đã đăng chỉ ghi khi đăng thành công. Kết quả: `sheet add Performance` với `Distribution ID` + `Mốc đo` (48 giờ, 7 ngày…). `sheet status` nhắc mốc đến hạn.

## Strategy (biểu mẫu)
Bản nháp / Cần chỉnh sửa: sửa bằng `sheet strategy set` / `sheet strategy plan`. Chờ duyệt / Đã duyệt: khoá.
Đã duyệt muốn đổi → `sheet strategy revise --note "lý do"`: giữ ID, tăng **Phiên bản** (v1.0 → v1.1, `--major` → v2.0), lưu bản cũ vào _Log duyệt, về Bản nháp → Duyệt 01 lại.
Không ghi ô công thức: Số tuần, Tổng số bài dự kiến, Tổng tỷ trọng Pillar, Số bài cả kỳ, Đã lên lịch, Còn thiếu.

## Research
Mới thu thập → Cần kiểm chứng / Đã tổng hợp / Idea đề xuất / Không phù hợp. Idea ưu tiên & Chưa chọn chỉ qua gate KHO.
Chỉ ghi Research khi Brief **Đã chốt**. Mức kết luận: Dữ liệu gốc → Quan sát → Tín hiệu lặp lại → Giả thuyết → Insight đã kiểm chứng.

## Phiên bản bản viết (Sprint 02)
Phiếu viết mang `Phiên bản` (cột nếu file có, không thì thẻ `[Phiên bản: …]` trong Ghi chú) — **lệnh tự quản, không sửa tay**:
`V1 · Bản nháp` (tạo phiếu) → `V1 · Chờ duyệt` (Chờ duyệt chữ) → `V1 · Đã duyệt` (Duyệt 03, bản lưu nguyên văn ở _Log duyệt) →
mở lại / Duyệt 03 – sửa → `V2 · Đang chỉnh sửa · đã duyệt V1` → …
Phiếu ảnh/video ghi bản đang dùng: `V1 · Đã bàn giao sản xuất`. Bản mới không tự thay: phiếu tạm dừng chỉ chạy tiếp khi `sheet doi-ban` (bản mới đã duyệt)
hoặc người dùng quyết dùng bản cũ (`--giu-ban --note`). Xem: `sheet phien-ban CT-…`, `sheet so-sanh CT-…`.
