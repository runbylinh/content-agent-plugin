---
name: calendar
description: >-
  Content Planning — từ Strategy đã duyệt của kỳ chọn Idea ưu tiên, phát triển thành chủ đề và chuỗi Content, xác định Content gốc và phiên bản tái định dạng theo kênh, phân bổ theo Pillar/phễu/kênh/nguồn lực, sắp lịch đăng thực tế vào tab 03 Calendar, tự kiểm tra rồi trình Duyệt 02 (cả lịch hoặc từng nhóm bài). Cũng rà soát và điều chỉnh lịch đang có (trùng, lệch phễu, quá tải, không kịp tiến độ) bằng phương án trước/sau chờ duyệt, lập lịch theo nguồn lực, nội dung đa kênh, chiến dịch. Dùng khi người dùng gõ /content-agent:calendar, nói "lên content calendar", "lịch content tháng tới", "chọn bài để làm tuần này", "lập kế hoạch nội dung", "chọn Idea lên lịch", "rà lại lịch", "lịch có kịp không", "team làm không xuể", "dời / bỏ bớt bài", "sửa kế hoạch tháng sau".
argument-hint: "[khoảng thời gian]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Content Calendar → DUYỆT 02

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `trang-thai.md`, `ke-hoach.md`
(làm đúng các bước), **`pheu.md`** (thứ tự giai đoạn → tuyến → Topic → Format → ngày; ba cân bằng; lịch cuốn chiếu 7–14 ngày),
`ke-hoach-tinh-huong.md` (PL01–PL07 — chọn đúng tình huống), **`lap-lich.md`** (PL08–PL12: khung theo tuần, tần suất gốc/chuyển thể/lượt đăng, giờ đăng theo dữ liệu
hoặc thử nghiệm, lịch cuốn chiếu, lịch sản xuất tính ngược, rà soát tuần, chẩn đoán đúng cấp), `kenh-format.md`. Phân phối/nguồn Content khi cần: `kien-thuc/phan-phoi-chuyen-doi.md`,
`kien-thuc/nguon-content.md`. Luôn nói tiếng Việt.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

## Điều kiện và đầu vào
- `sheet strategy show`: phải có Strategy ID và **Đã duyệt** — lệnh `sheet add Calendar` tự chặn nếu chưa, và tự điền Strategy ID.
  Chưa có → đề xuất `/content-agent:strategy`. Người dùng **chủ động** muốn lập lịch không qua Strategy → hỏi họ xác nhận định hướng bằng lời,
  rồi thêm `--xac-nhan-dinh-huong "<lời người dùng>"` vào lệnh add (ghi nhật ký; ghi chú "Không qua Strategy" ở từng bài).
- Content Pillar phải trùng tên trong bảng kế hoạch Strategy; Kênh chính nên có trong cặp Pillar × Kênh (để cột "Đã lên lịch" của Strategy đếm đúng).
- Idea: `sheet get Research "Nhóm kho=Cơ hội & Idea" --json`. Chỉ đưa vào lịch Idea **Idea ưu tiên** (lệnh chặn Idea chưa chọn). Idea đề xuất đáng làm → hỏi người dùng chọn (gate KHO) trước.
- Lịch cũ / Performance (kể cả kỳ trước: `sheet --ky <YYMM> get Performance --json`) để tránh trùng và học kết quả.
- Strategy có điểm nghẽn / Funnel Matrix → lấy làm thứ tự ưu tiên. Có số liệu: `sheet pheu` (cả kỳ trước) để thấy giai đoạn nào đang thiếu/nghẽn.
- Hỏi: khoảng thời gian (mặc định **chi tiết 7–14 ngày tới**, các tuần sau ở mức khung), số bài làm được/tuần, ai phụ trách, hoạt động/mốc bán hàng **đã xác nhận**.
  Đã có khung đã duyệt (`sheet status`, `sheet khung-ke-hoach --xem`) → dùng luôn năng lực + mốc trong khung, không hỏi lại.
- Mỗi bài có giờ đăng + múi giờ + căn cứ (`Giờ đăng dự kiến`, `Múi giờ`, `Căn cứ giờ đăng`): dữ liệu kênh → thời điểm kinh doanh → khung thử nghiệm. **Không nói "giờ vàng".**

## Chọn tình huống trước (`ke-hoach-tinh-huong.md`)
| Người dùng muốn | Tình huống | Lệnh kiểm |
|---|---|---|
| Lên lịch từ Strategy đã duyệt | PL01 | `sheet ra-soat-lich --file nhap/calendar.json` trước khi ghi |
| Kế hoạch cho chiến dịch / sản phẩm | PL02 | như PL01 + `Campaign / Hoạt động` mọi bài |
| Chọn Idea trong kho thành chuỗi | PL03 | `sheet loc-idea [từ khoá]` (nhóm gần trùng, căn cứ yếu, đã lên lịch) |
| Lịch vừa sức team | PL04 | `sheet ra-soat-lich --nang-luc nhap/nang-luc.json` |
| Một nội dung gốc ra nhiều kênh | PL05 | phiên bản có `Parent Content ID` + `Loại chuyển đổi` |
| **Chỉ rà soát / chỉnh lịch đang có** | PL06 | `ra-soat-lich` → phương án → `so-sanh-lich` → duyệt → `ap-dung-lich` — **không lập lại cả lịch** |
| Kết quả đăng → chỉnh kỳ sau | PL07 | `sheet hieu-qua --theo …` → giả thuyết → phương án như PL06 |
| Strategy đã duyệt → khung 4 tuần (hoặc theo Campaign) | PL08 | `sheet khung-ke-hoach --nang-luc … --moc …` → duyệt → `--luu --xac-nhan` |
| Tần suất & giờ đăng | PL09 | `khung-ke-hoach` (gốc / chuyển thể / lượt đăng) · `sheet gio-dang [--kenh]` · thử: `gio-dang --thu "12:00,20:00" --ra …` |
| Calendar cuốn chiếu 7–14 ngày | PL10 | `lap-lich.md` mục 4 · `lich-san-xuat --so-ngay 14` · `ra-soat-lich --file … --so-ngay 14` → Duyệt 02 |
| Kiểm tính khả thi | PL11 | `ra-soat-lich` (quá tải, trùng, lệch phễu/tuyến, Campaign, phiếu quá hạn) + `lich-san-xuat` |
| Rà soát & điều chỉnh hằng tuần | PL12 | `sheet ra-soat-tuan` → phương án → `so-sanh-lich` → duyệt → `ap-dung-lich` |
Chuỗi, thứ tự, ưu tiên, loại chuyển đổi: ghi cột `Chuỗi / Series`, `Thứ tự trong chuỗi`, `Ưu tiên`, `Loại chuyển đổi` (lệnh tự ghi thẻ vào Ghi chú nếu file chưa có cột).

## Lịch cho sản phẩm / chiến dịch (UC12)
Ghi `Campaign / Hoạt động` cho mọi bài của chiến dịch; chọn nhóm Content theo phễu (Biết → Cân nhắc → Chuyển đổi), chuỗi theo mốc chiến dịch **đã xác nhận**
(ngày mở bán, ưu đãi có thật), theo kênh và nguồn lực. Không tự tạo ưu đãi, deadline. Duyệt 02 trước khi viết/sản xuất theo kế hoạch.

## Idea từ video / kênh tham khảo
Idea do content-reference hoặc nghiên cứu kênh TikTok tạo ra nằm ở 01 Research (`Cơ hội & Idea`, `Reference ID liên quan` = video tham khảo).
**Chỉ đưa vào lịch khi người dùng yêu cầu** ("đưa mấy Idea này vào lịch tháng"), và chỉ Idea đã chọn ưu tiên (gate KHO). Không tự thêm bài vào lịch sau khi
phân tích. Kịch bản lẻ người dùng chỉ cần viết ngay → không qua skill này (skill write dùng `sheet request`). Khi lập bài từ Idea tham khảo: ghi `Ghi chú`
"Từ Content tham khảo RS-…" để người viết đọc lại bản phân tích; vẫn qua **Duyệt 02**.

## Bước 0–5 — Theo `ke-hoach.md` (giai đoạn ưu tiên → tuyến → Idea/Topic → Format, kênh, CTA → ngày)
1. Chọn Idea → 4 nhóm (trong kỳ / kỳ sau / cần dữ liệu / không phù hợp).
2. Chủ đề, Angle, giai đoạn phễu, thông điệp, Format gốc, kênh chính, CTA, chuỗi.
3. Content gốc + phiên bản theo kênh có lý do.
4. Phân bổ, giải thích lý do. 5. Ngày đăng thực tế; không tự tạo sự kiện/khuyến mãi/deadline.
Ghi `nhap/calendar.json` (gốc trước, phiên bản sau): gốc `{"Content Pillar":…,"Kênh chính":…,"Format gốc":…,"Idea / Research ID":"RS-…","Tuần / Kỳ":…,
"Ngày đăng dự kiến":…,"Giai đoạn phễu":…,"Tuyến Content":"Chứng minh / Review","Việc Content cần làm":…,"Nguồn Content":"UGC","Loại phân phối":"Owned, Paid",
"Chủ đề (Topic)":…,"Angle":…,"Hook đề xuất":…,"Thông điệp":…,"CTA":…,"Kênh tái định dạng":"Facebook, Instagram",
"Tư liệu cần chuẩn bị":…,"KPI tham chiếu":…,"Người phụ trách":…}`; phiên bản `{"Parent Content ID":"CT-2611-001","Kênh chính":"Facebook","Format gốc":"Bài chữ", …}`
(ID tự thành CT-2611-001-FB). → `sheet add Calendar --file nhap/calendar.json`. Đọc "Lưu ý" lệnh in ra.

## DUYỆT 02
Tự kiểm 8 điểm (`ke-hoach.md`, gồm ba cân bằng phễu · tuyến · nguồn lực) **và** `sheet ra-soat-lich` (cảnh báo điểm nghẽn chưa được ưu tiên, lệch tuyến, tuyến lệch giai đoạn) (dán các vấn đề mức Cao/Trung bình còn lại vào phần trình duyệt, kèm lý do giữ). Trình duyệt: `sheet move CT-… "Chờ duyệt"` cho từng bài (gốc + phiên bản). Trình theo tuần (ngày · gốc · kênh · format · phiên bản ·
CTA · lý do) + phân bổ theo **giai đoạn và tuyến** + việc cần chuẩn bị. Hỏi: "Duyệt toàn bộ lịch, hay duyệt trước một nhóm bài?" **Dừng, chờ trả lời.**
- Toàn bộ → `sheet approve ST-2611 --gate 02 --decision duyet --xac-nhan "<lời người dùng>"` (duyệt mọi bài đang Chờ duyệt).
- Một nhóm → thêm `--items CT-2611-001,CT-2611-004` (duyệt gốc là duyệt luôn phiên bản).
- Sửa → `--decision sua --note "<phản hồi>"` (Cần chỉnh sửa) → `sheet update` → `sheet move CT-… "Chờ duyệt"` → trình lại.
- Bỏ bài → `sheet move CT-… "Bản nháp"` rồi để lại ghi chú "Không làm" (không xoá dòng).
Sau duyệt: Trạng thái Content = Đã lên lịch. Muốn đổi bài đã duyệt (chưa viết) → `sheet move CT-… "Cần xem xét lại" --note` → sửa → trình lại.

## Báo cáo
Theo cuối `ke-hoach.md`. **Không tự viết bài khi lịch chưa duyệt.** Duyệt xong → gợi ý `/content-agent:write`.
