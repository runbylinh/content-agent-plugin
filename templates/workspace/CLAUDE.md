# Workspace Agent Content — {{BRAND}}

Thư mục này là workspace của brand **{{BRAND}}** cho plugin `content-agent`.

- Dữ liệu nằm trong Google Sheets (hoặc thư mục `data/` khi chạy local) — đọc ghi **chỉ qua lệnh `sheet`**.
- `business.md`, `brand.md`: bối cảnh doanh nghiệp và thương hiệu (không bắt buộc, không phải bằng chứng research).
- `nhap/`: bản nháp, dữ liệu thô tạm khi research, file nội bộ người dùng đưa vào (inbox, CRM export…).
- Bắt đầu bằng `/content-agent:start`. Xem việc đang chờ: `/content-agent:status`.

Quy tắc: luôn nói tiếng Việt; không vượt điểm duyệt khi người dùng chưa đồng ý trong chat;
không in ra link Web App hay token trong `content-studio.json`.
