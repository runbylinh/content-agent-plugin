---
name: setup
description: >-
  Cài Agent Content cho một brand — tạo workspace trên máy, nối file Google Sheets của kỳ (bản sao file mẫu RBL hoặc file người dùng đã có), kiểm tra cấu trúc file (tab, cột, dropdown) và ghi nhớ cột đã đổi tên, tạo 2 tab ẩn khi người dùng đồng ý, thêm file cho kỳ (tháng) mới, kiểm tra Claude in Chrome, nhập Business Context / Brand. Dùng khi người dùng gõ /content-agent:setup, nói "cài agent content", "thêm brand mới", "nối google sheet", "kết nối google sheets", "kiểm tra kết nối", "kiểm tra file sheet", "sang tháng mới", "tạo file tháng sau", hoặc khi lệnh sheet báo chưa có workspace / chưa có kỳ.
argument-hint: "[tên brand | kiểm tra | kỳ mới]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write, Edit
---

# Cài đặt & kết nối Agent Content

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet` (Windows: `bin/sheet.cmd`). Luôn nói tiếng Việt, ngắn, không dùng thuật ngữ lập trình với người dùng.
Đọc `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md` mục E. **Không bao giờ nhắc lại URL Web App hay mã kết nối trong câu trả lời.**
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

Nguyên tắc: **file Google Sheets là của người dùng.** Agent đọc và thích ứng; không tự tạo tab, đổi cột, đổi dropdown hay định dạng.
Ngoại lệ duy nhất: 2 tab ẩn `_Config`, `_Log duyệt` — chỉ tạo sau khi người dùng đồng ý. Mỗi kỳ (thường 1 tháng) là một file Sheets.

## A. Workspace trên máy
1. Có `content-studio.json` (thử `sheet info`) → bỏ qua, sang việc người dùng cần (B kiểm tra, C kỳ mới).
2. Chưa có → hỏi tên brand, gợi ý `~/Content-Studio/<ten-khong-dau>` → `sheet ws-init <thư-mục> --brand "<Tên>" --ky <YYMM của tháng làm>`.
   Workspace lúc này lưu thử trên máy, đúng cấu trúc file mẫu.
3. Chỉ muốn **thử / học**: workspace thử riêng `~/Content-Studio/thu-nghiem` → `sheet --ws <thư-mục> seed-demo` (khung mẫu: 1 Brief + 5 dòng Research minh hoạ
   mỗi nhóm kho, chỗ `[ ]` là chỗ điền dữ liệu thật). Không nạp khung mẫu vào workspace thật.

## B. Nối Google Sheets — mặc định: kết nối Google Sheets của Claude (không Apps Script)
Hướng dẫn từng bước, chờ người dùng làm xong từng bước:
1. **Bật kết nối (một lần cho tài khoản Claude):** kiểm tra phiên có công cụ `get_values` / `update_spreadsheet` của Google Sheets.
   Chưa có → nhờ người dùng: ô chat → **+ → Connectors → Google Sheets → Connect**, đăng nhập đúng tài khoản Google chứa file. Xong thử lại.
   Tài khoản không có Google Sheets trong Connectors → dùng cách dự phòng (B2).
2. **Tạo file:** mở link **tạo bản sao file mẫu** RBL (`…/copy`) → "Tạo bản sao" → đổi tên theo brand + tháng. File cũ theo mẫu cũng dùng được.
3. Người dùng dán **link file Sheets** vào chat → `sheet connect --google --sheet-url "<link>" --ky <YYMM>` (mặc định duyệt trên Sheets).
4. **Đọc file** theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` mục 1 (pull-plan → get_spreadsheet → get_values → `nhap/_doc-sheets.json` → `sheet pull`).
   Không đọc được (lỗi quyền) → file không thuộc tài khoản đã kết nối: nhờ người dùng kiểm tra đúng tài khoản Google.
5. `sheet check` → trình lại bằng lời thường:
   - **Sẵn sàng** — tab nào dùng được.
   - **Cần xử lý** — thiếu cột bắt buộc, sai tên… Lệnh có gợi ý "Có phải '<cột>'?" → hỏi người dùng xác nhận rồi `sheet map <Tab> "<cột chuẩn>" "<cột của bạn>"`
     (tab đổi tên: `sheet map <Tab> --tab "<tên tab>"`; giá trị dropdown: `sheet map-value`). Không chắc → hướng dẫn người dùng tự sửa trong Sheets.
   - **Gợi ý** — cột tuỳ chọn chưa có (không bắt buộc), tab chưa đọc.
6. **Tab ẩn:** `sheet init` (xem trước) → nói: "Mình cần tạo 2 tab ẩn _Config và _Log duyệt để lưu cấu hình và nhật ký duyệt — không đụng tab nào khác. Đồng ý chứ?"
   **Dừng, chờ trả lời.** Đồng ý → `sheet init --dong-y` → **push** (ket-noi-google.md mục 3).

### B2. Dự phòng: Apps Script (chỉ khi tài khoản không có kết nối Google Sheets)
File phải có menu **Content Agent** (mã `templates/apps-script.gs` gắn trong file mẫu). Menu **Content Agent → Kết nối Claude** → cấp quyền →
Tiện ích mở rộng → Apps Script → Triển khai → Ứng dụng web (Thực thi: Tôi · Quyền: Bất kỳ ai) → người dùng gửi URL `/exec`, mã kết nối, link file →
`sheet connect --url "<url>" --token "<mã>" --sheet-url "<link>" --ky <YYMM>` → làm tiếp từ bước 5 (không cần push).
**Không bao giờ nhắc lại URL Web App hay mã kết nối trong câu trả lời.**

## C. Sang kỳ (tháng) mới
1. Người dùng tạo bản sao **file mẫu trống** cho tháng mới (link `…/copy` — không nhân bản file tháng trước), đặt tên theo tháng.
2. `sheet ky add <YYMM> --sheet-url "<link file mới>"` → đọc file (pull) → `sheet check` → `sheet init` / `--dong-y` → push.
   (Chế độ Apps Script: trước đó, trong **file đã kết nối lần đầu**: menu Content Agent → **Cho phép Claude dùng file kỳ mới** → dán link file mới.)
3. Chuyển dòng còn dùng sang tháng mới: trình danh sách gợi ý — Insight đã kiểm chứng, Idea ưu tiên chưa làm
   (`sheet --ky <cũ> get Research "Trạng thái Research=Idea ưu tiên|Đã tổng hợp" --json`), bài chưa đăng (`sheet --ky <cũ> get Calendar --json`) — người dùng chọn →
   `sheet chuyen-ky --tu <cũ> --ids RS-…,CT-… --xac-nhan "<lời người dùng>"` → push. Bài đã đăng ở tháng cũ thì đo tiếp ở file tháng cũ.
   Chế độ kết nối: muốn đọc kỳ cũ thì `sheet --ky <cũ> pull-plan …` / `pull` cho kỳ đó.
Đổi qua lại: `sheet ky use <YYMM>`; đọc kỳ trước: `sheet --ky <YYMM> get Research …`.

## D. Thư mục Google Drive (không bắt buộc, chỉ chế độ Apps Script)
Trong file Sheets: menu **Content Agent → Tạo thư mục Google Drive cho brand** (01 Brand Kit, 02 Tư liệu, 03 Sản phẩm ảnh, 04 Sản phẩm video, 05 Nội dung dài;
link ghi vào _Config — Google Doc bản viết dài sẽ tự vào 05). Lưu link vào `content-studio.json` (`"drive_url"`) bằng Edit.

## E. Công cụ research
Thử liệt kê tab Claude in Chrome. Không có → giải thích: research mạng xã hội, Shopee, Maps cần extension Claude in Chrome và đăng nhập sẵn; không có vẫn
research được Google và Meta Ads Library (nếu có connector `ads_library_search`). Không chặn cài đặt — chỉ báo.

## F. Bối cảnh (không bắt buộc)
Hỏi có muốn nhập Business Context / Brand Guidelines không. Có file → đọc rồi điền `business.md` / `brand.md`. Trả lời nhanh → hỏi một lượt các mục
của business.md. Thêm người duyệt mặc định: Edit `content-studio.json` → `"nguoi_duyet": "<tên>"`.
Chế độ duyệt (`sheet che-do-duyet`): kết nối Google Sheets mặc định **trên Sheets** — giải thích: "Khi mình trình kế hoạch / bài viết, bạn mở file Sheets, chọn **Đã duyệt** ở cột trạng thái duyệt của dòng đó rồi nhắn mình 'duyệt rồi' — mình đọc lại file và làm tiếp. Cách này bảo đảm chỉ bạn duyệt được." Người dùng muốn duyệt bằng lời trong chat → `sheet che-do-duyet chat` (nói rõ: khi đó agent ghi duyệt theo lời bạn, không có khoá ở file). Chế độ Apps Script: hỏi chat (mặc định) hay trên Sheets.
Hỏi thêm: "Bản viết dài lưu thế nào — trong ô của Sheets, Google Doc, hay mỗi lần hỏi?" → `"luu_ban_viet": "o" | "doc" | "hoi"` (mặc định hỏi).

## G. Kết thúc
`sheet ping`, `sheet status`. Báo: workspace ở đâu, kỳ đang làm, file Sheets nào, Chrome sẵn sàng chưa, bước tiếp: `/content-agent:start`.
