# Planning theo tình huống (PL01–PL07)

Đọc cùng `ke-hoach.md` (5 bước lập lịch, Duyệt 02). File này nói **khi nào làm gì** và **lệnh nào kiểm** cho từng tình huống.
Mọi lệnh rà soát chỉ đọc; chỉ ghi khi người dùng duyệt (Duyệt 02, hoặc duyệt phương án điều chỉnh).

## Trường dùng cho chuỗi, ưu tiên, phiên bản (không cần thêm cột)
`Chuỗi / Series` · `Thứ tự trong chuỗi` · `Ưu tiên` (Cao / Trung bình / Thấp) · `Loại chuyển đổi` (Reformat / Repurpose / Resize) · `Loại viết`.
Truyền như cột bình thường trong `sheet add Calendar` / `sheet update`. File Sheets có cột cùng tên → ghi vào cột; chưa có → lệnh ghi thẻ `[Chuỗi: …]` trong `Ghi chú`.
Người dùng muốn cột riêng: tự thêm cột với đúng tên đó trong `03 Calendar` (hoặc `sheet map` nếu đặt tên khác) — lệnh tự nhận, không cần sửa gì.

## PL01 — Strategy → Content Calendar
Đọc `sheet strategy show` (phiên bản, trạng thái Đã duyệt, mục tiêu & KPI, nhóm khách, phân bổ phễu, bảng Pillar × Kênh, nguồn lực) →
mục tiêu nội dung của kỳ → Topic/Angle/Format theo kênh → phân bổ Biết–Cân nhắc–Chuyển đổi theo Strategy → lịch + người phụ trách →
`sheet ra-soat-lich --file nhap/calendar.json` (kiểm bản nháp **trước** khi ghi) → `sheet add Calendar` → Duyệt 02.
**Không viết lại Strategy.** Thấy Strategy không hợp → nêu, đề xuất `strategy revise` (Duyệt 01), không tự sửa.

## PL02 — Campaign / Sản phẩm → Content Plan
Kiểm thông tin bắt buộc: mục tiêu, sản phẩm, Offer, khách hàng, thời gian, ngân sách, nguồn lực (thiếu → hỏi gộp một lần).
Vai trò Content từng giai đoạn chiến dịch (trước mở bán: tạo quan tâm · mở bán: chuyển đổi · sau: chăm sóc, bằng chứng) → thông điệp và nhóm nội dung →
chuỗi Content → CTA và kênh → Calendar bám mốc chiến dịch **đã xác nhận**. Ghi `Campaign / Hoạt động` mọi bài.
**Không tạo Offer, khuyến mãi, deadline, cam kết.** Chiến dịch không có trong Strategy → `strategy revise` hoặc `--xac-nhan-dinh-huong` với lời người dùng.

## PL03 — Research / Idea → chuỗi Content
`sheet loc-idea [từ khoá] [--tat-ca-ky]`: trạng thái, Insight nối, mức kết luận, đã lên lịch chưa, **nhóm gần trùng**.
Gộp/loại Idea trùng → đánh giá theo mục tiêu, nhóm khách, bằng chứng, nguồn lực → tách **bài độc lập** và **nhóm thành chuỗi** (chủ đề chuỗi, thứ tự, vai trò từng bài) →
đề xuất Idea nên vào lịch (bảng: Idea · vì sao chọn/không chọn · chuỗi · thứ tự). Người dùng chọn (gate KHO) rồi mới lập lịch.
Không mặc định mọi Idea trong kho đều phải làm.

## PL04 — Lập lịch theo nguồn lực
Hỏi (hoặc đọc `business.md` mục Nguồn lực): mỗi tuần làm được bao nhiêu bài **mỗi Format**, mỗi người bao nhiêu, ai viết/quay/thiết kế/dựng, thời gian duyệt.
Ghi `nhap/nang-luc.json`:
```json
{"bai_moi_tuan": {"Video ngắn": 3, "Carousel": 2, "Bài chữ": 4}, "nguoi": {"Lan": 5},
 "so_ngay_chuan_bi": {"Video ngắn": 5, "Carousel": 3}, "ngay_duyet": 1}
```
`sheet ra-soat-lich --nang-luc nhap/nang-luc.json` → quá tải theo tuần × Format, theo người; bài không kịp tiến độ; gợi ý **gom quay/dựng cùng đợt**.
Không có số liệu → lệnh dùng số ngày chuẩn bị **mặc định và ghi rõ là giả định**; không tự đặt thời lượng sản xuất cố định.
Đề xuất: giảm khối lượng (bỏ bài `Ưu tiên` thấp), đổi Format nhẹ hơn nếu không mất mục tiêu, dời lịch, tận dụng chuyển thể.

## PL05 — Nội dung đa kênh
Xác định **bản gốc** → kênh hợp mục tiêu (không mặc định đăng mọi nơi) → bản nào đăng lại được (Resize), bản nào phải viết lại (Reformat/Repurpose) →
lịch gốc trước, phiên bản sau → phiên bản = dòng có `Parent Content ID` (ID tự thành CT-…-TT/-FB…) + `Loại chuyển đổi` → phiếu viết/sản xuất riêng.
Đổi tỷ lệ khung hình **không** đủ cho nền tảng có hành vi xem khác (YouTube dài → TikTok cần Hook, nhịp, độ dài mới). Viết: `viet/chuyen-the.md`.

## PL06 — Rà soát & điều chỉnh Calendar
`sheet ra-soat-lich [--tu … --den …] [--nang-luc …]` kiểm: trùng chủ đề/Angle · bám Strategy (Pillar, cặp Pillar × Kênh) · phễu lệch so với Strategy ·
nhóm khách ưu tiên chưa có bài · lệch kênh · chuỗi sai thứ tự · phiên bản sai · quá hạn · không kịp tiến độ · thiếu thông tin · quá tải.
Trình: **danh sách vấn đề + mức độ + phương án** → viết phương án vào `nhap/phuong-an.json` → `sheet so-sanh-lich --file …` (**bảng trước/sau**, cột "Cần Duyệt 02") →
người dùng duyệt phương án → `sheet ap-dung-lich --file … --xac-nhan "<lời người dùng>"` → bài đổi phần đã duyệt quay về Chờ duyệt → Duyệt 02 lại.
Yêu cầu chỉ là rà soát → **không tự tạo lại toàn bộ Calendar**. Bài đã bắt đầu viết không đổi kế hoạch tự động (lệnh bỏ qua và báo).

## PL07 — Performance → cải thiện kế hoạch
`sheet hieu-qua --theo Kênh|Format|"Content Pillar"|"Giai đoạn phễu"|Angle|Thứ|Tuần [--ti-le Lead/"Lượt xem"]` + `sheet hieu-qua <CT>` →
chỉ số nào không đạt **so với mục tiêu** (đọc KPI trong Strategy/Calendar) → phân tích theo nhóm nội dung, kênh, Format, thời điểm →
giả thuyết **có căn cứ và có thể kiểm chứng** → hướng nội dung đáng thử → đề xuất đổi Calendar kỳ sau (qua PL06: phương án + so sánh + duyệt) →
**chỉ số theo dõi** cho từng thử nghiệm và mốc đo.
Không kết luận nguyên nhân từ một bài hoặc một chỉ số; nhóm < 3 bài, trộn mốc đo, dữ liệu "Cần kiểm chứng" → nói rõ chỉ là tín hiệu.

## PL08–PL12 — khung theo tuần, tần suất, giờ đăng, lịch cuốn chiếu, rà soát tuần
Xem `lap-lich.md`. Tóm tắt: `khung-ke-hoach` (PL08–PL09) · `gio-dang` (PL09) · `lich-san-xuat` + `ra-soat-lich --so-ngay 14` (PL10–PL11) · `ra-soat-tuan` (PL12).

## Sáu tình huống điều phối (người dùng chỉ nói mục tiêu)
| Người dùng nói | Chuỗi bước |
|---|---|
| "Có 20 Idea trong Research, chọn cái hợp để lên lịch tháng sau" | strategy show → loc-idea → chọn (KHO) → chuỗi → lịch nháp → ra-soat-lich --file → add → Duyệt 02 |
| "Lịch tuần tới đã duyệt, viết hết kịch bản TikTok" | Calendar Đã lên lịch → huong-dan-viet từng bài → viết → kiem-ban → content-qa → Duyệt 03 |
| "Viết giúp một video YouTube dài về chủ đề này" | Brief → bối cảnh → research bổ sung nếu cần → dàn ý chương → viết → kiem-ban → Duyệt 03 (không tạo Calendar; `sheet request`) |
| "Chuyển kịch bản YouTube đã duyệt thành 3 TikTok + 1 carousel" | phien-ban (bản đã duyệt) → chọn luận điểm → phiên bản CT-…-XX (Duyệt 02 nếu chưa có) → viết lại theo Format → Brief → Duyệt 03 |
| "Sửa Hook 3 video, giữ thân" | mở lại (nếu đã duyệt) → sua-phan HOOK từng bài → so-sanh → Duyệt 03 lại → doi-ban cho phiếu sản xuất |
| "Video nhiều view ít Lead, sửa kế hoạch tháng sau và đề xuất kịch bản" | hieu-qua (bài + theo nhóm, tỉ lệ Lead/view) → giả thuyết → phương án lịch (so-sanh-lich) → **chờ duyệt** → ap-dung-lich → Duyệt 02 → viết |
