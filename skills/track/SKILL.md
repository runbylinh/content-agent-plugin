---
name: track
description: >-
  Ghi bài đã đăng (link, kênh, Owned/Paid/Earned), lấy số liệu sau đăng ở mốc 48 giờ và 7 ngày (Meta Ads, TikTok Ads qua connector; organic, lead, đơn do người dùng nhập), đọc tín hiệu theo mục tiêu và đề xuất Nhân rộng / Điều chỉnh / Research bổ sung. Không tự đổi Strategy. Dùng khi người dùng gõ /content-agent:track, nói "đã đăng bài CT-…", "đây là link bài", "bài này chạy thế nào", "đo hiệu quả content", "bài nào nên nhân rộng", "chọn bài chạy ads".
argument-hint: "[CT-ID] [link]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Đăng & đo lường → đề xuất cải tiến

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/do-luong.md`, `nguyen-tac.md`.
Luôn nói tiếng Việt.

## A. Ghi đã đăng
Người dùng gửi link bài đã đăng → `sheet posted CT-xxx "<link>" --phan-phoi Owned|Paid|Earned|"Owned + Paid" --nguoi-dang "<tên>"`.
Lệnh chỉ nhận Content đang `10. Chờ đăng` (đã qua Duyệt 04). Tự tạo mốc đo 48 giờ và 7 ngày.
Nhiều link một lúc → chạy từng dòng. Báo lại ngày đến hạn đo.

## B. Lấy số liệu (khi đến hạn — `sheet get Performance "Trạng thái đo=Chưa đến hạn|Chờ số liệu"`)
- Giao subagent `content-agent:tracking` với danh sách PF đến hạn + đường dẫn plugin `${CLAUDE_PLUGIN_ROOT}` + đường dẫn workspace. Subagent lấy số Ads qua connector Meta / TikTok
  (nếu có), đọc file organic người dùng để trong `nhap/`, ghi Performance.
- Phần không lấy được tự động (organic, lead, lead phù hợp, đơn hàng): hỏi người dùng một lượt, dạng bảng điền nhanh theo CT.
  Không tự đoán số.

## C. Đọc tín hiệu và đề xuất
Theo `do-luong.md`:
1. So với **mục tiêu** của từng Content (cột `Mục tiêu Content`, `Giai đoạn`, `KPI liên quan`) — không xếp hạng theo view.
2. Mỗi mốc đã đo: ghi `Nhận định` (1–2 câu) và `Hành động đề xuất`.
3. Gom theo Pillar / Angle / Format gốc / Kênh chính khi có ≥ 3 bài để thấy mẫu.
4. Đề xuất hành động cụ thể:
   - **Nhân rộng** → liệt kê phiên bản nên thêm (kênh, Repurpose cho Ads…) → làm qua `/content-agent:calendar` rồi `write`.
   - **Điều chỉnh** → sửa gì (Hook / CTA / điểm đến) cho bài kế tiếp cùng Pillar.
   - **Research bổ sung** → câu hỏi cụ thể → đưa vào Brief (`sheet update BR-xx "Mục tiêu & câu hỏi=..."` — Brief đã chốt thì
     `sheet move BR-xx "Cần cập nhật"` trước) → `/content-agent:research`.
   - Vấn đề nằm ở Offer / đối tượng / điểm chuyển đổi → nói rõ với người dùng, không tự sửa content.
5. Phát hiện rõ, lặp lại (ví dụ "angle so sánh giá kéo inbox gấp đôi angle cảm hứng") → ghi `Insight` mới, Nhánh = Content đã đăng,
   RAW = PF liên quan.
6. Nhiều bài cùng Pillar lệch kỳ vọng ở mốc 7 ngày → đề xuất `sheet move ST-vN "Cần xem xét lại"` và **hỏi trước**. Không tự đổi Strategy.
Đủ mốc 7 ngày → `sheet move CT-xxx "12. Đã đo"`.

## D. Báo cáo
Bảng ngắn theo CT: kênh · mục tiêu · chỉ số chính · tín hiệu · hành động đề xuất. Cuối cùng: 1–3 việc nên làm tiếp.
