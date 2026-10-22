# Workspace Agent Content — {{BRAND}}

Thư mục này là workspace của brand **{{BRAND}}** cho plugin `content-agent`.

- Dữ liệu nằm trong Google Sheets — **mỗi tháng (kỳ) một file** (`sheet ky` xem các kỳ; khi chạy thử: thư mục `data/<kỳ>/`). Đọc ghi **chỉ qua lệnh `sheet`**.
- File Sheets là của người dùng: không tự tạo tab, đổi cột, đổi dropdown. Lệnh báo lỗi cấu trúc → `sheet check` và hỏi người dùng.
- `business.md`, `brand.md`: bối cảnh doanh nghiệp và thương hiệu (không bắt buộc, không phải bằng chứng research).
- `nhap/`: bản nháp, dữ liệu thô tạm khi research, file nội bộ người dùng đưa vào (inbox, CRM export…).
- Bắt đầu bằng `/content-agent:start`. Xem việc đang chờ: `/content-agent:status`.

Quy tắc: luôn nói tiếng Việt; không vượt điểm duyệt khi người dùng chưa đồng ý trong chat;
không in ra link Web App hay token trong `content-studio.json`.
