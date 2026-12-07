# Dựng file Google Sheets mẫu (làm 1 lần, bởi RBL)

> Từ 0.8.0, học viên dùng **kết nối Google Sheets của Claude** — file mẫu **không cần** gắn Apps Script. Phần 1 dưới đây chỉ cần
> nếu muốn giữ cách dự phòng Apps Script cho tài khoản không có kết nối Google Sheets.

File mẫu chính là file **"RBL | Hệ thống vận hành 3 Agent Content A–Z"** (8 tab, tiêu đề cột ở dòng 3). Plugin tìm cột theo tên,
nên RBL có thể chỉnh giao diện, thêm cột, đổi màu thoải mái. Chỉ cần giữ: tên các cột ID / trạng thái / duyệt (xem `references/schema.json`)
và giá trị dropdown của các cột trạng thái.

## 1. Gắn mã Apps Script vào file mẫu
1. Mở file mẫu bằng tài khoản Google của RBL (nên là tài khoản thương hiệu — link copy hiện tên chủ sở hữu).
2. **Tiện ích mở rộng → Apps Script**. Xoá nội dung `Code.gs`, dán toàn bộ `templates/apps-script.gs`. Đặt tên dự án `Content Agent`. Lưu.
3. Tải lại file → menu **Content Agent** xuất hiện.
4. **Không** triển khai Web App trên file mẫu (để bản sao của học viên không dính URL/mã của chủ file mẫu). Nếu đã lỡ triển khai để thử:
   Triển khai → Quản lý triển khai → Lưu trữ, rồi menu Content Agent → Đổi mã kết nối.
5. Xoá dữ liệu thử (giữ dòng 1–3 và dòng mẫu thứ 4 có giá trị mặc định); xoá tab `_Config`, `_Log duyệt` nếu có.

## 2. Kiểm tra file mẫu với plugin (khuyên làm mỗi khi sửa file mẫu)
Dùng một **bản sao** của file mẫu để thử, không thử trên file gốc:
1. Tạo bản sao → trong bản sao: Content Agent → Kết nối Claude → triển khai Web App (Thực thi: Tôi · Quyền: Bất kỳ ai).
2. Trên máy: `bin/sheet ws-init /tmp/kiem-tra --brand "Kiểm tra"` rồi
   `CONTENT_STUDIO=/tmp/kiem-tra bin/sheet connect --url "<URL>" --token "<mã>" --sheet-url "<link bản sao>"`.
3. Đọc báo cáo: phải ra "file dùng được với Agent Content". Mục "Cần xử lý" → sửa file mẫu (tên cột, dropdown) hoặc sửa `schema.json`.

## 3. Phát link cho học viên
1. Chia sẻ file mẫu: **Bất kỳ ai có đường liên kết — Người xem**.
2. Đổi `…/edit…` thành **`…/copy`**: `https://docs.google.com/spreadsheets/d/<ID>/copy` → gửi học viên (ghi trong tài liệu khoá học).
   Bấm vào là Google hỏi "Tạo bản sao?" — bản sao nằm trong Drive của học viên, mã Apps Script được copy theo.

## 4. Học viên làm (đã có trong skill setup)
- **Lần đầu:** tạo bản sao → Content Agent → Kết nối Claude → triển khai Web App → dán URL + mã + link file vào `/content-agent:setup`
  → agent kiểm tra cấu trúc → đồng ý tạo 2 tab ẩn.
- **Mỗi tháng mới:** tạo bản sao mới từ link `/copy` → trong file đã kết nối lần đầu: menu **Cho phép Claude dùng file kỳ mới** → dán link file mới
  → `/content-agent:setup kỳ mới`. Không phải triển khai lại Web App.

## Nâng cấp file mẫu cho Sprint 03 (tuỳ chọn — plugin chạy được cả khi chưa sửa)
Plugin 0.9.0 đã ghi được tuyến Content, việc Content cần làm, nguồn Content, loại phân phối dưới dạng thẻ trong Ghi chú. Muốn học viên **nhìn thấy và lọc** được trên Sheets:
1. Tab **03 Calendar**: thêm cột (đặt đúng tên, vị trí nào cũng được) `Tuyến Content`, `Việc Content cần làm`, `Nguồn Content`, `Loại phân phối`
   (gợi ý dropdown: Nguồn = BGC, UGC, Mock UGC, EGC, FGC, UBC; Phân phối = Owned, Paid, Earned; Tuyến = 8 tuyến trong `references/pheu.md` mục 6).
   Có thể thêm luôn `Chuỗi / Series`, `Thứ tự trong chuỗi`, `Ưu tiên`, `Loại chuyển đổi`.
2. Dropdown **Giai đoạn phễu** (02 Strategy bảng phần 2 và 03 Calendar): giữ "Sau mua" **hoặc** đổi thành "Giữ chân / Tái mua". Nếu đổi, học viên dùng file mới
   chạy một lần: `sheet map-value "Giai đoạn phễu" "Sau mua" "Giữ chân / Tái mua"` (skill setup sẽ nhắc khi kiểm tra file).
3. Tab **02 Strategy** (tuỳ chọn): thêm khối "HÀNH TRÌNH & PHỄU" ngay dưới phần 1 để học viên ghi Funnel Map (mỗi nhóm khách: giai đoạn, nhu cầu, rào cản,
   hành động muốn thúc đẩy, **Điểm nghẽn**). Chưa có khối này thì Agent ghi tóm tắt vào ô `Vấn đề / Insight trọng tâm` và trình bản đầy đủ khi Duyệt 01.
4. (0.10.0) Tab **03 Calendar** có thể thêm `Giờ đăng dự kiến`, `Múi giờ`, `Căn cứ giờ đăng`, `Phiên bản Strategy`; tab **01 Research** có thể thêm `Loại cơ hội`,
   `Nhiệm vụ Content`, `Hướng Content`, `Lý do ưu tiên`; tab **02 Strategy** có thể thêm nhãn `Hành trình khách hàng & điểm nghẽn` (cột nhãn như các ô khác).
   Tab **05 Distribution**: dặn học viên ghi **cả giờ** ở `Ngày đăng thực tế` (vd 2026-11-03 20:15) để Agent so sánh giờ đăng.
   Không cần tab "02b Kế hoạch đăng": khung kế hoạch = bảng PHẦN 2 của 02 Strategy + khung đã duyệt lưu trong workspace.
Sửa xong chạy mục 2 (kiểm tra file mẫu với plugin).

## Cập nhật sau này
- **Đổi giao diện / thêm cột ở file mẫu:** không cần sửa plugin. Đổi **tên** cột ID / trạng thái / duyệt hoặc giá trị dropdown trạng thái → sửa
  `references/schema.json` (và danh sách bảo vệ ở đầu `templates/apps-script.gs`), chạy `bash tests/run.sh`, phát hành plugin mới.
  Học viên dùng file cũ vẫn chạy được nhờ `sheet map`.
- **Sửa mã Apps Script:** cập nhật file mẫu cho người mới; người cũ dán lại mã vào **file đã kết nối lần đầu** và Triển khai → Quản lý triển khai →
  Sửa → **Phiên bản mới** (URL giữ nguyên). `sheet ping` hiện phiên bản mã đang chạy (v4).
