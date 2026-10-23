---
name: research
description: >-
  Research Content — lập và chốt Research Brief, đọc kho hiện có, quét Nhánh 1 Insight khách hàng (Google Search, Google Trends, TikTok/YouTube Search, review Shopee/TikTok Shop, Google Maps, bình luận & cộng đồng, dữ liệu nội bộ) và Nhánh 2 cách thị trường triển khai Content (kênh đối thủ & creator, Meta Ads Library, quảng cáo TikTok, Google Ads Transparency, landing page, Shopee/TikTok Shop), làm sạch, đối chiếu hai nhánh, ghi vào tab 01 Research (Insight khách hàng · Content tham khảo · Cơ hội & Idea), báo cáo và để người dùng chọn Idea ưu tiên. Có chế độ nghiên cứu sâu một hoặc vài kênh TikTok (định hướng nội dung, video nổi bật, thư viện cấu trúc kịch bản, hướng áp dụng cho thương hiệu, Idea, rồi viết kịch bản qua skill write). Dùng khi người dùng gõ /content-agent:research, nói "research content", "tìm insight khách hàng", "xem đối thủ làm content thế nào", "tìm chủ đề mới", "cập nhật research tuần này", "nghiên cứu kênh TikTok này", "kênh @x làm nội dung theo hướng nào", "so sánh kênh @x với @y", "phân tích kênh của mình", "bóc cấu trúc kịch bản kênh này".
argument-hint: "[insight | doi-thu | tong-the | cap-nhat | kenh-tiktok]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Research Content → tab 01 Research

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Tài liệu: `${CLAUDE_PLUGIN_ROOT}/references/`.
Đọc trước: `nguyen-tac.md`, `trang-thai.md`, `research/tong-quan.md`, `brief-mau.md`, `research/chuan-hoa-ghi-kho.md`, `loc-idea.md`. Luôn nói tiếng Việt.
Khi đối chiếu và báo cáo: gắn mỗi phát hiện với **trạng thái khách** (đang khám phá / đang đánh giá / có tín hiệu mua / đã từng mua — `pheu.md` mục 3) và đề xuất
5–10 **cơ hội Content** (`kien-thuc/he-thong-content.md` mục 3) để Strategy dùng; đó vẫn là giả thuyết, không tự kết luận giai đoạn phễu.
Không tìm càng nhiều càng tốt — tìm **đủ bằng chứng** để biết khách quan tâm gì, thị trường làm thế nào, hướng nào đáng làm, vì sao, còn gì phải kiểm chứng.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

## Chọn chế độ
- Người dùng chỉ định **một/vài kênh TikTok cụ thể** (URL, @kênh, hoặc tab TikTok đang mở; hoặc gõ `kenh-tiktok`) → **chế độ Kênh TikTok**: làm theo
  `research/tiktok-channel-deep-dive.md` (Brief nhanh, subagent `research-content` chế độ kênh, Đầu ra 1–4). Không bắt nghiên cứu thêm đối thủ, không bắt chạy lại
  Research khách hàng / Strategy / Calendar. Yêu cầu dừng ở nghiên cứu → dừng; có yêu cầu viết → sang skill **write** (bài lẻ `sheet request`) — không viết trong Research.
- **Nhiều kênh đối thủ** (UC11) → chế độ Kênh TikTok cho từng kênh (cùng tiêu chí, cùng số video, cùng khoảng thời gian) + bảng so sánh
  (mục "So sánh nhiều kênh" trong `tiktok-channel-deep-dive.md`). Kênh không phải TikTok (YouTube, Fanpage) → cùng cách, ghi rõ chỉ số khác định nghĩa.
- **Ads & Offer đối thủ** (UC10) → Brief nhanh + chỉ làm phần B "Quảng cáo & Offer" của `research/nhanh-2-cach-trien-khai.md` (Meta Ads Library qua công cụ
  `ads_library_search` nếu có; TikTok Creative Center, Google Ads Transparency, landing page qua Chrome/WebFetch). Ra bản đồ lời hứa – vấn đề – Offer – bằng chứng – CTA,
  hướng thuyết phục lặp lại; đối chiếu lợi thế **thật** của thương hiệu (business.md) → Angle/Hook riêng. Không suy ra CPA, ROAS, doanh thu, ngân sách.
- **Customer Voice** (UC03 bình luận/review · UC08 Inbox/CSKH/Sales/CRM): dữ liệu là file người dùng đưa hoặc bình luận đọc qua Chrome → lưu thô vào `nhap/` →
  `${CLAUDE_PLUGIN_ROOT}/bin/y-kien lam-sach <file> --nguon "<nguồn>"` (gộp trùng, che SĐT/email/tên) → đọc `y-kien.md` → nhóm theo câu hỏi / nhu cầu / mong muốn /
  rào cản / (UC08: lý do chưa mua, giai đoạn hành trình) → ghi `Insight khách hàng` (Dữ liệu gốc: trích ý kiến tiêu biểu + số lần lặp; dòng tổng hợp: Quan sát vs
  Insight / giả thuyết tách bạch) → đối chiếu sản phẩm, nhóm khách → FAQ, Topic, Angle, chuỗi video (Idea đề xuất). UC08: Content Cân nhắc/Chuyển đổi — FAQ, so sánh,
  giải thích sản phẩm, bằng chứng, xử lý phản đối; **không tự tạo giá, ưu đãi, testimonial, cam kết**. Dữ liệu CRM chỉ khi người dùng có quyền đưa; không lưu tên khách.
  Brief: dùng Brief nhanh với phạm vi là nguồn dữ liệu người dùng giao.
- **Nhu cầu tìm kiếm** (UC09) → chỉ Nhánh 1 phần A (`nhanh-1-insight-khach-hang.md`): Google gợi ý / PAA, TikTok/YouTube Search (Chrome), Google Trends (tương đối).
  Gom theo nhu cầu & ý định → so với bài thương hiệu đã có (`sheet tim-lien-quan`) → nhóm chủ đề, Content Series. **Không bịa search volume.**
- Người dùng gửi **một video/bài/link cụ thể** để phân tích hay học cách làm → skill **content-reference**.
- Mọi chế độ: **đọc dữ liệu đã có trước** — `sheet tim-lien-quan <từ khoá> --tat-ca-ky` — chỉ research phần còn thiếu.
- Còn lại → quy trình 2 nhánh dưới đây.

## Bước 1 — Brief (người dùng chốt trước khi quét)
1. **Đọc kho hiện có**: `sheet status`, `sheet get Brief --json`, `sheet get Research --cols "Research ID,Nhóm kho,Trạng thái Research,Vấn đề / nhu cầu,Cơ hội / Idea"`.
   Kỳ trước còn dữ liệu dùng được → `sheet --ky <YYMM> get Research …` (xem `sheet ky`).
2. Có Brief `Đã chốt` hợp yêu cầu → hỏi dùng lại hay làm đợt mới. **Cập nhật định kỳ** → dùng Brief đã chốt, chỉ tìm dữ liệu mới.
3. Chưa có → theo `brief-mau.md`: lấy thông tin cần từ business.md + lời người dùng, hỏi gộp phần thiếu; chọn nguồn **theo ngành và mục đích**
   (không quét mọi nền tảng); viết cột Nhánh 1 / Nhánh 2 dạng nhiều dòng "Kênh: keyword…". `sheet add Brief --json '{…}'` → `sheet move RB-… "Chờ chốt"`.
4. Trình phạm vi, hỏi "ok để bắt đầu quét?". **Dừng, chờ trả lời.** Đồng ý → `sheet approve RB-… --gate BRIEF --decision duyet --xac-nhan "<lời người dùng>"`.
   Dữ liệu nội bộ (CRM, Sales, CSKH) → nhờ người dùng bỏ file vào `nhap/`; bỏ thông tin cá nhân trước khi ghi.

## Bước 2 — Kiểm tra công cụ
TikTok/YouTube, bình luận, cộng đồng, Shopee, TikTok Shop, Maps, kênh đối thủ, quảng cáo TikTok, Google Ads Transparency cần **Claude in Chrome**
(thử liệt kê tab). Chưa có → vẫn chạy Google Search/Trends (một phần), Meta Ads Library (connector), website; phần còn lại ghi
"Không truy cập được — chưa kết nối Claude in Chrome" ở `Ghi chú / giới hạn`. Nhắc người dùng giữ Chrome mở, đăng nhập sẵn.

## Bước 3 — Quét hai nhánh (subagent, chạy **lần lượt** — cùng một Chrome)
1. `content-agent:research-insight` — Nhánh 1. 2. `content-agent:research-content` — Nhánh 2.
Prompt giao việc tự đủ: đường dẫn plugin `${CLAUDE_PLUGIN_ROOT}`, đường dẫn workspace, Brief ID, kỳ, chế độ (lần đầu / định kỳ), nhắc đọc file tham chiếu,
yêu cầu báo cáo rút gọn theo cuối `research/chuan-hoa-ghi-kho.md`.

## Bước 4 — Xử lý sau khi quét
Theo `research/chuan-hoa-ghi-kho.md`:
1. Bình luận khách thu được khi quét Nhánh 2 → thêm dòng `Insight khách hàng`.
2. Làm sạch, chống trùng; mỗi dòng có `Link nguồn` hoặc `Reference ID liên quan` trỏ về dòng Dữ liệu gốc; `Quan sát / trích dẫn gốc` tách khỏi
   `Insight / giả thuyết`. Kiểm ngẫu nhiên bằng `sheet trace`.
3. **Đối chiếu hai nhánh**: Insight ↔ Content tham khảo qua `Insight ID liên quan` / `Reference ID liên quan`; vùng Đã bão hòa / Chưa làm tốt / Bỏ trống
   ghi ở `Ghi chú / giới hạn` của dòng Content tham khảo.
4. `Độ tin cậy`, `Mức kết luận`; đủ căn cứ → `sheet move RS-… "Đã tổng hợp"`, thiếu → `"Cần kiểm chứng"`.
5. **Cơ hội & Idea** theo `loc-idea.md`: `nhap/ideas.json` → `sheet add Research --file …` với `Nhóm kho = Cơ hội & Idea`,
   `Trạng thái Research = Idea đề xuất`, `Mức ưu tiên`, chấm 4 yếu tố trong `Ghi chú / giới hạn`. Idea nào cũng phải có `Insight ID liên quan`.
Xong đợt: `sheet move RB-… "Đã chạy"`.

## Bước 5 — Báo cáo và để người dùng chọn
Báo cáo theo bảng cuối `research/chuan-hoa-ghi-kho.md` — trả lời ngắn từng câu trong `Câu hỏi cần trả lời` của Brief. Link file Sheets (`sheet info`).
Trình Idea theo mức ưu tiên (`loc-idea.md` mục 3), hỏi: "Idea nào ưu tiên, cần kiểm chứng thêm, hoặc không phù hợp?" **Dừng, chờ trả lời.**
→ `sheet approve RS-…,RS-… --gate KHO --decision duyet|khong-chon --xac-nhan "<lời người dùng>"` / `sheet move RS-… "Cần kiểm chứng"`.
Chưa muốn chọn → để `Idea đề xuất`, kết thúc.

**Chỉ yêu cầu Research → dừng ở đây.** Không tự sang Strategy, Calendar, viết bài. Gợi ý: "Khi cần, gõ `/content-agent:strategy`."
