# Content Strategy — quy trình

**Nhiệm vụ:** giúp Marketer quyết định nên tập trung nội dung vào đâu trước khi lên lịch hoặc viết bài.
Strategy quyết định **hướng đi**, không phải danh sách bài đăng — không đưa toàn bộ Idea, Hook, lịch đăng vào Strategy.
Research cung cấp bằng chứng, **không quyết định thay chiến lược**: một chủ đề được tìm nhiều không có nghĩa doanh nghiệp phải làm.

## Bốn cách bắt đầu (`Chế độ` của Strategy)
| Cách chạy | Đầu vào | Agent làm | Đầu ra |
|---|---|---|---|
| 1. Tiếp nối Research | Ba kho Research + thông tin doanh nghiệp | Đối chiếu → đề xuất Strategy → (sau Duyệt 01) lập Calendar | Strategy, Calendar |
| 2. Chỉ xây Strategy | Mục tiêu, sản phẩm, khách hàng, hiện trạng kênh, Research/tài liệu nếu có | Định hướng nội dung và hệ thống kênh | Content Strategy |
| 3. Chỉ lập Calendar | Strategy đã có, kho Idea, thời gian, nguồn lực | → `ke-hoach.md` | Content Calendar |
| 4. Điều chỉnh kế hoạch | Strategy/Calendar cũ, yêu cầu thay đổi, kết quả Content | Kiểm tra phần nào cần sửa, tạo phiên bản mới | Phiên bản mới |
**Luôn kiểm tra dữ liệu hiện có trước** khi quyết định cần làm lại bước nào (`sheet status`, đọc Strategy/Calendar/Research hiện có).
Chưa có Research vẫn lập được từ thông tin doanh nghiệp — nhận định chưa kiểm chứng ghi rõ là **giả thuyết** (`Giả định chưa xác nhận`),
không tự biến thành Insight.

## Đầu vào
**Thông tin doanh nghiệp** (business.md): mục tiêu · sản phẩm/dịch vụ (sản phẩm ưu tiên) · khách hàng hiện tại và muốn tiếp cận · kênh hiện có ·
kết quả Content (cái gì tốt/chưa tốt) · nguồn lực (ai viết, quay, thiết kế; thời gian, ngân sách) · giới hạn (không được nói gì, tư liệu chưa có,
lịch bán hàng).
**Kho Research** (nếu có): đọc cả ba nhóm — Insight, Thư viện, Idea. Không chỉ đọc danh sách Idea: truy ngược Insight và bằng chứng (`sheet trace`).
**Tài liệu khác:** Brand Guidelines (brand.md), Strategy/Calendar cũ, Marketing Plan/chiến dịch/lịch ra mắt/ưu đãi **đã xác nhận**, Performance.
Thiếu dữ liệu khi chạy độc lập → hỏi tối thiểu: **mục tiêu, sản phẩm, nhóm khách, khả năng triển khai**.
**Không tự tạo Campaign, ưu đãi hoặc KPI** chỉ để điền đủ bảng.

## Bước 1 — Hiểu mục tiêu Content
Content cần hỗ trợ việc gì? Ví dụ định hướng (không phải kết luận khi chưa có dữ liệu):
cần nhiều người biết hơn → nội dung tạo tiếp cận phù hợp · nhiều view ít người hỏi mua → kiểm tra nội dung cân nhắc, chuyển đổi ·
khách hỏi nhiều nhưng chưa tin → giải đáp rào cản, bằng chứng · nhiều khách cũ → chăm sóc, gợi mua lại.
**Đầu ra:** `Mục tiêu Content`, `Hành động mong muốn`, `KPI theo dõi` (cấp mục tiêu/kênh/chiến dịch, chỉ khi có căn cứ). Không mặc định lượt xem là KPI quan trọng nhất.

## Bước 2 — Nhóm khách hàng trọng tâm
Từ business.md + Research: nhóm cần ưu tiên · vấn đề và mong muốn đáng tập trung · rào cản khiến chưa hành động · giai đoạn cân nhắc mua.
Không bắt buộc đưa mọi nhóm khách vào cùng giai đoạn. **Đầu ra:** `Nhóm khách trọng tâm`, `Nhu cầu & vấn đề ưu tiên`.

## Bước 3 — Định hướng hệ thống kênh (tab `02 Strategy · Hệ thống kênh`)
Không mặc định phải làm đủ mọi nền tảng. Đánh giá từng kênh: (1) nhóm khách có dùng không? (2) kênh đang có kết quả gì? (3) hợp nội dung cần
triển khai? (4) đủ người và tư liệu để duy trì? (5) vai trò: tiếp cận, giải thích, nuôi dưỡng hay hỗ trợ chuyển đổi?
Mỗi kênh một dòng: `Kênh | Nhóm kênh (Kênh chủ lực / Kênh hỗ trợ / Kênh chưa ưu tiên) | Vai trò | Lý do lựa chọn | Hướng triển khai`.
`sheet add Strategy_kenh --json '[{"Strategy ID":"ST-vN", ...}]'`. **Người dùng xác nhận kênh ưu tiên trước khi chốt Strategy** (nằm trong Duyệt 01).

## Bước 4 — Content Pillar (tab `02 Strategy · Content Pillar`)
Chủ đề lớn cần tập trung lâu dài, từ Insight, nhóm nhu cầu, khoảng trống. Mỗi Pillar trả lời: dành cho nhóm khách nào? giải quyết nhu cầu gì?
giúp mục tiêu Content nào? căn cứ Research/dữ liệu nào? kênh nào?
Dòng: `Content Pillar | Nhóm khách | Mục tiêu / Vai trò | Giai đoạn phễu | Nhu cầu giải quyết | Thông điệp | Căn cứ Research (INS/REF/IDEA) | Kênh`.
Không tạo quá nhiều Pillar nhỏ chỉ vì kho có nhiều Idea (thường 3–5).

## Bước 5 — Thông điệp và vai trò theo phễu
| Giai đoạn | Content cần làm | Hướng nội dung |
|---|---|---|
| Biết | Đúng nhóm khách nhận ra vấn đề hoặc biết thương hiệu | Giải đáp, khám phá, hướng dẫn, tình huống liên quan |
| Cân nhắc | Hiểu giải pháp, giảm lo ngại, tăng tin tưởng | Giải thích, so sánh, bằng chứng, trải nghiệm |
| Chuyển đổi | Thực hiện hành động phù hợp | Sản phẩm, Offer **đã xác nhận**, quy trình mua, CTA |
Gắn Pillar với vai trò phễu, **không chia tỷ trọng máy móc** — phân bổ theo mục tiêu, tình hình kênh, điểm nghẽn hiện tại; ghi lý do vào
`Phân bổ Biết – Cân nhắc – Chuyển đổi`.

## Bước 6 — Tổng hợp (tab `02 Strategy · Tổng quan`, một dòng mỗi phiên bản ST-vN)
Mục tiêu Content & KPI theo dõi · nhóm khách trọng tâm · nhu cầu và vấn đề ưu tiên · (Pillar ở bảng con) · thông điệp chính và nguyên tắc nội dung ·
phân bổ Biết – Cân nhắc – Chuyển đổi · (kênh ở bảng con) · định hướng cách thể hiện · **Nên làm / Chưa nên làm / Cần kiểm chứng** ·
giả định chưa xác nhận. Strategy hẹp theo phạm vi Brief khi Brief hẹp.

## DUYỆT 01
`sheet move ST-vN "Chờ duyệt"` → trình: mục tiêu & nhóm khách ưu tiên · bảng kênh (chủ lực/hỗ trợ/chưa ưu tiên + lý do) · bảng Pillar · thông điệp ·
vai trò phễu · nên/chưa nên/cần kiểm chứng · đề xuất còn thiếu căn cứ. **Dừng, chờ trả lời.**
Đồng ý → `sheet approve ST-vN --gate 01 --decision duyet --xac-nhan "<lời người dùng>"`. Chưa duyệt → `--decision sua`, chỉnh theo phản hồi,
`sheet move ST-vN "Chờ duyệt"`, trình lại. Chỉ Strategy **Đã duyệt** mới dùng làm cơ sở lập Calendar.
Strategy đã duyệt được giữ phiên bản; dữ liệu mới **không tự động thay thế** chiến lược cũ — muốn đổi thì tạo ST-v(N+1) (`Phiên bản trước`,
`Lý do thay đổi`), bảng kênh/Pillar tạo mới theo ST mới. Bảng con của Strategy đã trình/duyệt bị khoá.

## Báo cáo khi chỉ chạy Strategy
Mục tiêu và nhóm khách ưu tiên · kênh chủ lực, hỗ trợ và lý do · Pillar, thông điệp, vai trò phễu · đề xuất còn thiếu căn cứ · link Sheets và trạng thái duyệt.
Chạy cả Strategy và Planning: **dừng sau Strategy để duyệt**, rồi mới hoàn thiện Calendar.
