---
name: write
description: >-
  Content Writing & Reformat — viết bài viết, caption, kịch bản video (lời thoại, cảnh quay, text màn hình, ghi chú dựng), nội dung từng trang carousel cho các Content đã lên lịch hoặc một yêu cầu viết riêng; biên tập, tự kiểm tra, tái định dạng (Reformat/Repurpose, chỉ định Resize), tạo Brief cho Agent Ảnh và Agent Video, trình Duyệt 03. Dùng khi người dùng gõ /content-agent:write, nói "viết bài CT-…", "viết content tuần này", "viết kịch bản TikTok về…", "viết caption", "sửa bài này", "đổi hook", "chuyển video này thành carousel", "tái định dạng", "nhân rộng bài này".
argument-hint: "[CT-ID | tuan-NN | yêu cầu viết]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Writing & Reformat → DUYỆT 03

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `viet-bai.md` (làm đúng 7 bước),
`kenh-format.md`, `content-package.md`. Có `brand.md` thật thì đọc. Luôn nói tiếng Việt.

## Xác định chế độ (`viet-bai.md` — bảng Chế độ)
- **Theo Calendar:** `sheet get Calendar "Trạng thái Content=01. Đã lên lịch|04. Cần sửa chữ" --json`, lọc theo ID/tuần. Content `00. Đề xuất` → cần Duyệt 02 trước.
- **Bài riêng / biên tập nội dung ngoài kho / tái định dạng nội dung có sẵn:** kiểm thông tin còn thiếu cho đúng bài đó (không đòi Strategy/Calendar),
  rồi `sheet request --json '{"Topic":…,"Kênh chính":…,"Format gốc":…,"Loại sản xuất":…,"Mục tiêu Content":…,"CTA":…}' --xac-nhan "<yêu cầu của người dùng>"`.
- **Nhân rộng:** thêm phiên bản Repurpose qua skill calendar (Duyệt 02), rồi viết.
- **Sửa bài đã duyệt:** `sheet move CT "04. Cần sửa chữ" --note "lý do"` rồi viết lại.

## Viết (mỗi Content)
1. `sheet move CT "02. Đang viết"`. Đọc: `sheet show CT`, `sheet trace CT`, Insight (câu nói nguyên văn), Thư viện liên quan (chỉ học cách làm), brand.md.
2. Kiểm yêu cầu (Bước 1) → bố cục (Bước 2) → viết gốc theo dạng (Bước 3): `sheet add Ban_viet --json '{"ID":"CT-xxx","Bố cục":…,"Hook":…,"Kịch bản video":…, …}'`
   (đã có thì `sheet update CT-xxx --tab Ban_viet --json '{…}'`).
3. Biên tập & tự kiểm tra 3 nhóm (Bước 4) → ghi `Tự kiểm tra`.
4. Phiên bản con (Bước 5): mỗi CT phiên bản → `02. Đang viết` → Bản viết riêng theo `kenh-format.md`.
5. Brief (Bước 6): `Brief ảnh` / `Brief video` theo mẫu `content-package.md`; `Tư liệu`, `Tư liệu còn thiếu`.
Hơn 3 Content gốc → có thể giao subagent `content-agent:writer` (mỗi lượt một gốc kèm phiên bản, tối đa 3 song song): đường dẫn plugin
`${CLAUDE_PLUGIN_ROOT}`, workspace, CT ID.

## QA và DUYỆT 03
Gọi `content-agent:content-qa` (đường dẫn plugin, workspace, danh sách CT). Lỗi "phải sửa" → sửa (tối đa 2 vòng). Đạt → `sheet move CT "03. Chờ duyệt chữ"`.
Trình từng Content gốc kèm phiên bản: Hook · thông điệp · bài/kịch bản (rút gọn nếu dài, kèm link) · nội dung từng trang · caption · CTA · Brief tóm tắt ·
tư liệu còn thiếu · ghi chú QA. Hỏi "Duyệt chữ & Brief của …? Có thể duyệt từng bài." **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve CT-001,CT-001-TT --gate 03 --decision duyet --xac-nhan "<lời người dùng>"`.
- Sửa → `--decision sua --note "<phản hồi>"` → sửa đúng phần đó → `03. Chờ duyệt chữ` → trình lại phần đã đổi.
- Bài **chỉ chữ** đã duyệt → hỏi "đăng được luôn chứ?" → đồng ý: `sheet approve CT --gate 04 --decision duyet --xac-nhan "…"` (Chờ đăng).
Bài cần ảnh/video → gợi ý `/content-agent:produce`.

## Báo cáo
Theo cuối `viet-bai.md`. Writing không tự đăng, không thiết kế, không dựng video.
