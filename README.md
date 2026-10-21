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
| `/content-agent:research` | Brief → Nhánh 1 Insight khách hàng + Nhánh 2 cách thị trường triển khai Content → 3 kho: Insight, Thư viện Content, Cơ hội & Idea | Xác nhận phạm vi · chọn Idea ưu tiên |
| `/content-agent:strategy` | Mục tiêu, nhóm khách, hệ thống kênh, Content Pillar, thông điệp & phễu (tiếp nối Research / chạy riêng / điều chỉnh) | **Duyệt 01** |
| `/content-agent:calendar` | Chọn Idea trong kỳ, chuỗi, Content gốc + kế hoạch tái định dạng, phân bổ, lịch đăng | **Duyệt 02** (toàn bộ hoặc từng nhóm) |
| `/content-agent:write` | Viết theo Calendar hoặc bài riêng: bài viết, caption, kịch bản, carousel; tái định dạng; Brief ảnh/video; QA | **Duyệt 03** |
| `/content-agent:produce` | Phiếu sản xuất, giao Image/Video, QA | **Duyệt 04** |
| `/content-agent:track` | Ghi đã đăng, đo 48h/7 ngày, đề xuất cải tiến | — |
| `/content-agent:setup` | Cài cho brand mới | — |

## Cấu trúc
```
skills/       9 lệnh (chạy trong cuộc trò chuyện, dừng được để hỏi duyệt)
agents/       research-insight (Nhánh 1), research-content (Nhánh 2), writer, content-qa, tracking (subagent)
references/   nguyên tắc, brief, research (tổng quan, 2 nhánh, xử lý dữ liệu), loc-idea, chien-luoc, ke-hoach, viet-bai, kenh-format, content-package, do-luong, trang-thai, schema.json
bin/sheet     cổng đọc ghi kho DUY NHẤT — cấp ID, kiểm tra cột, chặn chuyển trạng thái sai, giữ 4 điểm duyệt, ghi Log_duyet
templates/    apps-script.gs (gắn vào Google Sheets mẫu), mẫu workspace (business.md, brand.md, CLAUDE.md)
```

## Dữ liệu
Mỗi brand một workspace trên máy (`~/Content-Studio/<brand>/content-studio.json`) và một file Google Sheets riêng: 00 Config · 01 Research (Brief, Dữ liệu gốc, Kho Insight, Thư viện Content, Cơ hội & Idea) · 02 Strategy (Tổng quan, Hệ thống kênh, Content Pillar) · 03 Calendar (Phiên bản, Content Calendar) · 04 Production (Bản viết, Phiếu sản xuất) · 05 Distribution · 06 Performance · 07 Log duyệt.
Chưa nối Sheets thì dữ liệu nằm ở `data/` của workspace (để thử).
Link Web App và mã kết nối chỉ lưu ở `content-studio.json` trên máy người dùng — không chia sẻ file đó.

## Phát triển
- Đổi cột / trạng thái: sửa `references/schema.json`, tăng `schema_version`. `sheet init` / `sheet connect` tự bổ sung cột và tab mới,
  không xoá dữ liệu cũ.
- Bộ dữ liệu mẫu: `bin/sheet --ws <workspace-trống> seed-demo second-story`.
- Thử nhanh không cần Google: `bin/sheet ws-init /tmp/thu --brand Thu` rồi `CONTENT_STUDIO=/tmp/thu bin/sheet status`.
- Tăng version ở cả `plugin.json` và `marketplace.json` khi phát hành.
