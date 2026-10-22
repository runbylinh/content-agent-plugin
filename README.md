# Agent Content — plugin Claude Code của Run By Linh

Agent 01 trong hệ thống 3 Agent Content A–Z: **Research → Insight & Idea → Content Strategy → Content Calendar → Viết nội dung gốc →
Tái định dạng đa kênh → Điều phối Agent Image / Agent Video → Đo lường & cải tiến.** Thiết kế gốc: `content-agent/00-HE-THONG-CHOT.md`.

## Cài đặt (học viên)
Cần: Claude Desktop (tab Code) hoặc Claude Code; Python 3 (Mac có sẵn; Windows cài từ python.org);
Chrome + extension **Claude in Chrome** đã đăng nhập Facebook/TikTok (để research mạng xã hội); tài khoản Google.

```
/plugin marketplace add <repo-hoặc-thư-mục-plugin>
/plugin install content-agent@rbl-content-dev
```
Rồi: `/content-agent:setup` — tạo workspace cho brand, nối file Google Sheets riêng (bản sao từ template RBL).

## Các lệnh
| Lệnh | Việc | Điểm dừng |
|---|---|---|
| `/content-agent:start` | Bộ điều phối — đọc tình hình, làm bước tiếp theo | — |
| `/content-agent:status` | Việc đang chờ ai | — |
| `/content-agent:research` | Brief → Nhánh 1 Insight khách hàng + Nhánh 2 cách thị trường triển khai Content → tab 01 Research: Insight khách hàng, Content tham khảo, Cơ hội & Idea. Chế độ `kenh-tiktok`: nghiên cứu sâu một/vài kênh TikTok → định hướng kênh, thư viện cấu trúc kịch bản, hướng áp dụng, Idea, kịch bản | Xác nhận phạm vi · chọn Idea ưu tiên |
| `/content-agent:content-reference` | Gửi video / link / transcript tham khảo → phân tích Hook, cấu trúc, nhịp, CTA → đối chiếu thương hiệu → research bổ sung có chọn lọc → 2–3 hướng hoặc nhiều Idea → viết kịch bản/bài/carousel mới | Chọn hướng · **Duyệt 03** |
| `/content-agent:strategy` | Mục tiêu, nhóm khách, hệ thống kênh, Content Pillar, thông điệp & phễu (tiếp nối Research / chạy riêng / điều chỉnh) | **Duyệt 01** |
| `/content-agent:calendar` | Chọn Idea trong kỳ, chuỗi, Content gốc + kế hoạch tái định dạng, phân bổ, lịch đăng | **Duyệt 02** (toàn bộ hoặc từng nhóm) |
| `/content-agent:write` | Viết theo Calendar hoặc bài riêng: bài viết, caption, kịch bản, carousel; tái định dạng; Brief ảnh/video; QA | **Duyệt 03** |
| `/content-agent:produce` | Phiếu việc ảnh/video, giao Agent Ảnh/Video, QA | **Duyệt 04** |
| `/content-agent:track` | Ghi từng lần đăng, đo 48h/7 ngày, đề xuất cải tiến | — |
| `/content-agent:setup` | Cài cho brand mới, nối & kiểm tra file Sheets, sang tháng mới | Đồng ý tạo 2 tab ẩn |

## Nói với Agent bằng lời thường (ví dụ)
- *(gửi kèm file MP4)* "Phân tích video này giúp tôi. Tôi thích cách họ mở đầu." → chỉ phân tích, lưu vào Content tham khảo.
- *(gửi kèm file MP4)* "Video này hay, nghiên cứu thêm những gì cần và đề xuất 3 góc cho thương hiệu tôi rồi viết kịch bản." → phân tích → research có chọn lọc → 3 hướng → bạn chọn → kịch bản → Duyệt 03.
- "Chuyển video này thành carousel 7 trang cho Instagram." · "Tạo 5 Idea từ video tôi gửi."
- *(đang mở TikTok trong Chrome)* "Nghiên cứu kênh TikTok này. Họ làm nội dung theo hướng nào, video nào nổi bật, thường dùng cấu trúc kịch bản gì? Đối chiếu với thương hiệu tôi, gợi ý 5 kịch bản và viết chi tiết những cái tôi chọn."
- "So sánh kênh @a và @b." · "Phân tích kênh TikTok của mình xem nên cải thiện gì." · "Chỉ bóc cấu trúc kịch bản của kênh này."
- "Lên lịch content tháng 11." · "Viết bài CT-2611-004." · "Sang tháng mới rồi, chuyển các Idea chưa làm sang file mới."

## Cấu trúc
```
skills/       9 lệnh (chạy trong cuộc trò chuyện, dừng được để hỏi duyệt)
agents/       research-insight (Nhánh 1), research-content (Nhánh 2), writer, content-qa, tracking (subagent)
references/   nguyên tắc, brief, research (tổng quan, 2 nhánh, xử lý dữ liệu), loc-idea, chien-luoc, ke-hoach, viet-bai, kenh-format, content-package, do-luong, trang-thai, schema.json
bin/video     đọc file video tham khảo: thông tin, lời thoại có mốc thời gian, khung hình, nhịp cắt (dùng FFmpeg + bộ chép lời của runtime video-edit)
bin/sheet     cổng đọc ghi DUY NHẤT (bin/sheetlib/) — tìm cột theo tên, cấp ID, chặn chuyển trạng thái sai, giữ 4 điểm duyệt, ghi _Log duyệt
tests/        run.sh (quy trình & Sheets) · video.sh (đọc video) — chạy: bash tests/run.sh && bash tests/video.sh
templates/    apps-script.gs (gắn vào Google Sheets mẫu), mẫu workspace (business.md, brand.md, CLAUDE.md)
```

## Dữ liệu
Mỗi brand một workspace trên máy (`~/Content-Studio/<brand>/content-studio.json`). **Mỗi kỳ (tháng) một file Google Sheets** theo mẫu RBL — 8 tab, tiêu đề cột ở dòng 3:
00 Hướng dẫn · 00 Research Brief · 01 Research (Nhóm kho: Insight khách hàng / Content tham khảo / Cơ hội & Idea) · 02 Strategy (biểu mẫu + bảng Pillar × Kênh) ·
03 Calendar · 04 Production (mỗi dòng một phiếu việc, gồm cả phiếu viết) · 05 Distribution (mỗi lần đăng một dòng) · 06 Performance;
cộng 2 tab ẩn `_Config`, `_Log duyệt` (chỉ tạo khi người dùng đồng ý). Chi tiết: `references/trang-thai.md`.

- File Sheets là của người dùng: plugin **tìm cột theo tên**, giữ công thức, dropdown, định dạng; không tự tạo tab hay đổi cột.
  Thêm cột / đổi chỗ cột không sao; đổi tên cột → `sheet check` gợi ý, `sheet map` ghi nhớ; cột riêng được giữ nguyên.
- Duyệt: qua chat (`sheet approve` + lời xác nhận) **hoặc** người dùng tự chọn "Đã duyệt" trong Sheets (`sheet sync`). Apps Script chặn mọi đường ghi
  khác vào cột duyệt.
- Chưa nối Sheets thì dữ liệu nằm ở `data/<kỳ>/` của workspace, mô phỏng đúng file mẫu (để thử).
- Link Web App và mã kết nối chỉ lưu ở `content-studio.json` trên máy người dùng — không chia sẻ file đó.

## Phát triển
- Cấu trúc chuẩn ở `references/schema.json` (tên tab, cột, dropdown, chuyển bước, điểm duyệt, cột được bảo vệ). Đổi file mẫu → sửa schema +
  danh sách bảo vệ trong `templates/apps-script.gs`, chạy `bash tests/run.sh`.
- Khung mẫu để thử / dạy: `bin/sheet --ws <workspace-trống> seed-demo` (dòng minh hoạ, chỗ `[ ]` để điền).
- Thử nhanh không cần Google: `bin/sheet ws-init /tmp/thu --brand Thu` rồi `CONTENT_STUDIO=/tmp/thu bin/sheet status`. Kiểm thử: `bash tests/run.sh`.
- Tăng version ở cả `plugin.json` và `marketplace.json` khi phát hành.
