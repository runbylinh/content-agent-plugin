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
Rồi: bật **Connectors → Google Sheets** trong Claude, tạo bản sao file mẫu RBL, gõ `/content-agent:setup` và dán link file. Không cần Apps Script
(chế độ kết nối: `references/ket-noi-google.md`; Apps Script vẫn dùng được làm dự phòng).

## Các lệnh
| Lệnh | Việc | Điểm dừng |
|---|---|---|
| `/content-agent:start` | Bộ điều phối — đọc tình hình, làm bước tiếp theo | — |
| `/content-agent:status` | Việc đang chờ ai | — |
| `/content-agent:research` | Brief → Nhánh 1 Insight khách hàng + Nhánh 2 cách thị trường triển khai Content → tab 01 Research: Insight khách hàng, Content tham khảo, Cơ hội & Idea. Chế độ `kenh-tiktok`: nghiên cứu sâu một/vài kênh TikTok → định hướng kênh, thư viện cấu trúc kịch bản, hướng áp dụng, Idea, kịch bản | Xác nhận phạm vi · chọn Idea ưu tiên |
| `/content-agent:content-reference` | Gửi video / link / transcript tham khảo → phân tích Hook, cấu trúc, nhịp, CTA → đối chiếu thương hiệu → research bổ sung có chọn lọc → 2–3 hướng hoặc nhiều Idea → viết kịch bản/bài/carousel mới | Chọn hướng · **Duyệt 03** |
| `/content-agent:strategy` | Mục tiêu, nhóm khách, hệ thống kênh, Content Pillar, thông điệp & phễu (tiếp nối Research / chạy riêng / điều chỉnh) | **Duyệt 01** |
| `/content-agent:calendar` | Chọn Idea trong kỳ, chuỗi, Content gốc + kế hoạch tái định dạng, phân bổ, lịch đăng | **Duyệt 02** (toàn bộ hoặc từng nhóm) |
| `/content-agent:write` | Viết theo Calendar hoặc bài riêng: bài viết, caption, kịch bản, carousel; tái định dạng; Brief ảnh/video; QA | **Duyệt 03** |
| `/content-agent:produce` | Phiếu việc ảnh/video, giao Agent Ảnh/Video, QA | **Duyệt 04** |
| `/content-agent:track` | Ghi từng lần đăng, đo 48h/7 ngày, đề xuất cải tiến | — |
| `/content-agent:setup` | Cài cho brand mới, nối & kiểm tra file Sheets, sang tháng mới | Đồng ý tạo 2 tab ẩn |

## Nói với Agent bằng lời thường — bắt đầu từ đâu cũng được
Không cần nhớ lệnh. Gõ `/content-agent:start` (hoặc nói thẳng) rồi giao việc; agent tự chọn quy trình theo `references/dieu-phoi.md`.

| UC | Bạn có thể nói |
|---|---|
| 01 Video tham khảo | *(gửi MP4)* "Video này hay, nghiên cứu thêm những gì cần rồi đề xuất 3 góc cho thương hiệu tôi và viết kịch bản." · "Chỉ phân tích video này giúp tôi." |
| 02 Kênh TikTok | *(mở kênh trong Chrome)* "Nghiên cứu kênh này: họ làm nội dung theo hướng nào, video nào nổi bật, cấu trúc kịch bản gì? Gợi ý 5 kịch bản cho brand tôi." |
| 03 Comment/review | *(gửi file hoặc link)* "Phân tích 100 comment này rồi gợi ý 10 video." |
| 04 Bài hiệu quả | "Video CT-2611-012 đang ra nhiều lead, phát triển thêm 5 bài." |
| 05 Bài kém | "Mấy video tuần này view thấp, xem giúp vì sao và viết bản thử nghiệm." |
| 06 Video dài | *(gửi file workshop / transcript)* "Đọc workshop này và viết 10 kịch bản TikTok, ghi rõ đoạn nào cắt từ phút nào." |
| 07 Ý tưởng thô | "Ý tưởng: khách đầu tiên quay lại mua lần 3 — viết giúp mình bài cảm ơn, giọng mộc." *(hoặc gửi ghi âm)* |
| 08 Inbox/CSKH | *(gửi file export Inbox)* "Khách hay hỏi gì trước khi mua? Viết content xử lý các lý do chưa chốt." |
| 09 Nhu cầu tìm kiếm | "Khách đang tìm gì về chọn size đồ cũ? Làm series video trả lời." |
| 10 Ads/Offer đối thủ | "Đối thủ X đang chạy quảng cáo gì, Offer ra sao? Mình nên làm content chuyển đổi thế nào?" |
| 11 Nhiều kênh | "So sánh 3 kênh @a, @b, @c — mình nên làm khác gì?" |
| 12 Sản phẩm/chiến dịch | "15/11 mở bán sản phẩm A (thông tin đính kèm). Lên plan và lịch content một tháng." |

**Lập kế hoạch & viết (Sprint 02)**
| Việc | Bạn có thể nói |
|---|---|
| PL01 Strategy → lịch | "Strategy tháng 11 duyệt rồi, lên lịch giúp mình. Team làm được 3 video và 2 carousel mỗi tuần." |
| PL02 Chiến dịch | "15/11 mở bán combo áo (giá, ưu đãi trong business.md). Lên kế hoạch content trước, trong và sau mở bán." |
| PL03 Chọn Idea | "Trong kho có 20 Idea, chọn những cái hợp nhất để lên lịch tháng sau, gộp cái nào trùng." |
| PL04 Theo nguồn lực | "Tuần này team chỉ quay được 2 video, lịch đang có 5 — xếp lại giúp." |
| PL05 Đa kênh | "Video YouTube CT-2611-004 đăng thêm TikTok và Facebook, lên lịch các phiên bản." |
| PL06 Rà soát | "Rà lại lịch tháng này: có bài trùng, lệch, không kịp không? Đề xuất sửa, mình duyệt rồi hãy đổi." |
| PL07 Từ kết quả | "Video này nhiều view nhưng ít Lead, sửa kế hoạch tháng sau và đề xuất kịch bản mới." |
| WR01 Viết theo lịch | "Lịch tuần tới đã duyệt, viết hết kịch bản TikTok." |
| WR02 Từ ý tưởng | "Mình có ghi chú này, viết thành một video TikTok giọng mộc." |
| WR03 Từ cấu trúc mẫu | "Dùng cấu trúc của video RS-2611-005 viết kịch bản cho sản phẩm mình, đừng giống họ." |
| WR04 Chuyển đổi | "Viết bài Facebook bán combo 3 áo, chỉ dùng ưu đãi đang có." |
| WR05 Đánh giá | "Kịch bản CT-2611-007 ổn chưa? Chỉ ra chỗ yếu nhất." |
| WR06 Sửa một phần | "Giữ nguyên phần thân, chỉ sửa Hook của CT-2611-001, 002, 003." |
| WR07 Chuyển thể | "Chuyển kịch bản YouTube đã duyệt thành 3 TikTok và 1 carousel Facebook." |
| WR08 Brief sản xuất | "Giao Agent Video dựng CT-2611-001 bản mới nhất đã duyệt." |
Agent tự chọn hướng dẫn viết theo nền tảng × mục tiêu × Format (`references/viet/`), lưu mỗi lần duyệt thành một phiên bản (V1, V2…) và không để
bản đang sửa thay bản Agent Video/Ảnh đang làm.

**Strategy & lập lịch nhiều tầng (0.10.0):** "Từ kho Research đã có, xây Content Strategy" · "Strategy này ổn chưa?" · "Từ Strategy đã duyệt, lên kế hoạch tháng 11" ·
"Team tôi chỉ làm được 3 video mỗi tuần, chia lịch giúp" · "Lên Calendar 14 ngày tới, ưu tiên kéo Lead" · "Tôi muốn thử hai khung giờ đăng TikTok" ·
"Rà lại tuần trước, đề xuất lịch tuần sau". Quy tắc: `references/lap-lich.md`.

**Phễu & tuyến Content (0.9.0):** "Khách đang nghẽn ở đâu?" → `sheet pheu`; "Lên lịch 2 tuần tới, ưu tiên giai đoạn Cân nhắc" → lịch theo giai đoạn → tuyến → Topic;
"Lịch có lệch không?" → `ra-soat-lich` kiểm cả cân bằng phễu, tuyến và nguồn lực. Kiến thức nền Agent dùng để suy luận: `references/kien-thuc/README.md`.

Khác: "Lên lịch content tháng 11." · "Viết bài CT-2611-004." · "Sang tháng mới, chuyển các Idea chưa làm sang file mới." · "Tôi duyệt trên Sheets rồi."

## Tương thích & giới hạn
| Việc | Cần | Khi thiếu |
|---|---|---|
| Đọc video MP4/MOV, ghi âm | Plugin `video-edit` đã cài runtime (FFmpeg + bộ chép lời) — hoặc FFmpeg trong máy | Báo phần không đọc được, xin transcript |
| Chép lời tiếng Việt | Model chép lời đã tải (1,5–3GB, hỏi trước khi tải) | Như trên; lời máy chép có thể sai chữ |
| Xem TikTok / Facebook / Shopee / Maps | Extension Claude in Chrome, đăng nhập sẵn | Research Google, Meta Ads Library (connector), web; phần còn lại ghi "không truy cập được" |
| Nghe lời thoại video trên TikTok | Không làm được qua trình duyệt | Phụ đề/transcript hiển thị, hoặc bạn lưu file video gửi |
| Ghi Google Sheets | **Kết nối Google Sheets của Claude** (Connectors → Google Sheets → Connect) — mặc định từ 0.8.0, không cần Apps Script. Dự phòng: Apps Script | Lưu thử trên máy |
| Tải file lên Drive | ≤30MB/file | Bạn tự kéo vào Drive, gửi link |
| Số liệu đăng bài | Bạn nhập / file xuất / connector Ads | Agent không tự điền, ghi "thiếu" |
| Chạy | Claude Code (Desktop tab Code, terminal), Cowork | Claude chat thường không chạy plugin |
| Chuỗi, thứ tự, ưu tiên, phiên bản | Không cần thêm cột (lệnh ghi thẻ `[Chuỗi: …]` trong Ghi chú). Muốn cột riêng: thêm cột đúng tên `Chuỗi / Series`, `Thứ tự trong chuỗi`, `Ưu tiên`, `Loại chuyển đổi`, `Loại viết` (03 Calendar), `Phiên bản` (04 Production) | — |
| Rà soát quá tải | Số bài mỗi tuần theo Format / người (`nhap/nang-luc.json`) | Chỉ kiểm tiến độ bằng số ngày chuẩn bị giả định, ghi rõ là giả định |

## Cấu trúc
```
skills/       9 lệnh (chạy trong cuộc trò chuyện, dừng được để hỏi duyệt)
agents/       research-insight (Nhánh 1), research-content (Nhánh 2), writer, content-qa, tracking (subagent)
references/   viet/ (thư viện viết: chọn hướng viết, TikTok, YouTube Shorts/dài, quảng cáo, Facebook, Threads, Email/Zalo/Blog, Brief ảnh/video, chuyển thể, biên tập, QA theo loại)
              pheu (hành trình khách hàng, điểm nghẽn, Funnel Map/Matrix, 8 tuyến Content) · kien-thuc/ (kiến thức nền Fullstack Content: hệ thống, Marketing Plan, kênh & SEO Social, nguồn Content, phân phối & chuyển đổi, triển khai nội dung)
              lap-lich (PL08–PL12: khung tuần, tần suất, giờ đăng, lịch cuốn chiếu, lịch sản xuất, rà soát tuần, chẩn đoán theo cấp) ·
              ke-hoach-tinh-huong (PL01–PL07), nguyên tắc, brief, research (tổng quan, 2 nhánh, xử lý dữ liệu), loc-idea, chien-luoc, ke-hoach, viet-bai, kenh-format, content-package, do-luong, trang-thai, schema.json
bin/y-kien    làm sạch bình luận / review / Inbox: gộp trùng, che SĐT-email-tên, đếm cụm từ lặp
bin/video     đọc file video tham khảo: thông tin, lời thoại có mốc thời gian, khung hình, nhịp cắt (dùng FFmpeg + bộ chép lời của runtime video-edit)
bin/sheet     cổng đọc ghi DUY NHẤT (bin/sheetlib/) — tìm cột theo tên, cấp ID, chặn chuyển trạng thái sai, giữ 4 điểm duyệt, ghi _Log duyệt
tests/        run.sh (quy trình & Sheets) · uc.sh (12 Use Case) · sprint2.sh (Planning & Writing) · sprint3.sh (phễu & tuyến Content) · sprint4.sh (Strategy & Planning nhiều tầng) · google.sh (kết nối Google Sheets) · video.sh (đọc video) · kich-ban-nghiem-thu.md (nghiệm thu hội thoại)
templates/    apps-script.gs (gắn vào Google Sheets mẫu), mẫu workspace (business.md, brand.md, CLAUDE.md)
```

## Dữ liệu
Mỗi brand một workspace trên máy (`~/Content-Studio/<brand>/content-studio.json`). **Mỗi kỳ (tháng) một file Google Sheets** theo mẫu RBL — 8 tab, tiêu đề cột ở dòng 3:
00 Hướng dẫn · 00 Research Brief · 01 Research (Nhóm kho: Insight khách hàng / Content tham khảo / Cơ hội & Idea) · 02 Strategy (biểu mẫu + bảng Pillar × Kênh) ·
03 Calendar · 04 Production (mỗi dòng một phiếu việc, gồm cả phiếu viết) · 05 Distribution (mỗi lần đăng một dòng) · 06 Performance;
cộng 2 tab ẩn `_Config`, `_Log duyệt` (chỉ tạo khi người dùng đồng ý). Chi tiết: `references/trang-thai.md`.

- File Sheets là của người dùng: plugin **tìm cột theo tên**, giữ công thức, dropdown, định dạng; không tự tạo tab hay đổi cột.
  Thêm cột / đổi chỗ cột không sao; đổi tên cột → `sheet check` gợi ý, `sheet map` ghi nhớ; cột riêng được giữ nguyên.
- Duyệt: qua chat (`sheet approve` + lời xác nhận) **hoặc** người dùng tự chọn "Đã duyệt" trong Sheets (`sheet sync`). Muốn chắc chắn agent không tự duyệt:
  `sheet che-do-duyet tren-sheet` — khi đó chỉ người dùng chọn "Đã duyệt" trên Sheets mới có hiệu lực. Apps Script chặn mọi đường ghi
  khác vào cột duyệt.
- Chưa nối Sheets thì dữ liệu nằm ở `data/<kỳ>/` của workspace, mô phỏng đúng file mẫu (để thử).
- Link Web App và mã kết nối chỉ lưu ở `content-studio.json` trên máy người dùng — không chia sẻ file đó.

## Phát triển
- Cấu trúc chuẩn ở `references/schema.json` (tên tab, cột, dropdown, chuyển bước, điểm duyệt, cột được bảo vệ). Đổi file mẫu → sửa schema +
  danh sách bảo vệ trong `templates/apps-script.gs`, chạy `bash tests/run.sh`.
- Khung mẫu để thử / dạy: `bin/sheet --ws <workspace-trống> seed-demo` (dòng minh hoạ, chỗ `[ ]` để điền).
- Thử nhanh không cần Google: `bin/sheet ws-init /tmp/thu --brand Thu` rồi `CONTENT_STUDIO=/tmp/thu bin/sheet status`. Kiểm thử: `bash tests/run.sh`.
- Tăng version ở cả `plugin.json` và `marketplace.json` khi phát hành.
