# Lập kế hoạch & lịch đăng nhiều tầng (PL08–PL12)

Đọc cùng `ke-hoach.md` (5 bước, Duyệt 02), `pheu.md` (giai đoạn → tuyến), `ke-hoach-tinh-huong.md` (PL01–PL07).
Mọi lệnh dưới đây **chỉ đọc**; thay đổi lịch luôn đi: phương án → `sheet so-sanh-lich` (trước/sau) → người dùng duyệt → `sheet ap-dung-lich --xac-nhan` / Duyệt 02.

## 0. Bốn tầng — đừng trộn
| Tầng | Quyết định | Nhịp | Ở đâu |
|---|---|---|---|
| **Strategy** | Làm gì, vì sao (mục tiêu, khách, kênh, Pillar, tuyến, phễu, KPI) | Một giai đoạn, ít sửa | 02 Strategy (Duyệt 01) — **không có ngày giờ đăng** |
| **Khung kế hoạch** | Phân bổ nguồn lực, kênh, tuyến, tần suất, trọng tâm từng tuần | ~4 tuần hoặc theo Campaign | Bảng PHẦN 2 + `sheet khung-ke-hoach` (lưu khung đã duyệt ở workspace) |
| **Calendar** | Bài nào, ngày nào, giờ nào, ai làm | Chi tiết **7–14 ngày** tới, cuốn chiếu | 03 Calendar (Duyệt 02) |
| **Performance** | Đo, tìm vấn đề, điều chỉnh | Hằng tuần | 06 Performance, `sheet ra-soat-tuan` |
Thứ tự bắt buộc: **Strategy đã duyệt + Marketing Plan + Idea đã chọn → khung theo tuần → phân bổ sản lượng → Calendar ngắn ngày.** Không lập lịch thẳng từ danh sách Idea.

## 1. PL08 — Khung kế hoạch theo tuần
`sheet khung-ke-hoach [--tu <thứ Hai>] [--so-tuan 4] --nang-luc nhap/nang-luc.json --moc nhap/moc.json`
- Đầu vào: Strategy đã duyệt (lệnh chặn nếu chưa) · bảng Pillar × Kênh (Số bài/tuần, Vai trò kênh) · Campaign/mốc **đã xác nhận** · năng lực · lịch hiện có.
- Đầu ra: trọng tâm phễu từng tuần (Campaign sắp kết thúc → Chuyển đổi; có Campaign → theo tiến độ; không → điểm nghẽn Strategy), Campaign trong tuần,
  bài đã có / đã duyệt, chuỗi, **ngày phải chốt lịch chi tiết** (lùi theo thời gian sản xuất dài nhất).
- Số tuần cấu hình được (`--so-tuan`): Campaign 2 tuần → 2; Campaign 6 tuần → 6.
- File mốc: `{"<tên Campaign đúng như cột Campaign / Hoạt động>": {"tu": "YYYY-MM-DD", "den": "YYYY-MM-DD"}}` — chỉ mốc người dùng xác nhận.
- Người dùng duyệt khung → `sheet khung-ke-hoach … --luu --xac-nhan "<lời người dùng>"`: lưu ở `ke-hoach/<kỳ>-khung.json` của workspace (không ghi Sheets);
  các lệnh `ra-soat-lich`, `lich-san-xuat`, `ra-soat-tuan` tự dùng năng lực + mốc trong khung đã lưu. `sheet status` nhắc khi Strategy đổi phiên bản sau khung.

## 2. PL09 — Tần suất: theo vai trò kênh + năng lực, không theo "chuẩn ngành"
Phân biệt ba đơn vị:
- **Nội dung gốc (Original):** phải sản xuất từ đầu — tính vào năng lực viết/quay/thiết kế/dựng.
- **Chuyển thể (Repurposed):** phiên bản từ bản gốc (`Parent Content ID`, `Loại chuyển đổi`) — vẫn tốn công chỉnh và duyệt (`chuyen_the_moi_tuan`).
- **Lượt đăng (Distribution Slot):** một lần đăng trên một kênh. Ví dụ 3 gốc + 1 chuyển thể = 4 lượt đăng.
Cách quyết: (1) vai trò kênh trong Strategy (chủ lực làm gốc, hỗ trợ nhận chuyển thể) → (2) nhu cầu Strategy (Số bài/tuần) → (3) **năng lực thật**
(`bai_moi_tuan` theo Format, `nguoi`, `chuyen_the_moi_tuan`, `so_ngay_chuan_bi`, `ngay_duyet`) → (4) khối lượng Campaign → (5) tần suất đã thử và kết quả
(`Thực tế 4 tuần qua` từ 05 Distribution; `sheet hieu-qua --theo Tuần`). Đề xuất = min(nhu cầu, năng lực); vượt → **nguy cơ quá tải** + phương án:
giảm bài `Ưu tiên` thấp, đổi Format nhẹ hơn nếu không mất mục tiêu, tận dụng chuyển thể, dời.
**Không mặc định** "TikTok mỗi ngày", "Facebook 3 bài/tuần". Chưa có lịch sử → **tần suất thử nghiệm**, ghi giả định, xem lại sau 2–4 tuần.
Người dùng đã chốt tỷ trọng phễu/kênh → dùng như ràng buộc, cảnh báo khi không còn phù hợp (điểm nghẽn đổi, Campaign mới).

## 3. PL09 — Ngày & giờ đăng
Thứ tự ưu tiên khi chọn giờ:
1. **Dữ liệu kênh** — `sheet gio-dang --kenh <kênh> [--format …] [--chi-so Inbox] [--moc-do "7 ngày"] [--khung "06-09,12-14,19-22"]`: so trung vị theo khung giờ đăng
   **thực tế** của các bài cùng kênh/Format/mốc đo. Chỉ so khi ≥ 2 khung, mỗi khung ≥ 3 bài; vẫn gọi là **tín hiệu**, kiểm nội dung các bài có tương đương,
   ưu tiên chỉ số gần mục tiêu (Inbox, Lead) hơn lượt xem. Analytics nền tảng (giờ follower online) người dùng dán vào cũng là dữ liệu hợp lệ — ghi nguồn.
2. **Hành vi khách & thời điểm kinh doanh** — giờ khách hoạt động (business.md, Research), giờ mở bán, deadline Offer, sự kiện. Bài phục vụ deadline/sự kiện:
   **thời điểm kinh doanh thắng** khung giờ dự đoán tương tác cao. Ghi `[Giờ cố định: lý do]` ở Ghi chú để lệnh thử nghiệm không xếp lại.
3. **Khung thử nghiệm** — thiếu dữ liệu: chọn 2–3 khung theo hành vi khách, `sheet gio-dang --kenh TikTok --thu "12:00,20:00" --so-ngay 14 --ra nhap/gio.json`
   (xếp xen kẽ cho bài chưa có giờ) → `so-sanh-lich` → duyệt → `ap-dung-lich`. Ghi rõ là giả thuyết. **Không dùng từ "giờ vàng".**
4. **Điều chỉnh theo kết quả** — chạy lại `gio-dang` khi đủ mẫu; không kết luận từ một bài nhiều view.
Trường lưu (cột tuỳ chọn, chưa có cột → thẻ trong Ghi chú): `Ngày đăng dự kiến` · `Giờ đăng dự kiến` · `Múi giờ` (mặc định GMT+7) · `Căn cứ giờ đăng`
(Dữ liệu kênh / Campaign / Thử nghiệm + lý do). Thực tế: `Ngày đăng thực tế` của 05 Distribution **ghi cả giờ** (vd `2026-11-03 20:15`) → kết quả ở 06 Performance.

## 4. PL10 — Calendar cuốn chiếu (mặc định 7–14 ngày, cấu hình bằng `--so-ngay`)
Mỗi lần lập: 1) Strategy đã duyệt (+ phiên bản) · 2) Marketing Plan, mốc (khung đã lưu) · 3) Calendar hiện có — bài đã duyệt, đang sản xuất, tồn đọng ·
4) Idea đã chọn (gate KHO) · 5) giai đoạn/tuyến/Pillar ưu tiên tuần này (khung + `pheu.md`) · 6) tần suất & năng lực · 7) chọn Idea · 8) gán Topic, Angle, Message,
giai đoạn, tuyến, Format, CTA, KPI · 9) ngày + giờ (mục 3) · 10) `sheet lich-san-xuat --so-ngay 14` tính ngược hạn · 11) `sheet ra-soat-lich --file nhap/calendar.json --so-ngay 14`
(trùng bài/Angle, lệch phễu/tuyến, quá tải, Campaign, phiếu quá hạn) · 12) trình dự thảo kèm lý do xếp lịch · 13) **chờ Duyệt 02** rồi mới ghi chính thức.
`sheet add Calendar` chỉ **thêm** dòng mới — không ghi đè bài đã duyệt/đang sản xuất; đổi bài cũ phải qua phương án + duyệt. Bài tự gắn `Phiên bản Strategy` để truy vết:
**Research ID → Cơ hội/Idea → Strategy (phiên bản) → Content ID / chuỗi → phiếu Production → Distribution → Performance** (`sheet trace`).

## 5. PL10–PL11 — Lịch sản xuất & tính khả thi
`sheet lich-san-xuat --so-ngay 14 [--nang-luc …]`: mỗi bài → **bắt đầu viết · duyệt chữ (03) trước · bắt đầu sản xuất · duyệt cuối (04) trước**, tính ngược từ ngày đăng
theo `so_ngay_chuan_bi` (tổng), `so_ngay_viet`, `ngay_duyet` (mặc định là **giả định**, ghi rõ). Bài đăng thứ Sáu cần 3 ngày → phải bắt đầu từ thứ Ba, không phải chiều thứ Sáu.
Ghi hạn vào phiếu: `sheet update TASK-… --json '{"Hạn hoàn thành":"YYYY-MM-DD"}'`.
Không đủ nguồn lực / phiếu Design–Video quá hạn (`ra-soat-lich` mức Cao) → đề xuất: dời ngày · giảm số bài · đổi Format nhẹ hơn · thay bằng bài **đã duyệt sẵn sàng**
(trạng thái Chờ đăng / Đã duyệt chữ, hoặc gắn `[Dự phòng]`) — trình phương án, chờ duyệt. **Không đăng bài chưa duyệt.**
Đổi hạn Campaign → sửa file mốc (khung) → `ra-soat-lich` liệt kê bài đăng sau khi Campaign kết thúc / Campaign chưa có bài.

## 6. PL12 — Rà soát & điều chỉnh hằng tuần
`sheet ra-soat-tuan [--so-ngay 7]` gom: kết quả tuần qua · chẩn đoán theo cấp (mục 7) · Research mới / Idea chờ chọn · Campaign đang/sắp chạy · việc chờ Duyệt 02/03/04 ·
phân bổ 14 ngày tới. Bổ sung khi cần: `sheet hieu-qua --theo …`, `sheet pheu`, `sheet gio-dang`, `sheet lich-san-xuat`.
Câu hỏi: Performance (bài nào đạt mục tiêu; Pillar/Angle/Format nào có tín hiệu; Content Level có đi cùng Marketing Level; giờ đăng đủ dữ liệu chưa) ·
Research (Insight/Topic mới, Idea đáng thành chuỗi) · Marketing Plan (Campaign, Offer, deadline, ưu tiên mới) · Production (tồn đọng, chưa duyệt, quá tải, cần dời/huỷ).
Đề xuất dạng phương án: **giữ · thêm · đổi thứ tự · dời ngày/giờ · đổi Format · chuyển thể bài có sẵn · bỏ · chỉnh tần suất** → bảng trước/sau, lý do, Content ID bị ảnh hưởng
→ chỉ áp dụng khi Marketer xác nhận. **Không đổi Content Strategy vì một tuần có vài bài kém.**

## 7. Chẩn đoán đúng cấp — xác định mức bằng chứng trước khi đề xuất sửa
| Cấp | Dấu hiệu | Sửa |
|---|---|---|
| **Content Item** | Bài thấp hẳn so với bài cùng kênh/Format | Hook, cách triển khai, Format, CTA, chất lượng bài |
| **Content Calendar** | Lệch phễu/tuyến, quá tải, tần suất, giờ, phân bổ kênh | Phương án lịch (PL06) |
| **Content Strategy** | Một Pillar/thông điệp kém **đều** qua nhiều bài, nhiều tuần; sai nhóm khách, vai trò kênh | Đề xuất `strategy revise` → Duyệt 01 — chỉ khi đủ bằng chứng |
| **Hệ thống chuyển đổi** | Có Inbox/Click nhưng không Lead/đơn; Lead sai tệp | Landing page, Form, Offer, Sales, trải nghiệm mua — báo người phụ trách |
Mức bằng chứng: < 3 bài = tín hiệu · 3–5 = vừa · > 5 = khá (cùng kênh, Format, mốc đo). Không kết luận Strategy sai từ vài bài.
