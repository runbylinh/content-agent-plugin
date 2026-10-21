---
name: produce
description: >-
  Điều phối sản xuất — tạo phiếu sản xuất (Content Package) cho các bài đã duyệt chữ, giao Agent Image (ảnh, carousel, thumbnail) và Agent Video (plugin video-edit), theo dõi trạng thái từng phiếu, xử lý thiếu tư liệu và vòng sửa (tối đa 2 lượt), rồi trình Duyệt 04 sản phẩm cuối. Dùng khi người dùng gõ /content-agent:produce, nói "giao sản xuất", "làm ảnh/carousel cho CT-…", "dựng video CT-…", "duyệt sản phẩm cuối", "phiếu sản xuất tới đâu rồi".
argument-hint: "[CT-ID]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Sản xuất → DUYỆT 04

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `content-package.md` (F),
`trang-thai.md`. Luôn nói tiếng Việt. Agent Content **không** tự thiết kế ảnh hay dựng video.

## Bước 1 — Tạo phiếu
`sheet get Calendar "Trạng thái Content=05. Đã duyệt chữ" --json`. Với mỗi Content có Loại sản xuất ≠ Chỉ chữ:
- Đọc bản viết đã duyệt: `sheet show CT-xxx --tab Ban_viet` (Brief ảnh / Brief video, nội dung từng trang, kịch bản, tư liệu).
- Cần ảnh → `sheet add Production --json '{"Content ID":"CT-xxx","Agent":"Image","Loại việc":"...","Thông số đầu ra":"...","Brief":"<Brief ảnh>",
  "Nội dung chữ trên sản phẩm":"<chữ đã duyệt>","Tư liệu":"<link>","Tư liệu còn thiếu":"...","Hạn hoàn thành":"..."}'`
- Cần video → tương tự với `"Agent":"Video"` và Brief Video. Ảnh + video → 2 phiếu.
- Thiếu tư liệu thật → `sheet move PT-… "Thiếu tư liệu"`, hỏi người dùng bổ sung (link Drive hoặc file vào `nhap/`) hoặc xác nhận phương án thay thế.
Rồi `sheet move CT-xxx "06. Chờ sản xuất"`.

## Bước 2 — Giao việc
**Ảnh (Agent Image):** kiểm tra có plugin Agent Image (skill/subagent có tên chứa `image-agent`). Có → giao kèm Production Task ID và đường
dẫn workspace. **Chưa có** → báo người dùng: phiếu đã sẵn trong Sheets (Brief đủ để designer làm tay hoặc dùng công cụ khác); khi có file,
gửi link để ghi vào phiếu. Plugin `video-edit` có skill `carousel` chuyển video thành carousel — chỉ gợi ý khi phù hợp.
**Video (Agent Video = plugin `video-edit`):** hỏi "Dựng CT-xxx-TT ngay ở đây hay để phiên khác?".
- Ngay: cần footage. Ghi `Kịch bản video` của Bản viết ra `nhap/<CT>-script.md`, rồi gọi skill `video-edit:edit-video` với brief map theo `content-package.md` D
  (platform, length, style, goal, script, đường dẫn footage). Chưa cài `video-edit` → hướng dẫn cài (`/plugin install video-edit@rbl-tools`).
- Để sau: giữ phiếu `Chờ nhận việc`; dặn người dùng lần sau gõ `/content-agent:produce CT-xxx-TT`.
Khi agent sản xuất nhận việc: `sheet move PT-… "Đang thực hiện"`, `sheet move CT-xxx "07. Đang sản xuất"`.

## Bước 3 — Nhận kết quả và QA
File về (link Drive hoặc đường dẫn): `sheet update PT-… "Link file=<link>"`, `sheet move PT-… "Đã xuất bản thử"`.
Kiểm tra theo Brief: đúng chữ đã duyệt (không tự đổi), đúng tỷ lệ/kích thước, đủ phiên bản, đúng brand. Video thì dựa trên báo cáo `video-qa`.
- Đạt → `sheet move PT-… "Đạt QA"` → `"Hoàn thành"`.
- Chưa đạt → `sheet move PT-… "Cần chỉnh sửa"` kèm ghi chú cụ thể, giao lại agent sản xuất. **Tối đa 2 lượt** — lượt thứ 3 lệnh tự chuyển
  "Dừng - chờ quyết định": hỏi người phụ trách chấp nhận (`--gate SX --decision duyet`) hay cho sửa thêm (`--decision sua`).
Mọi phiếu của Content đều Hoàn thành → `sheet move CT-xxx "08. QA"` → `"09. Chờ duyệt cuối"` (lệnh chặn nếu còn phiếu dở).

## Bước 4 — DUYỆT 04
Với mỗi Content chờ duyệt cuối: link file từng phiên bản, chữ đi kèm (caption), checklist đã kiểm, ghi chú.
Hỏi: "Duyệt sản phẩm cuối của <CT…> để chuyển Chờ đăng chứ?" **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve <CT> --gate 04 --decision duyet --xac-nhan "<lời người dùng>"`.
- Cần sửa hình/video → `sheet approve <CT> --gate 04 --decision sua --task PT-… --xac-nhan "<lời>" --note "<yêu cầu>"` → giao lại đúng agent.
- Cần sửa chữ → `sheet move <CT> "04. Cần sửa chữ" --note "…"` → quay lại `/content-agent:write`.
Sau duyệt: nhắc người dùng đăng bài (agent không tự đăng), rồi gửi link để ghi bằng `/content-agent:track`.
