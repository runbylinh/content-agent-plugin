---
name: research
description: >-
  Research Content — lập và xác nhận Research Brief, đọc kho hiện có, quét Nhánh 1 Insight khách hàng (Google Search, Google Trends, TikTok/YouTube Search, review Shopee/TikTok Shop, Google Maps, bình luận & cộng đồng, dữ liệu nội bộ) và Nhánh 2 cách thị trường triển khai Content (kênh đối thủ & creator, Meta Ads Library, quảng cáo TikTok, Google Ads Transparency, landing page, Shopee/TikTok Shop), làm sạch, đối chiếu hai nhánh, cập nhật ba kho trên Google Sheets (Kho Insight, Thư viện Content tham khảo, Kho Cơ hội & Idea), báo cáo và để người dùng chọn Idea ưu tiên. Dùng khi người dùng gõ /content-agent:research, nói "research content", "tìm insight khách hàng", "xem đối thủ làm content thế nào", "tìm chủ đề mới", "cập nhật research tuần này".
argument-hint: "[insight | doi-thu | tong-the | cap-nhat]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Research Content → ba kho trên Google Sheets

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Tài liệu: `${CLAUDE_PLUGIN_ROOT}/references/`.
Đọc trước: `nguyen-tac.md`, `research/tong-quan.md`, `brief-mau.md`, `research/chuan-hoa-ghi-kho.md`, `loc-idea.md`. Luôn nói tiếng Việt.
Không tìm càng nhiều càng tốt — tìm **đủ bằng chứng** để biết khách quan tâm gì, thị trường nói thế nào, hướng nào đáng làm, vì sao, còn gì phải kiểm chứng.

## Bước 1 — Brief và phạm vi (người dùng xác nhận trước khi quét)
1. **Đọc kho hiện có** để tránh nghiên cứu lại: `sheet status`, `sheet get Brief --json`, Insight/Thư viện/Idea (cột tóm tắt), `Ngày cần quét lại`.
2. Có Brief `Đã chốt` hợp yêu cầu → hỏi dùng lại hay làm đợt mới. **Chạy định kỳ / cập nhật** → dùng Brief đã chốt, chỉ tìm dữ liệu mới.
3. Chưa có → theo `brief-mau.md`: lấy 5 thông tin cần (ngành/sản phẩm, nhóm khách, mục đích, phạm vi, đối thủ) từ business.md + lời người dùng,
   hỏi gộp phần thiếu; **chọn nguồn theo ngành và mục đích** (không quét mọi nền tảng); đề xuất từ khoá hạt giống theo cách khách nói, nhóm chủ đề,
   đối thủ, số mẫu, ngoài phạm vi. `sheet add Brief --json '{...}'`.
4. Trình phạm vi, hỏi "ok để bắt đầu?". **Dừng, chờ trả lời.** Đồng ý → `sheet approve BR-xx --gate BRIEF --decision duyet --xac-nhan "<lời người dùng>"`.
   Dữ liệu nội bộ (CRM, Sales, CSKH) → nhờ người dùng bỏ file vào `nhap/`, ghi tên file vào `N1 – Dữ liệu nội bộ`.

## Bước 2 — Kiểm tra công cụ
TikTok/YouTube Search, bình luận, cộng đồng, Shopee, TikTok Shop, Maps, kênh đối thủ, thư viện quảng cáo TikTok, Google Ads Transparency cần
**Claude in Chrome** (thử liệt kê tab). Chưa có → vẫn chạy được Google Search/Trends (một phần), Meta Ads Library (connector), website; phần còn lại ghi
"Không truy cập được — chưa kết nối Claude in Chrome". Nhắc người dùng giữ Chrome mở, đăng nhập sẵn.

## Bước 3 — Quét hai nhánh (subagent, chạy **lần lượt** — cùng một Chrome và một tài khoản)
1. `content-agent:research-insight` — Nhánh 1 (nếu Brief chạy Nhánh 1).
2. `content-agent:research-content` — Nhánh 2 (nếu Brief chạy Nhánh 2).
Prompt giao việc tự đủ: đường dẫn plugin `${CLAUDE_PLUGIN_ROOT}`, đường dẫn workspace, Brief ID, chế độ (lần đầu / định kỳ), nhắc đọc file tham chiếu,
yêu cầu trả báo cáo rút gọn theo cuối `research/chuan-hoa-ghi-kho.md`.

## Bước 4 — Xử lý sau khi quét (bộ điều phối)
Theo `research/chuan-hoa-ghi-kho.md`:
1. **Gom bình luận Nhánh 1 thu được khi quét Nhánh 2** vào Kho Insight (cập nhật nhóm có sẵn hoặc tạo Insight mới).
2. Làm sạch, chống trùng; kiểm mỗi dòng mới có Bằng chứng (RAW + link), tách `Dữ liệu quan sát` / `Nhận định của AI`; kiểm ngẫu nhiên bằng `sheet trace`.
3. **Đối chiếu hai nhánh** — ghi `Đối chiếu Nhánh 2` (Insight) và `Insight liên quan` (Thư viện); đặt `Vùng Content` cho dòng Khoảng trống khi có nhu cầu.
4. Độ tin cậy theo bảng; dòng đủ căn cứ → `sheet move <ID> "Đã tổng hợp"`, thiếu → `"Cần kiểm chứng"`.
5. **Phát triển Cơ hội & Idea** theo `loc-idea.md` (mục 1–2): `nhap/ideas.json` → `sheet add Idea --file …`, chấm 4 yếu tố, mức ưu tiên;
   thiếu căn cứ → `Cần kiểm chứng`. Idea nào cũng phải có `Insight liên quan`.

## Bước 5 — Báo cáo và để người dùng chọn
Báo cáo theo bảng cuối `research/chuan-hoa-ghi-kho.md` (phạm vi đã quét · dữ liệu cập nhật · phát hiện đáng chú ý · cơ hội Content · chưa đủ căn cứ ·
việc cần quyết định) — trả lời ngắn từng câu hỏi trong `Câu hỏi cần trả lời` của Brief. Link Google Sheets.
Trình Idea theo mức ưu tiên (`loc-idea.md` mục 3), hỏi: "Idea nào đáng ưu tiên, cần kiểm chứng thêm hoặc không phù hợp?" **Dừng, chờ trả lời.**
Rồi `sheet approve <IDEA,…> --gate KHO --decision duyet|khong-chon --xac-nhan "<lời người dùng>"` / `sheet move IDEA-xxx "Cần kiểm chứng"`.
Người dùng chưa muốn chọn ngay → để Idea ở `Mới`, kết thúc.

**Chỉ yêu cầu Research → dừng ở đây.** Không tự chuyển sang Strategy, Calendar, viết bài. Gợi ý: "Khi cần, gõ `/content-agent:strategy` để lập chiến lược
từ toàn bộ kho Research."
