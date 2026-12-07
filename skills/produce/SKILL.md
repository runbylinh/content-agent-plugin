---
name: produce
description: >-
  Điều phối sản xuất — tạo phiếu việc ảnh/video trong tab 04 Production cho các bài đã duyệt chữ (Ảnh đơn, Carousel, Thumbnail, Dựng video, Resize), giao Agent Ảnh và Agent Video (plugin video-edit), theo dõi từng phiếu, xử lý thiếu tư liệu và vòng sửa (tối đa 2 lượt), kiểm QA rồi trình Duyệt 04 sản phẩm cuối. Dùng khi người dùng gõ /content-agent:produce, nói "giao sản xuất", "làm ảnh/carousel cho CT-…", "dựng video CT-…", "duyệt sản phẩm cuối", "phiếu sản xuất tới đâu rồi".
argument-hint: "[CT-ID | TASK-ID]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Sản xuất → DUYỆT 04

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `trang-thai.md`, `content-package.md`;
quy trình Brief → Designer/Editor → Draft → Final → caption → resize và mẫu Script/Brief: `kien-thuc/trien-khai-noi-dung.md` mục 3, 4, 6; UGC/creator: `kien-thuc/nguon-content.md`.
Luôn nói tiếng Việt. Agent Content **không** tự thiết kế ảnh hay dựng video.
**Kết nối Google Sheets** (`sheet info` có `"backend": "google"`): theo `${CLAUDE_PLUGIN_ROOT}/references/ket-noi-google.md` — **pull** trước khi đọc (đầu phiên, khi người dùng vừa sửa/duyệt trên Sheets), **push** sau mỗi nhóm thay đổi, trước khi trình duyệt và trước khi kết thúc. Subagent không pull/push — bộ điều phối pull trước khi giao, push sau khi nhận.

## Bước 1 — Tạo phiếu
`sheet get Calendar "Trạng thái Content=Đã duyệt chữ" --json`. Bài chữ (Bài chữ / Email / Bài blog, không cần hình) → bỏ qua, trình Duyệt 04 luôn (Bước 4).
Mỗi bài cần hình/video, mỗi sản phẩm một phiếu:
`sheet add Production --json '{"Content ID":"CT-2611-001","Loại nhiệm vụ":"Carousel","Kích thước / tỷ lệ":"1080x1350, 7 trang","Hạn hoàn thành":"2026-11-05","Link tư liệu / Brand Kit":"<link>"}'`
— phiếu tự nhận chữ & Brief **đã duyệt** từ phiếu viết và ghi bản đang dùng (`V2 · Đã bàn giao sản xuất`), tự chọn Agent (Ảnh: Ảnh đơn/Carousel/Thumbnail/Resize ảnh · Video: Dựng video/Resize video).
Ảnh + video → 2 phiếu. Trước khi giao: `sheet phien-ban CT-…` (đúng bản đã duyệt mới nhất) và Brief đúng loại theo `viet/brief-anh.md` / `viet/brief-video.md`. Thiếu tư liệu thật → `sheet move TASK-… "Thiếu tư liệu"`, hỏi người dùng bổ sung (link Drive hoặc file vào `nhap/`) hoặc phương án thay thế.
Rồi `sheet move CT-… "Chờ sản xuất"`.

Kịch bản đến từ Content tham khảo / nghiên cứu kênh: giống mọi bài — chỉ giao khi đã qua Duyệt 03; phiếu tự nhận chữ & Brief đã duyệt.
Thêm vào Brief cho Agent Ảnh/Video: tham khảo **kỹ thuật** (nhịp cắt, kiểu chữ trên màn hình, bố cục) từ RS-… nếu Brief đã ghi — **không** dựng lại cảnh,
nhân vật, hình ảnh đặc trưng của video mẫu. Có file mẫu → đưa đường dẫn `nhap/tham-khao/<tên>/` (khung hình) cho agent sản xuất xem cách làm.

## Bước 2 — Giao việc
**Ảnh (Agent Design):** có plugin/skill tên chứa `design-agent` (bản cũ: `image-agent`) → giao kèm Task ID và đường dẫn workspace. **Chưa có** → báo: phiếu đã sẵn trong Sheets
(Brief đủ để designer làm tay hoặc dùng công cụ khác); có file thì gửi link. Plugin `video-edit` có skill `carousel` chuyển video thành carousel — chỉ gợi ý khi hợp.
**Video (Agent Video = plugin `video-edit`):** hỏi "Dựng CT-… ngay ở đây hay để phiên khác?".
- Ngay: cần footage. Ghi kịch bản đã duyệt ra `nhap/<CT>-script.md`, gọi skill `video-edit:edit-video` với brief theo `content-package.md` D.
  Chưa cài → hướng dẫn `/plugin install video-edit@rbl-tools`.
- Để sau: giữ phiếu `Chờ nhận việc`; dặn lần sau gõ `/content-agent:produce TASK-…`.
Khi bắt đầu làm: `sheet move TASK-… "Đang thực hiện"`, `sheet move CT-… "Đang sản xuất"`.
**Không đổi chữ/Brief khi phiếu đang làm** (lệnh chặn). Cần đổi chữ → mở lại Content (`sheet move CT-… "Cần sửa chữ" --note`), phiếu tự Tạm dừng **và vẫn giữ bản cũ**.
Bản mới được duyệt → `sheet doi-ban TASK-…` rồi mới cho chạy tiếp (lệnh chặn chạy tiếp khi phiếu giữ bản cũ). Người dùng muốn làm tiếp bằng bản cũ trong lúc sửa
bản mới → `sheet move TASK-… "Đang thực hiện" --giu-ban --note "<lời người dùng>"`. Báo agent sản xuất rõ đang làm bản nào.

## Bước 3 — Nhận kết quả và QA
File về: `sheet update TASK-… "Link file hoàn chỉnh=<link>"`, `sheet move TASK-… "Đã xuất file thử"`, `sheet move CT-… "QA"`.
Kiểm theo Brief: đúng chữ đã duyệt (không tự đổi), đúng tỷ lệ/kích thước, đủ phiên bản, đúng brand. Video dựa trên báo cáo `video-qa`.
- Đạt → `sheet update TASK-… "Kết quả QA=Đạt"` → `sheet move TASK-… "Đạt QA"` → `"Hoàn thành"`.
- Chưa đạt → `sheet update TASK-… "Kết quả QA=Không đạt"`, `sheet move TASK-… "Cần sửa" --note "<sửa gì, cụ thể>"`, giao lại. **Tối đa 2 lượt** — lượt 3 lệnh tự
  chuyển Tạm dừng: hỏi người phụ trách chấp nhận (`sheet approve TASK-… --gate SX --decision duyet --xac-nhan "…"`) hay cho sửa thêm (`--decision sua`).
Mọi phiếu của Content Hoàn thành + QA Đạt → `sheet move CT-… "Chờ duyệt cuối"` (lệnh chặn nếu còn phiếu dở).

## Bước 4 — DUYỆT 04
Mỗi Content chờ duyệt cuối: link file từng phiếu, chữ đi kèm (caption), checklist đã kiểm, ghi chú.
Hỏi: "Duyệt sản phẩm cuối của CT-… để chuyển Chờ đăng chứ?" **Dừng, chờ trả lời.**
- Đồng ý → `sheet approve CT-… --gate 04 --decision duyet --xac-nhan "<lời người dùng>"`.
- Sửa hình/video → `sheet approve CT-… --gate 04 --decision sua --task TASK-… --xac-nhan "<lời>" --note "<yêu cầu>"` → giao lại đúng agent.
- Sửa chữ → `sheet move CT-… "Cần sửa chữ" --note "…"` → `/content-agent:write`.
- Người dùng tự chọn "Đã duyệt" ở cột Trạng thái duyệt cuối trong Sheets → `sheet sync`.
Sau duyệt: nhắc người dùng đăng (agent không tự đăng), rồi gửi link để ghi bằng `/content-agent:track`.
