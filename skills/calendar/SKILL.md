---
name: calendar
description: >-
  Content Planning — từ Content Strategy đã duyệt chọn Idea phù hợp trong kỳ, phát triển thành chủ đề và chuỗi Content, xác định Content gốc và kế hoạch tái định dạng đa kênh, phân bổ theo Pillar/phễu/kênh/nguồn lực, sắp lịch đăng thực tế, tự kiểm tra rồi trình Duyệt 02 (duyệt toàn bộ hoặc từng nhóm bài). Dùng khi người dùng gõ /content-agent:calendar, nói "lên content calendar", "lịch content tháng tới", "chọn bài để làm tuần này", "lập kế hoạch nội dung".
argument-hint: "[khoảng thời gian]"
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/bin/sheet:*), Read, Write
---

# Content Calendar → DUYỆT 02

**Lệnh `sheet`** = `${CLAUDE_PLUGIN_ROOT}/bin/sheet`. Đọc trước: `${CLAUDE_PLUGIN_ROOT}/references/nguyen-tac.md`, `ke-hoach.md` (làm đúng 5 bước),
`kenh-format.md`. Luôn nói tiếng Việt.

## Điều kiện và đầu vào
- `sheet get Strategy "Trạng thái=Đã duyệt" --json`, bảng con: `sheet get Strategy_kenh "Strategy ID=ST-vN"`, `sheet get Strategy_pillar "Strategy ID=ST-vN"`.
  Không có Strategy đã duyệt → đề xuất `/content-agent:strategy` (hoặc người dùng tự đưa định hướng đã xác nhận — ghi rõ là giả định).
- Idea: `sheet get Idea "Trạng thái=Ưu tiên|Mới|Cần kiểm chứng|Chưa chọn" --json`. Lịch cũ, Performance để tránh trùng và học kết quả.
- Hỏi: khoảng thời gian (mặc định 4 tuần tới), số bài làm được/tuần, ai phụ trách, hoạt động/mốc bán hàng **đã xác nhận** (nếu có).

## Bước 1–5 — Theo `ke-hoach.md`
1. Chọn Idea → 4 nhóm (trong kỳ / kỳ sau / cần dữ liệu / không phù hợp). Idea `Mới` đáng làm → hỏi người dùng chọn (gate KHO) trước.
2. Topic, Angle, giai đoạn, thông điệp, Format, kênh chính, CTA, chuỗi.
3. Content gốc + phiên bản tái định dạng có lý do (`Yêu cầu phiên bản`).
4. Phân bổ 4 góc, giải thích lý do. 5. Lịch đăng thực tế; không tự tạo sự kiện/khuyến mãi/deadline.
Ghi: `sheet add Lich_phien_ban --json '{"Strategy ID":"ST-vN","Khoảng thời gian":"…"}'` → `nhap/calendar.json` → `sheet add Calendar --file …`
(gốc trước, phiên bản sau với `Parent Content ID`). Rồi `sheet update LICH-vN --json '{"Phân bổ":…,"Lý do phân bổ":…,"Tự kiểm tra":…,"Việc cần chuẩn bị trước sản xuất":…,"Số Content gốc":…,"Số phiên bản":…}'`.

## DUYỆT 02
Tự kiểm 7 điểm (`ke-hoach.md`). `sheet move LICH-vN "Chờ duyệt"`. Trình theo tuần (ngày · gốc · kênh · format · phiên bản · loại sản xuất · CTA · lý do)
+ phân bổ + việc cần chuẩn bị. Hỏi: "Duyệt toàn bộ lịch, hay duyệt trước một nhóm bài?" **Dừng, chờ trả lời.**
- Toàn bộ → `sheet approve LICH-vN --gate 02 --decision duyet --xac-nhan "<lời người dùng>"`.
- Một nhóm → thêm `--items CT-001,CT-004`. Nhóm sau duyệt tiếp bằng lệnh tương tự.
- Bỏ bài → `sheet move CT-xxx "Đã huỷ"`. Sửa → `--decision sua`, chỉnh, `sheet move LICH-vN "Chờ duyệt"`, trình lại.
Sau duyệt Content sang `01. Đã lên lịch`, Idea sang `Đã chọn`.

## Báo cáo
Theo cuối `ke-hoach.md`. **Không tự viết bài khi Calendar chưa duyệt.** Duyệt xong → gợi ý `/content-agent:write`.
