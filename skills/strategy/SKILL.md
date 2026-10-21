---
name: strategy
description: >-
  Xây Content Strategy — mục tiêu Content & KPI theo dõi, nhóm khách trọng tâm, hệ thống kênh (chủ lực / hỗ trợ / chưa ưu tiên), Content Pillar, thông điệp và vai trò Biết – Cân nhắc – Chuyển đổi, nên/chưa nên/cần kiểm chứng — từ kho Research (nếu có) và thông tin doanh nghiệp, lưu phiên bản trên Google Sheets và trình Duyệt 01. Chạy tiếp nối Research, chạy riêng, hoặc điều chỉnh Strategy cũ. Dùng khi người dùng gõ /content-agent:strategy, nói "lập content strategy", "chọn kênh", "xây content pillar", "định hướng content", "chỉnh lại chiến lược".
argument-hint: "[tiep-noi | rieng | dieu-chinh]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Content Strategy → DUYỆT 01

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `chien-luoc.md`
(làm đúng 6 bước trong đó). Luôn nói tiếng Việt.

## Bước 0 — Kiểm tra dữ liệu hiện có, chọn chế độ
`sheet status`, `sheet get Strategy --json`, `sheet get Idea --json --cols "ID,Trạng thái,Cơ hội Content,Idea,Mức ưu tiên,Insight liên quan"`.
- Có ba kho Research → **Tiếp nối Research**: đọc **toàn bộ** kho liên quan (Insight Đã tổng hợp/Cần kiểm chứng, Thư viện, Idea), truy ngược bằng `sheet trace`.
  Idea còn `Mới` đáng dùng → trình người dùng chọn (gate KHO, `loc-idea.md` mục 3) trước hoặc cùng lúc với Strategy.
- Không có Research → **Chỉ xây Strategy**: dùng business.md + lời người dùng; nhận định chưa kiểm chứng ghi `Giả định chưa xác nhận`. Thiếu → hỏi tối thiểu
  mục tiêu, sản phẩm, nhóm khách, khả năng triển khai.
- Có Strategy đã duyệt + yêu cầu thay đổi / kết quả mới → **Điều chỉnh**: xác định phần cần sửa, tạo phiên bản mới (`Phiên bản trước`, `Lý do thay đổi`).
- Người dùng chỉ cần lịch tháng tới và đã có Strategy đã duyệt → không làm Strategy, chuyển skill **calendar**.

## Bước 1–6 — Theo `chien-luoc.md`
1. `sheet add Strategy --json '{"Chế độ":"...","Brief ID":"...","Mục tiêu Content":"...", ...}'` → ST-vN (Bản nháp).
2. Bảng kênh: `sheet add Strategy_kenh --json '[{"Strategy ID":"ST-vN","Kênh":"TikTok","Nhóm kênh":"Kênh chủ lực","Vai trò":"Tiếp cận","Lý do lựa chọn":"…","Hướng triển khai":"…"}, …]'`.
3. Bảng Pillar: `sheet add Strategy_pillar --json '[{"Strategy ID":"ST-vN","Content Pillar":"…","Căn cứ Research":"INS-…, REF-…", …}]'`.
4. Điền phần còn lại: `sheet update ST-vN --json '{…}'` (thông điệp, nguyên tắc, phân bổ phễu kèm lý do, cách thể hiện, nên/chưa nên/cần kiểm chứng, giả định).
Không tự tạo Campaign, ưu đãi, KPI. Không đưa danh sách bài/Hook vào Strategy.

## DUYỆT 01
`sheet move ST-vN "Chờ duyệt"`. Trình gọn: mục tiêu & KPI · nhóm khách ưu tiên · **bảng kênh** (người dùng xác nhận kênh ưu tiên) · bảng Pillar (căn cứ) ·
thông điệp · vai trò phễu · nên / chưa nên / cần kiểm chứng · giả định chưa xác nhận. Hỏi "Duyệt Strategy ST-vN chứ?" **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve ST-vN --gate 01 --decision duyet --xac-nhan "<lời người dùng>"`.
- Sửa → `--decision sua --note "<phản hồi>"` → bảng con chỉ sửa được khi ST ở Bản nháp/Cần chỉnh sửa → chỉnh → `sheet move ST-vN "Chờ duyệt"` → trình lại.

## Báo cáo
Theo cuối `chien-luoc.md`. Người dùng yêu cầu cả Strategy và Planning: sau Duyệt 01 mới chuyển skill **calendar**. Chỉ yêu cầu Strategy → dừng.
