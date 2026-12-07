# Hành trình khách hàng & phễu Content (Customer Journey & Content Funnel)

Tầng nằm **giữa Research và Content Strategy**, dùng trực tiếp khi lập Calendar. Giúp trả lời hai câu:
- **Cấp Strategy:** doanh nghiệp đang thiếu Content ở giai đoạn nào của hành trình khách hàng?
- **Cấp Calendar:** trong 7–14 ngày tới cần ưu tiên đăng loại nội dung nào để giải quyết việc đó?

Logic: **Research → Hành trình khách hàng → Điểm nghẽn phễu → Content Strategy → Tuyến Content ưu tiên → Calendar theo tuần → Performance → Điều chỉnh.**
Không có tầng này, Agent tạo được nhiều bài nhưng không biết bài nào để thu hút khách mới, bài nào tạo niềm tin, bài nào thúc đẩy mua, khi nào cần loại nào.

## 1. Bốn giai đoạn (khung lập kế hoạch, không phải đường đi bắt buộc)
| Giai đoạn (giá trị trong Sheets) | Khách đang ở đâu | Content cần làm | Tuyến phù hợp | KPI tham khảo |
|---|---|---|---|---|
| **Biết** | Chưa biết thương hiệu, chưa quan tâm đủ | Thu hút đúng nhóm người xem, khiến họ nhận ra nhu cầu/vấn đề | Nỗi đau phổ biến, tips nhanh, sai lầm, xu hướng, giải trí liên quan ngành, góc nhìn mới, câu chuyện đồng cảm | Tiếp cận đúng tệp, lượt xem, giữ chân người xem, người xem mới |
| **Cân nhắc** | Đã quan tâm, đang so sánh, tìm hiểu, chưa đủ tin | Hiểu rõ giải pháp, giảm lo ngại, tăng tin tưởng | Hướng dẫn chuyên sâu, so sánh, FAQ, giải đáp rào cản, trải nghiệm thật, review, chứng minh chất lượng, giới thiệu quy trình | Lưu/chia sẻ có ý nghĩa, vào trang sản phẩm, câu hỏi quan tâm, Lead chất lượng |
| **Chuyển đổi** | Nhu cầu rõ, cần lý do và điều kiện để hành động | Đưa đủ lý do và đường hành động | Sản phẩm/Offer **đã xác nhận**, demo, case study, bằng chứng, xử lý phản đối, chính sách, hướng dẫn mua/đăng ký, CTA | Lead, Lead đủ điều kiện, đặt lịch, đơn hàng, tỷ lệ chuyển đổi |
| **Giữ chân / Tái mua** (dropdown cũ ghi **Sau mua** — cùng nghĩa) | Đã mua / đang dùng | Thêm giá trị, giữ tương tác, kéo quay lại | Hướng dẫn sử dụng, tips sau mua, cập nhật sản phẩm, chăm sóc, cộng đồng, khách chia sẻ trải nghiệm, chương trình quay lại | Tái mua, quay lại, phản hồi, giới thiệu khách mới |

Lệnh `sheet` nhận cả "Giữ chân / Tái mua", "Giữ chân", "Tái mua" và tự ghi giá trị dropdown của file ("Sau mua"). File nào đã đổi dropdown thành
"Giữ chân / Tái mua" → `sheet map-value "Giai đoạn phễu" "Sau mua" "Giữ chân / Tái mua"`.
Khách **không luôn đi tuần tự**: có người biết là mua ngay, có người cần nhiều lần tiếp xúc. Đây là khung để phân bổ, không phải kịch bản bắt buộc.

## 2. Phân biệt Pillar – Tuyến Content – Giai đoạn – Topic – Format (chỗ dễ nhầm nhất)
| Khái niệm | Trả lời câu hỏi | Độ ổn định |
|---|---|---|
| **Content Pillar** | Thương hiệu tập trung nói về nhóm chủ đề lớn nào? (3–5 Pillar) | Ổn định nhiều kỳ |
| **Angle** | Khai thác một vấn đề theo hướng/góc nào? (cảm xúc, nỗi đau, lợi ích, hài hước, chuyên gia, cảnh báo, review, kể chuyện) | Linh hoạt |
| **Tuyến Content** | Triển khai Pillar theo **nhiệm vụ** nào (dạy, chứng minh, so sánh, bán, chăm sóc…)? | Chọn theo giai đoạn ưu tiên |
| **Giai đoạn phễu** | Bài tác động tới khách đang ở trạng thái nào? | Theo bài |
| **Topic** | Bài cụ thể nói về vấn đề gì? (1 Topic → 1 hoặc nhiều Content Item) | Theo bài |
| **Format** | Thể hiện bằng video, carousel, ảnh, bài viết…? | Theo kênh |
**Một Pillar phục vụ được nhiều giai đoạn.** Pillar không phải phễu, Format cũng không phải phễu: một video TikTok có thể làm nhận biết hoặc chuyển đổi.
Xác định vai trò bằng **người xem + thông điệp + nội dung + CTA**, không phải "video ngắn = Biết".
Ví dụ (minh hoạ, cửa hàng đồ second-hand) — Pillar "Mua đồ second-hand thông minh":
Biết · Sai lầm thường gặp · "3 sai lầm khiến bạn mua đồ cũ bị hớ" → Cân nhắc · Hướng dẫn & giải đáp · "Cách kiểm tra chất liệu" → Cân nhắc · Xây niềm tin ·
"Cửa hàng tuyển chọn hàng thế nào" → Chuyển đổi · Sản phẩm & lý do mua · "Mẫu mới tuần này" → Giữ chân · Chăm sóc · "Cách bảo quản đồ cũ yêu thích".
Không tạo nhiều Pillar nhỏ mỗi Pillar vài bài — nhu cầu nhỏ là Topic hoặc tuyến, không phải Pillar.

## 3. Bước A — Phân loại vấn đề của khách theo hành trình (trước khi đề xuất Pillar)
Từ 01 Research (Insight khách hàng, Customer Voice, nhu cầu tìm kiếm, Content đối thủ, Ads & Offer):
| Phát hiện Research (RS-…) | Trạng thái khách | Nhiệm vụ Content |
|---|---|---|
| Quan tâm xu hướng của ngành | Đang khám phá | Thu hút chú ý |
| Hỏi chất lượng có tốt không | Đang đánh giá | Giải đáp lo ngại |
| Hỏi địa chỉ, giá, còn size không | Có tín hiệu mua | Đưa thông tin để hành động |
| Khách cũ hỏi khi nào có hàng mới | Đã từng mua | Kích hoạt quay lại |
Mỗi dòng giữ nguồn và độ tin cậy. **Một câu hỏi về giá không tự chứng minh khách sắp mua.** Ý định tìm kiếm của Nhánh 1 (Tìm hiểu / Tìm cách làm /
So sánh–cân nhắc / Chuẩn bị hành động) gợi ý giai đoạn nhưng vẫn là giả thuyết.

## 4. Bước B — Xác định điểm nghẽn
Đối chiếu Research với Performance (`sheet pheu`, `sheet hieu-qua --theo "Giai đoạn phễu"`) và CRM/Sales khi người dùng cung cấp:
| Dấu hiệu | Điểm nghẽn có thể | Nên xem |
|---|---|---|
| Nhiều người xem, ít người quan tâm sâu (ít lưu, click, inbox) | Biết → Cân nhắc | Độ hợp đối tượng, thông điệp, đường dẫn sang bước tiếp |
| Nhiều câu hỏi/inbox nhưng ít đơn | Cân nhắc → Chuyển đổi | Rào cản, Offer, chính sách, quy trình mua (có thể ngoài Content) |
| Nhiều khách mua lần đầu, ít quay lại | Giữ chân | Trải nghiệm sau mua, nội dung chăm sóc, tái mua |
| Lead nhiều nhưng ít Lead phù hợp | Thông điệp hút sai tệp | Angle, nhóm khách, CTA |
**Đây mới là căn cứ ưu tiên phễu. Không tự chia 40/30/30 (hay tỷ lệ nào) cho mọi doanh nghiệp.** Thiếu dữ liệu → ghi "giả thuyết" và đề xuất thử nghiệm nhỏ.
Ghi kết luận vào Strategy để lệnh kiểm được: ô `Vấn đề / Insight trọng tâm` hoặc `Phân bổ phễu` có cụm **`Điểm nghẽn: <giai đoạn>`**
(ví dụ "Điểm nghẽn: Cân nhắc"). `sheet ra-soat-lich` sẽ cảnh báo khi lịch không ưu tiên giai đoạn đó.

## 5. Hai đầu ra bắt buộc của Strategy
**Đầu ra 1 — Funnel Map** (mỗi **nhóm khách trọng tâm** một bản): giai đoạn khách đang trải qua · nhu cầu và rào cản từng giai đoạn · hành động tiếp theo
Marketing muốn thúc đẩy · điểm nghẽn. Doanh nghiệp có hai hành trình khác nhau (vd người mua và người bán lại đồ cũ) → **hai Funnel Map riêng**, rồi mới trộn vào lịch chung.
Ghi: tóm tắt ở ô `Nhóm khách ưu tiên` + `Vấn đề / Insight trọng tâm` (kèm "Điểm nghẽn: …"); bản đầy đủ đưa vào phần trình Duyệt 01.

**Đầu ra 2 — Content Funnel Matrix:** mỗi giai đoạn dùng Pillar, tuyến, thông điệp, kênh, Format, CTA, KPI nào; giai đoạn nào ưu tiên.
| Giai đoạn | Khách cần gì | Tuyến ưu tiên | Kênh / Format | CTA | KPI |
|---|---|---|---|---|---|
| Biết | Nhận ra nhu cầu | Tips, xu hướng, sai lầm | (theo Strategy) | Xem tiếp, theo dõi | Reach, view, giữ chân |
| Cân nhắc | Hiểu rõ và tin | How-to, so sánh, bằng chứng, FAQ | … | Lưu, xem thông tin, hỏi thêm | Quan tâm chất lượng, nhấp |
| Chuyển đổi | Đủ lý do để mua | Sản phẩm, Offer, xử lý phản đối | … | Nhắn tin, mua, đặt lịch | Lead, đơn, CVR |
| Giữ chân / Tái mua | Thêm giá trị | Chăm sóc, hàng mới, cộng đồng | … | Quay lại, giới thiệu | Mua lại, quay lại |
Ma trận là **đề xuất để chọn**, không quy định kênh nào chỉ phục vụ một tầng. Ghi vào bảng **PHẦN 2 (Pillar × Kênh)** của 02 Strategy: cột `Giai đoạn phễu`,
`Angle / hướng nội dung`, `CTA chính`, `KPI tham chiếu`; tuyến ghi `[Tuyến: …]` ở cột `Ghi chú` của bảng. File có thêm khối "Hành trình & phễu" thì ghi vào đó.

## 6. Thư viện tuyến Content (dùng chung Strategy · Calendar · Writing)
| Nhóm tuyến | Giai đoạn thường gặp | Tâm lý người xem | Angle hợp | Topic ví dụ | Format / CTA | KPI | Lỗi thường gặp |
|---|---|---|---|---|---|---|---|
| **Nỗi đau / Vấn đề khách hàng** | Biết, Cân nhắc | "Đúng là mình đang bị vậy" | Đồng cảm, cảnh báo, kể chuyện | "Vì sao mua mãi vẫn không ưng" | Video ngắn, Threads · theo dõi, xem tiếp | Giữ chân, comment đồng cảm | Doạ quá, bịa hậu quả, chê khách |
| **Kiến thức / Hướng dẫn / Tips** | Biết, Cân nhắc | "Hữu ích, lưu lại" | Chuyên gia, checklist, từng bước | "3 bước kiểm tra trước khi mua" | Carousel, video ngắn · lưu, chia sẻ | Lưu, chia sẻ | Kiến thức chung chung, không gắn sản phẩm/nhu cầu thật |
| **Xu hướng / Giải trí / Góc nhìn** | Biết | "Vui / mới / đáng xem" | Hài hước, trend, quan điểm | Trend gắn trải nghiệm thật | Video ngắn, Threads · theo dõi | View, người xem mới | Trend không liên quan ngành, chỉ có view |
| **So sánh / Giải đáp / Phản biện** | Cân nhắc | "Còn phân vân, cần rõ" | So sánh, myth-busting, hỏi–đáp | "A hay B hợp với bạn?" | Carousel, talking head, FAQ · hỏi thêm | Câu hỏi, click | Nói xấu đối thủ, so sánh không có căn cứ |
| **Chứng minh / Case study / Review** | Cân nhắc, Chuyển đổi | "Có ai dùng thật chưa?" | Trước–sau, câu chuyện khách, quy trình | Review khách thật (đã xin phép) | UGC, ảnh feedback, video · xem thêm, nhắn tin | Inbox, Lead | **Bịa đánh giá, số liệu, khách hàng** |
| **Sản phẩm / Dịch vụ / Offer** | Cân nhắc, Chuyển đổi | "Có gì, giá sao, hợp mình không" | Lợi ích, cận cảnh, demo | "Mẫu mới tuần này" | Album, video demo · nhắn tin, xem sản phẩm | Inbox, click | Offer chưa xác nhận, mô tả sản phẩm thuần |
| **Bán hàng / Xử lý phản đối / CTA** | Chuyển đổi | "Có lý do để làm ngay không" | Rào cản → giải đáp → hành động | "Ngại mua online vì sợ không vừa?" | Bài chữ, ads · mua, đặt lịch | Lead, đơn | Khan hiếm/deadline giả, CTA cứng mọi bài |
| **Chăm sóc / Cộng đồng / Tái mua** | Giữ chân / Tái mua | "Thương hiệu vẫn nhớ mình" | Hướng dẫn dùng, cập nhật, cộng đồng | "Cách bảo quản món đồ vừa mua" | Zalo/Email, Group · quay lại, giới thiệu | Mua lại, giới thiệu | Chỉ gửi khuyến mãi, quên khách cũ |
Ghi tuyến ở cột/thẻ `Tuyến Content` của Calendar (lệnh tự ghi `[Tuyến: …]` vào Ghi chú nếu file chưa có cột). Đặt tên gần nhóm trên để lệnh nhận diện
(vd "Kiến thức / Tips", "Chứng minh / Review"). Một bài có thể "gộp phễu" (Hook – Story – Value – CTA, xem `kien-thuc/trien-khai-noi-dung.md`) —
khi đó ghi giai đoạn chính mà bài phải đạt.

## 7. Quy tắc ra quyết định
| Tình huống | Agent nên làm |
|---|---|
| Research chỉ ra nhiều rào cản mua | Ưu tiên tuyến FAQ, so sánh, bằng chứng, xử lý phản đối |
| Thương hiệu mới, nhận biết thấp | Xem xét tăng nội dung thu hút đúng tệp và giới thiệu thương hiệu |
| Kênh nhiều view nhưng ít Lead | Kiểm chất lượng traffic, CTA, điểm chuyển đổi **trước khi** tăng bài bán hàng |
| Campaign sắp kết thúc | Ưu tiên Content theo tiến độ Campaign và mức sẵn sàng của khách |
| Khách cũ ít quay lại | Đề xuất tuyến giữ chân, chăm sóc, cập nhật, tái mua |
| Calendar thiếu một giai đoạn | **Cảnh báo, đề xuất bổ sung — không tự lấp cho đủ tỷ lệ** |
| Thiếu bằng chứng để xác định phễu | Gắn nhãn giả thuyết, đề xuất thử nghiệm nhỏ |
| Campaign ngắn hạn | Lịch được phép nghiêng mạnh về Chuyển đổi |
| Xây kênh mới | Lịch được phép ưu tiên Biết |
**Nhiều view ≠ Marketing hiệu quả.** Giữ hai tầng đo (`do-luong.md`): Content Level (xem, tương tác, lưu, nhấp) và Marketing Level (Lead, Lead phù hợp, đơn, quay lại).

## 8. Từ phễu sang Calendar — đúng thứ tự
**Chọn giai đoạn ưu tiên → chọn tuyến Content → chọn Topic/Idea → chọn Format, kênh, CTA → xếp lịch.**
Không làm ngược (chọn một loạt Idea rồi gắn phễu cho đủ tỷ lệ). Mỗi Content Item phải có: mục tiêu + vai trò phễu · Pillar, tuyến, Angle, Topic ·
kênh, Format, CTA, ngày, KPI, tiến độ.
**Lịch cuốn chiếu 7–14 ngày:** sau khi Strategy (có Funnel Map + Matrix) được duyệt, lập chi tiết 1–2 tuần tới; các tuần sau giữ ở mức khung
(số bài theo giai đoạn/tuyến) và chi tiết dần theo kết quả. Ví dụ tuần (team làm 4 bài/tuần, cần cả khách mới lẫn khách đến cửa hàng):
T2 Sai lầm khi mua · Biết · TikTok video · Theo dõi — T4 Cách kiểm tra chất lượng · Cân nhắc · Facebook carousel · Lưu bài —
T6 Trải nghiệm cửa hàng · Cân nhắc · TikTok · Xem địa chỉ — CN Sản phẩm mới tuần · Chuyển đổi · Facebook album · Nhắn tin hỏi hàng.
(Minh hoạ — tần suất, giờ đăng quyết định từ năng lực, hoạt động Marketing và kết quả kênh.)

**Ba cân bằng khi lập lịch** (`sheet ra-soat-lich` kiểm cả ba):
1. **Phễu** — quá nhiều bài lấy view, thiếu bài tạo tin tưởng/thúc đẩy hành động? Lịch có ưu tiên điểm nghẽn Strategy đã ghi không?
2. **Tuyến Content** — lặp quá nhiều tips, FAQ hay bán hàng, thiếu góc khác?
3. **Nguồn lực & thời điểm** — đủ sức sản xuất, hợp lịch Campaign, kịp hạn?
Không ép mỗi tuần đủ bốn giai đoạn.

## 9. Chẩn đoán sau đăng — sửa đúng tầng
| Hiện tượng | Kiểm tra |
|---|---|
| Lượt xem thấp | Chủ đề, Hook, Format, cách phân phối |
| Nhiều tương tác, ít người đi tiếp | CTA, thông điệp, điểm chuyển đổi |
| Nhiều truy cập/inbox, ít Lead/đơn | Landing page, form, Offer, trải nghiệm chuyển đổi — báo người phụ trách nếu ngoài Content |
| Một Pillar tốt ổn định | Cân nhắc tăng tỷ trọng, mở rộng chuỗi |
Phân biệt vấn đề ở **từng Content Item**, ở **kế hoạch triển khai** hay ở **chiến lược nền** — một bài kém không phải lý do đổi Strategy.
