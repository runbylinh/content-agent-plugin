---
name: setup
description: >-
  Cài Agent Content cho một brand — tạo workspace trên máy, nối file Google Sheets của kỳ (bản sao file mẫu RBL hoặc file người dùng đã có), kiểm tra cấu trúc file (tab, cột, dropdown) và ghi nhớ cột đã đổi tên, tạo 2 tab ẩn khi người dùng đồng ý, thêm file cho kỳ (tháng) mới, kiểm tra Claude in Chrome, nhập Business Context / Brand. Dùng khi người dùng gõ /content-agent:setup, nói "cài agent content", "thêm brand mới", "nối google sheet", "kiểm tra kết nối", "kiểm tra file sheet", "sang tháng mới", "tạo file tháng sau", hoặc khi lệnh sheet báo chưa có workspace / chưa có kỳ.
argument-hint: "[tên brand | kiểm tra | kỳ mới]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write, Edit
---

# Cài đặt & kết nối Agent Content

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet` (Windows: `bin/sheet.cmd`). Luôn nói tiếng Việt, ngắn, không dùng thuật ngữ lập trình với người dùng.
Đọc `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md` mục E. **Không bao giờ nhắc lại URL Web App hay mã kết nối trong câu trả lời.**

Nguyên tắc: **file Google Sheets là của người dùng.** Agent đọc và thích ứng; không tự tạo tab, đổi cột, đổi dropdown hay định dạng.
Ngoại lệ duy nhất: 2 tab ẩn `_Config`, `_Log duyệt` — chỉ tạo sau khi người dùng đồng ý. Mỗi kỳ (thường 1 tháng) là một file Sheets.

## A. Workspace trên máy
1. Có `content-studio.json` (thử `sheet info`) → bỏ qua, sang việc người dùng cần (B kiểm tra, C kỳ mới).
2. Chưa có → hỏi tên brand, gợi ý `~/Content-Studio/<ten-khong-dau>` → `sheet ws-init <thư-mục> --brand "<Tên>" --ky <YYMM của tháng làm>`.
   Workspace lúc này lưu thử trên máy, đúng cấu trúc file mẫu.
3. Chỉ muốn **thử / học**: workspace thử riêng `~/Content-Studio/thu-nghiem` → `sheet --ws <thư-mục> seed-demo` (khung mẫu: 1 Brief + 5 dòng Research minh hoạ
   mỗi nhóm kho, chỗ `[ ]` là chỗ điền dữ liệu thật). Không nạp khung mẫu vào workspace thật.

## B. Nối Google Sheets (một lần)
Hướng dẫn từng bước, chờ người dùng làm xong từng bước:
1. Tạo file: mở link **tạo bản sao file mẫu** RBL đã phát (`…/copy`) → "Tạo bản sao". Người dùng đã có file riêng theo mẫu cũng dùng được.
2. Trong file: menu **Content Agent → Kết nối Claude** (chưa thấy menu → tải lại trang; lần đầu Google hỏi cấp quyền — chọn tài khoản, "Nâng cao", "Đi tới…").
3. Làm theo hộp thoại: Triển khai → Tùy chọn triển khai mới → Ứng dụng web → Thực thi: Tôi → Quyền: Bất kỳ ai → Triển khai.
4. Gửi vào chat: **URL ứng dụng web** (…/exec), **mã kết nối**, **link file Sheets**.
Rồi: `sheet connect --url "<url>" --token "<mã>" --sheet-url "<link file>" --ky <YYMM>`.
Lệnh chỉ đọc và in **báo cáo kiểm tra cấu trúc**. Trình lại cho người dùng bằng lời thường:
- **Sẵn sàng** — tab nào dùng được.
- **Cần xử lý** — ví dụ thiếu cột bắt buộc, dropdown thiếu giá trị. Lệnh có gợi ý "Có phải '<cột>'?" → hỏi người dùng xác nhận đúng cột đó, rồi
  `sheet map <Tab> "<cột chuẩn>" "<cột của bạn>"` (tab đổi tên: `sheet map <Tab> --tab "<tên tab>"`; giá trị dropdown đổi tên: `sheet map-value`).
  Hai cột cùng nghĩa (ví dụ hai cột "trạng thái") → **hỏi**, không tự đoán. Không chắc → hướng dẫn người dùng tự sửa trong Sheets.
- **Cột riêng** — người dùng tự thêm: giữ nguyên, agent đọc được.
- **Gợi ý** — ví dụ thêm cột `Distribution ID` ở 06 Performance; chỉ gợi ý, người dùng tự thêm nếu muốn.
Chạy lại `sheet check` sau mỗi lần ánh xạ cho tới khi "file dùng được".
5. Tab ẩn: `sheet init` (xem trước) → nói: "Mình cần tạo 2 tab ẩn _Config và _Log duyệt để lưu cấu hình và nhật ký duyệt — không đụng tab nào khác. Đồng ý chứ?"
   **Dừng, chờ trả lời.** Đồng ý → `sheet init --dong-y`.
Lỗi "trả về trang HTML" → thường chọn quyền "Chỉ mình tôi" hoặc dán sai link; hướng dẫn triển khai lại. Lỗi "File này chưa được cho phép" → xem C.

## C. Sang kỳ (tháng) mới
1. Người dùng tạo bản sao **file mẫu trống** cho tháng mới (link `…/copy` — không nhân bản file tháng trước), đặt tên theo tháng, ví dụ "RBL | Content [Khách hàng] – T11/26".
2. Trong **file đã kết nối lần đầu**: menu Content Agent → **Cho phép Claude dùng file kỳ mới** → dán link file mới. (Không phải triển khai lại.)
3. `sheet ky add <YYMM> --sheet-url "<link file mới>"` → đọc báo cáo kiểm tra như B.4 → `sheet init` / `--dong-y` cho file mới.
4. Chuyển dòng còn dùng sang tháng mới (theo tab 00 Hướng dẫn): trình danh sách gợi ý — Insight đã kiểm chứng, Idea ưu tiên chưa làm
   (`sheet --ky <cũ> get Research "Trạng thái Research=Idea ưu tiên|Đã tổng hợp" --json`), bài chưa đăng (`sheet --ky <cũ> get Calendar --json`) — người dùng chọn →
   `sheet chuyen-ky --tu <cũ> --ids RS-…,CT-… --xac-nhan "<lời người dùng>"` (giữ ID cũ, ghi "Chuyển từ T10/26", bài nhận Strategy ID tháng mới, phiếu việc đi kèm).
   Bài đã đăng ở tháng cũ thì đo tiếp ở file tháng cũ (`sheet --ky <cũ> add Performance …`).
Đổi qua lại: `sheet ky use <YYMM>`; đọc kỳ trước: `sheet --ky <YYMM> get Research …`. Research, Idea chưa dùng, kết quả tháng trước vẫn đọc được để lập Strategy mới.

## D. Thư mục Google Drive (không bắt buộc)
Trong file Sheets: menu **Content Agent → Tạo thư mục Google Drive cho brand** (01 Brand Kit, 02 Tư liệu, 03 Sản phẩm ảnh, 04 Sản phẩm video, 05 Nội dung dài;
link ghi vào _Config — Google Doc bản viết dài sẽ tự vào 05). Lưu link vào `content-studio.json` (`"drive_url"`) bằng Edit.

## E. Công cụ research
Thử liệt kê tab Claude in Chrome. Không có → giải thích: research mạng xã hội, Shopee, Maps cần extension Claude in Chrome và đăng nhập sẵn; không có vẫn
research được Google và Meta Ads Library (nếu có connector `ads_library_search`). Không chặn cài đặt — chỉ báo.

## F. Bối cảnh (không bắt buộc)
Hỏi có muốn nhập Business Context / Brand Guidelines không. Có file → đọc rồi điền `business.md` / `brand.md`. Trả lời nhanh → hỏi một lượt các mục
của business.md. Thêm người duyệt mặc định: Edit `content-studio.json` → `"nguoi_duyet": "<tên>"`.
Hỏi: "Bạn muốn duyệt qua chat (mặc định), hay chỉ chấp nhận duyệt bạn tự chọn trên Google Sheets (chặt hơn — agent không thể tự duyệt)?" → `sheet che-do-duyet chat|tren-sheet`.
Hỏi thêm: "Bản viết dài lưu thế nào — trong ô của Sheets, Google Doc, hay mỗi lần hỏi?" → `"luu_ban_viet": "o" | "doc" | "hoi"` (mặc định hỏi).

## G. Kết thúc
`sheet ping`, `sheet status`. Báo: workspace ở đâu, kỳ đang làm, file Sheets nào, Chrome sẵn sàng chưa, bước tiếp: `/content-agent:start`.
