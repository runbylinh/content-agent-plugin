---
name: status
description: >-
  Xem nhanh tình hình Agent Content của brand trong kỳ đang làm — mỗi tab đang có gì, việc nào chờ người dùng duyệt, phiếu nào thiếu tư liệu, bài nào đến hạn đo; đồng bộ những mục người dùng đã tự duyệt trên Google Sheets. Dùng khi người dùng gõ /content-agent:status, hỏi "đang tới đâu rồi", "còn gì chờ duyệt", "tình hình content", "tôi duyệt trên sheet rồi".
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*)
---

# Tình hình Agent Content

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Chỉ đọc — ngoại trừ đồng bộ mục người dùng đã tự duyệt trên Sheets.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

1. `sheet status` (tự đồng bộ duyệt trên Sheets trước). Lỗi chưa có workspace → `/content-agent:setup` hoặc hỏi brand để dùng `--ws`.
   Báo lỗi đọc tab (⚠) → gợi ý `sheet check` / `/content-agent:setup kiểm tra`.
2. Có Content chờ duyệt: `sheet get Calendar "Trạng thái Content=Chờ duyệt chữ|Chờ duyệt cuối" --cols "Content ID,Trạng thái Content,Kênh chính,Chủ đề (Topic),Ngày đăng dự kiến"`.
3. Trả lời tiếng Việt, gọn:
   - **Chờ bạn:** duyệt gì, đăng gì, bổ sung tư liệu gì.
   - **Chờ agent:** việc agent làm tiếp được ngay.
   - **Kho:** một dòng mỗi nhóm (Brief, Research, Strategy, Calendar, Sản xuất, Đăng, Đo).
   - Kỳ đang làm (`sheet ky`) và link file Sheets (`sheet info`).
4. Kết thúc bằng một gợi ý: "Gõ `/content-agent:start` để mình làm tiếp <việc ưu tiên nhất>."
