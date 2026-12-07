# Content gốc, phiên bản, Brief sản xuất, Content Package

## A–B. Bản viết
Quy trình viết, các dạng nội dung và cột lưu ở `viet-bai.md`. Bản viết nằm ở phiếu viết (Loại nhiệm vụ Writing/Reformat) tab `04 Production`,
không ghi nội dung dài vào Calendar.

Mẫu chi tiết theo loại: `viet/brief-anh.md` (ảnh đơn, carousel, thumbnail, ảnh quảng cáo) và `viet/brief-video.md` (video ngắn, YouTube dài, quảng cáo, chuyển thể).

## C. Brief Image (cột `Brief ảnh / video` trong phiếu viết; phiếu ảnh tự nhận khi tạo)
```
BRIEF IMAGE — <CT-ID>
Mục tiêu: <ảnh cần khiến người xem làm gì>
Kênh / format / số trang: <Facebook carousel 4:5, 7 trang>
Kích thước xuất: <1080x1350 px, PNG>
Chữ trên ảnh (đã duyệt, giữ nguyên):
  Trang 1: ...
  Trang 2: ...
Bố cục đề xuất: <tiêu đề lớn trên, ảnh thật dưới…>
Phong cách: <theo brand.md / tham khảo RS-… nhóm Content tham khảo (chỉ tham khảo bố cục, không sao chép)>
Tư liệu: <link ảnh sản phẩm thật / logo> · Còn thiếu: <…>
Phiên bản cần xuất: <4:5 cho FB/IG, 9:16 cho story>
Hạn: <yyyy-mm-dd>
Không được: <đổi chữ, thêm giá/khuyến mãi không có trong nội dung, dùng ảnh sản phẩm giả>
```

## D. Brief Video (cột `Brief ảnh / video` trong phiếu viết; khớp đầu vào plugin `video-edit`)
```
BRIEF VIDEO — <CT-ID>
Kênh: <TikTok / Reels / Shorts / YouTube>   Tỷ lệ: <9:16 / 16:9>   Thời lượng: <≤ 60s>
Mục tiêu / CTA: <lưu bài / nhắn tin / ghé shop…>
Hook (3 giây đầu): lời nói "<…>" · chữ màn hình "<…>"
Kịch bản / lời thoại (đã duyệt — dùng làm script cho video-edit):
  [Cảnh 1] lời: … | hình: … | chữ màn hình: …
  [Cảnh 2] …
Shot list cần quay / footage: <…> · Footage đã có: <link Drive> · Còn thiếu: <…>
B-roll gợi ý: <…>
Phong cách: <theo brand kit / năng động / tối giản>
Phụ đề: <có, theo brand>  Nhạc: <theo brand / không>
Các bản cần xuất: <bản chính 9:16; bản cắt 15s cho Ads…>
Hạn: <yyyy-mm-dd>
```
Map sang `video-edit`: Kênh → `--platform`, Thời lượng → `--length`, Phong cách → `--style`, Mục tiêu/CTA → `--goal`,
Kịch bản → file script (`nhap/CT-xxx-script.md`), Footage → đường dẫn video thô.

## E. Tư liệu
Link tư liệu có sẵn vào `Tư liệu`, phần chưa có vào `Tư liệu còn thiếu`: ảnh sản phẩm thật, footage, logo, số liệu cần xác minh. **Không bịa hình ảnh/thông tin sản phẩm thật.**

## F. Content Package (bàn giao cho Agent Image/Video)
Một phiếu `Production` cho mỗi phiên bản cần ảnh/video, gồm tối thiểu:
Content ID → Kênh → Format → Nội dung đã duyệt (cột `Nội dung chữ trên sản phẩm`) → Brief → Tư liệu → Yêu cầu đầu ra (`Thông số đầu ra`)
→ Hạn hoàn thành → Trạng thái.
Một Content cần cả ảnh và video → 2 phiếu độc lập (2 dòng TASK- trong 04 Production).

## G. Checklist QA chữ (subagent content-qa dùng)
1. Chính tả, dấu tiếng Việt, tên riêng, thương hiệu, số.
2. Đúng Topic, Angle, thông điệp đã duyệt ở Calendar; Hook có trong 1–3 câu đầu.
3. CTA có, rõ, khớp Điểm đến.
4. Không hứa sai: giá, chính sách, khuyến mãi, chứng nhận phải có nguồn (business.md hoặc người dùng). Không bịa số liệu.
5. Đúng brand.md: xưng hô, từ cấm, giọng.
6. Đúng đặc tả kênh (độ dài, số trang, tỷ lệ).
7. Không chép nguyên câu của đối thủ (so với REF liên quan).
8. Brief đủ trường; tư liệu thiếu đã được liệt kê.
9. Kịch bản video: mỗi cảnh có lời thoại, cảnh quay, text màn hình; carousel: mỗi trang một ý, có trang mở và trang kết.
10. Phiên bản đa kênh không giống hệt nhau; không bê nguyên lời thoại lên ảnh.
