---
name: setup
description: >-
  Cài Agent Content lần đầu cho một brand — tạo workspace trên máy, nối file Google Sheets riêng (bản sao từ template RBL qua Apps Script), tạo thư mục Drive, kiểm tra Claude in Chrome, nhập Business Context / Brand Guidelines nếu có. Dùng khi người dùng gõ /content-agent:setup, nói "cài agent content", "thêm brand mới", "nối google sheet", hoặc khi lệnh sheet báo chưa có workspace.
argument-hint: "[tên brand]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write, Edit
---

# Cài đặt Agent Content cho một brand

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet` (Windows: `${CLAUDE_PLUGIN_ROOT}/bin/sheet.cmd`). Luôn nói tiếng Việt, ngắn gọn.
Đọc `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md` mục E trước khi làm.

## Bước 1 — Workspace trên máy
1. Hỏi tên brand (nếu chưa có trong lời gọi). Gợi ý thư mục `~/Content-Studio/<ten-brand-khong-dau>`.
2. Đã có workspace (có `content-studio.json`) → `sheet info`, hỏi muốn sửa gì, bỏ qua bước tạo.
3. Chưa có → `sheet ws-init <thư-mục> --brand "<Tên brand>"`. Lệnh tạo: `content-studio.json`, `business.md`, `brand.md`,
   `CLAUDE.md`, `nhap/`, và kho local `data/` (dùng được ngay để thử).
4. Chỉ muốn **thử / học** trước? Đề xuất tạo workspace mẫu riêng (`~/Content-Studio/second-story-mau`) rồi
   `sheet --ws <thư-mục> seed-demo second-story` — nạp kho Research Second Story (quét 22/09/2026) để chạy thử strategy → calendar → write
   ngay, không cần research. Không nạp mẫu vào workspace thật.
5. Nhắc: các lần sau mở Claude Code tại thư mục này (hoặc nói tên brand để agent cd vào).

## Bước 2 — Nối Google Sheets (khuyên làm; bỏ qua được nếu chỉ thử)
Hướng dẫn người dùng, từng bước, chờ họ làm xong:
1. Mở **link tạo bản sao template** RBL đã phát (dạng `https://docs.google.com/spreadsheets/d/<ID>/copy`) → "Tạo bản sao".
   Chưa có link → hỏi giảng viên/RBL. (Người dựng template: xem `${CLAUDE_PLUGIN_ROOT}/HUONG-DAN-TEMPLATE.md`.)
2. Trong file vừa copy: menu **Content Agent → Kết nối Claude**. (Menu chưa hiện → tải lại trang; lần đầu Google hỏi cấp quyền.)
3. Làm theo 4 bước trong hộp thoại: Triển khai → Tùy chọn triển khai mới → Ứng dụng web → Thực thi: Tôi → Quyền: Bất kỳ ai → Triển khai.
4. Dán vào chat: **URL ứng dụng web** (…/exec) và **Mã kết nối**.
Rồi chạy: `sheet connect --url "<url>" --token "<mã>" --sheet-url "<link file Sheets nếu có>"`.
- OK → lệnh tự tạo đủ các tab (00 Config, 01 Research · …, 02 Strategy · …, 03 Calendar …, 04 Production · …, 05 Distribution, 06 Performance, 07 Log duyệt), cột, dropdown trạng thái.
- Lỗi "trả về trang HTML" → thường do chọn quyền "Chỉ mình tôi" hoặc dán link sai; hướng dẫn triển khai lại.
- **Không nhắc lại URL hay mã trong câu trả lời.** Không ghi chúng vào file nào khác.
Dữ liệu đã có trong kho local mà muốn chuyển lên Sheets → nói với người dùng là chưa hỗ trợ tự chuyển; nên nối Sheets trước khi research thật.

## Bước 3 — Thư mục Google Drive
Trong file Sheets: menu **Content Agent → Tạo thư mục Google Drive cho brand** (tạo sẵn 01 Brand Kit, 02 Tư liệu, 03 Sản phẩm ảnh,
04 Sản phẩm video, 05 Nội dung dài, link ghi vào tab Config). Hỏi link thư mục rồi lưu: `sheet connect` không cần chạy lại —
dùng Edit để thêm `"drive_url": "<link>"` vào `content-studio.json`.

## Bước 4 — Kiểm tra công cụ research
- **Claude in Chrome**: thử gọi công cụ liệt kê tab của Claude in Chrome. Không có → giải thích: research mạng xã hội cần cài extension
  Claude in Chrome và đăng nhập sẵn Facebook/TikTok; vẫn có thể research Google và Meta Ads Library mà không cần.
- **Meta Ads Library**: có công cụ `ads_library_search` thì báo dùng được cho Nhánh 4.
Không chặn cài đặt nếu thiếu — chỉ báo.

## Bước 5 — Bối cảnh (không bắt buộc)
Hỏi: "Có muốn nhập Business Context và Brand Guidelines bây giờ không? Không có vẫn chạy được, agent sẽ đánh dấu những kết luận chưa xác nhận."
- Có file sẵn → đọc rồi điền vào `business.md` / `brand.md` theo mẫu.
- Muốn trả lời nhanh → hỏi các mục của business.md (mục tiêu, sản phẩm ưu tiên, khách hàng, kênh hiện có, kết quả content, nguồn lực, giới hạn) trong một lượt, điền file.
- Đưa link Brand Kit trên Drive vào `brand.md` mục Brand Kit.

## Bước 6 — Kết thúc
`sheet ping` và `sheet status`. Báo ngắn: workspace ở đâu, đang lưu ở đâu (local / Google Sheets), Chrome sẵn sàng chưa,
bước tiếp theo: `/content-agent:start`.
