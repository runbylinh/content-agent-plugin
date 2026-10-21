# Dựng file Google Sheets template (làm 1 lần, bởi RBL)

Mục tiêu: một file Sheets gốc trong Drive của RBL, có sẵn mã Apps Script. Học viên chỉ cần bấm link "tạo bản sao".

## 1. Tạo file gốc
1. Đăng nhập tài khoản Google của RBL (nên dùng tài khoản thương hiệu, không phải tài khoản cá nhân — link copy hiện tên chủ sở hữu).
2. Tạo Google Sheets mới, đặt tên: `Content System – Template (RBL)`.
3. Menu **Tiện ích mở rộng → Apps Script**. Xoá nội dung `Code.gs`, dán toàn bộ `templates/apps-script.gs`. Đặt tên dự án `Content Agent`. Lưu.
4. Quay lại Sheets, tải lại trang → menu **Content Agent** xuất hiện.

## 2. Tạo sẵn tab và cột (để file mẫu đẹp ngay khi copy)
Cách nhanh nhất: kết nối file gốc với một workspace thử, lệnh `sheet connect` sẽ tự tạo 13 tab, cột, dropdown.
1. Trong file gốc: Content Agent → Kết nối Claude → triển khai Web App (Thực thi: Tôi · Quyền: Bất kỳ ai) → copy URL + mã.
2. Trên máy: `bin/sheet ws-init /tmp/template-rbl --brand "Template"` rồi
   `CONTENT_STUDIO=/tmp/template-rbl bin/sheet connect --url "<URL>" --token "<mã>"`.
3. Kiểm tra file gốc đã có đủ 13 tab. **Xoá các dòng dữ liệu** trong tab `Config` (giữ dòng tiêu đề) để học viên bắt đầu sạch.
4. Trong Apps Script: **Triển khai → Quản lý triển khai → Lưu trữ (archive)** bản triển khai vừa tạo, và menu Content Agent →
   **Đổi mã kết nối** — để bản sao của học viên không dùng chung mã/URL với file gốc. (Bản sao luôn có Script Properties riêng và
   phải tự triển khai Web App của mình.)

## 3. Phát link cho học viên
1. Chia sẻ file gốc: **Bất kỳ ai có đường liên kết — Người xem**.
2. Lấy link dạng `https://docs.google.com/spreadsheets/d/<ID>/edit`, đổi `/edit…` thành **`/copy`**:
   `https://docs.google.com/spreadsheets/d/<ID>/copy`
3. Gửi link `/copy` này cho học viên (ghi vào tài liệu khoá học). Bấm vào là Google hỏi "Tạo bản sao?" — bản sao nằm trong Drive của học viên,
   mã Apps Script được copy theo.

## 4. Học viên làm (đã có trong skill setup)
Tạo bản sao → Content Agent → Kết nối Claude → triển khai Web App → dán URL + mã vào `/content-agent:setup`.

## Cập nhật template sau này
- Thêm cột/tab: sửa `references/schema.json` (tăng `schema_version`), phát hành plugin mới. File của học viên tự được bổ sung khi họ chạy
  `sheet init` (skill setup / start sẽ nhắc). Không cần học viên copy lại template.
- Sửa mã Apps Script: cập nhật file gốc cho người mới; người cũ phải dán lại mã và **triển khai phiên bản mới** (Quản lý triển khai → Sửa → Phiên bản mới).
  Hạn chế sửa mã — mã chỉ làm đọc/ghi, quy tắc nghiệp vụ nằm ở plugin.
