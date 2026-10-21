---
name: status
description: >-
  Xem nhanh tình hình kho Agent Content của brand — mỗi tab đang có gì, việc nào đang chờ người dùng duyệt, phiếu sản xuất nào thiếu tư liệu, bài nào đến hạn đo. Chỉ đọc. Dùng khi người dùng gõ /content-agent:status, hỏi "đang tới đâu rồi", "còn gì chờ duyệt", "tình hình content".
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*)
---

# Tình hình Agent Content

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Chỉ đọc, không ghi gì.

1. `sheet status`. Lỗi chưa có workspace → hướng dẫn `/content-agent:setup` hoặc hỏi brand để dùng `--ws`.
2. Nếu có Content chờ duyệt: `sheet get Calendar "Trạng thái Content=03. Chờ duyệt chữ|09. Chờ duyệt cuối" --cols "ID,Trạng thái Content,Kênh,Topic,Ngày đăng dự kiến"`.
3. Trả lời bằng tiếng Việt, gọn:
   - **Chờ bạn:** danh sách việc cần người dùng (duyệt gì, đăng gì, bổ sung tư liệu gì).
   - **Chờ agent:** việc agent làm tiếp được ngay.
   - **Kho:** một dòng mỗi nhóm (Research, Idea, Strategy/Lịch, Calendar theo trạng thái, Sản xuất, Đo lường).
   - Link file Sheets nếu `sheet info` có `sheet_url`.
4. Kết thúc bằng gợi ý một bước: "Gõ `/content-agent:start` để mình làm tiếp <việc ưu tiên nhất>."
