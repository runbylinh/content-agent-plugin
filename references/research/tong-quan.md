# Quy trình Research của Agent Content — tổng quan

**Agent Research không có nhiệm vụ tìm càng nhiều thông tin càng tốt.** Nhiệm vụ là tìm đủ bằng chứng để Marketer biết:
khách hàng thực sự quan tâm điều gì · thị trường đang nói về điều đó như thế nào · hướng Content nào đáng khai thác · vì sao nên ưu tiên ·
điều gì còn phải kiểm chứng. Chỉ nghiên cứu Content — không mở rộng sang Market Research tổng thể.

## Luồng chạy lần đầu
**Research Brief → Chốt phạm vi → Đọc kho hiện có → Quét hai nhánh → Lưu dữ liệu → Làm sạch → Đối chiếu → Cập nhật ba kho → Báo cáo.**

| Bước | Ai | Tài liệu |
|---|---|---|
| 1. Research Brief, đề xuất phạm vi | Agent nháp, **người dùng xác nhận** (gate BRIEF) | `brief-mau.md` |
| 2. Đọc kho hiện có để tránh nghiên cứu lại | Agent | `chuan-hoa-ghi-kho.md` |
| 3. Nhánh 1 — Insight khách hàng: nhu cầu tìm kiếm + Customer Voice | Subagent `research-insight` | `nhanh-1-insight-khach-hang.md` |
| 4. Nhánh 2 — Cách thị trường triển khai Content: Content đối thủ & creator + Quảng cáo & Offer | Subagent `research-content` | `nhanh-2-cach-trien-khai.md` |
| 5. Ghi dữ liệu truy xuất được · làm sạch, chống trùng · tìm mẫu lặp | Subagent + bộ điều phối | `chuan-hoa-ghi-kho.md` |
| 6. **Đối chiếu giữa hai nhánh** (bước quan trọng nhất) · đánh giá độ tin cậy | Bộ điều phối | `chuan-hoa-ghi-kho.md` |
| 7. Phát triển Cơ hội & Idea | Bộ điều phối | `../loc-idea.md` |
| 8. Báo cáo · người dùng chọn Idea ưu tiên (gate KHO) | Agent trình, **người dùng chọn** | `chuan-hoa-ghi-kho.md` |

Không bắt buộc quét mọi nền tảng — chọn nguồn theo ngành và mục đích research.

## Ba kho đầu ra (tab trên Google Sheets)
| Kho | Tab | Trả lời |
|---|---|---|
| Insight khách hàng | tab `01 Research`, Nhóm kho = Insight khách hàng | Khách cần gì, tại sao quan tâm, điều gì cản họ hành động? |
| Content tham khảo | tab `01 Research`, Nhóm kho = Content tham khảo | Cách triển khai nào đáng học hỏi và chúng hoạt động ra sao? |
| Cơ hội & Idea | tab `01 Research`, Nhóm kho = Cơ hội & Idea | Nên làm gì, vì sao — **đầu ra quan trọng nhất** để chuyển sang Strategy và Calendar |
`01 Research · Dữ liệu gốc` và `01 Research · Brief` là lớp bằng chứng phục vụ ba kho, không phải đầu ra thứ tư.
**Một Idea phải truy ngược được ít nhất tới một phát hiện Research làm căn cứ** (`sheet trace RS-…`).

## Chạy định kỳ (hằng tuần hoặc theo yêu cầu)
1. Đọc bản ghi đang có. 2. Quét nguồn trong phạm vi Brief đã chốt. 3. Phát hiện nội dung mới, thay đổi, mẫu lặp.
4. Cập nhật bằng chứng hoặc tạo bản ghi mới nếu cần. 5. Đánh dấu Insight/Idea cần kiểm tra lại (`Cần kiểm chứng`). 6. Gửi báo cáo ngắn.
Không bắt buộc tuần nào cũng có Idea mới. Mức tham khảo: khoảng 10–15 phát hiện đáng giữ mỗi tuần trên toàn bộ nhóm nguồn — không phải chỉ tiêu.

## Khi người dùng chỉ yêu cầu Research
Hoàn thành ba kho và **dừng**. Không tự chuyển sang Strategy, Calendar hay viết bài.
Khi sau đó người dùng yêu cầu Strategy, Agent đọc lại **toàn bộ kho Research liên quan**, không chỉ Idea mới của lần chạy gần nhất.

## Người dùng kiểm soát ở đâu
- **Trước Research:** xác nhận phạm vi — nghiên cứu ai, sản phẩm gì, thị trường nào, nguồn nào, khoảng thời gian nào.
- **Sau Research:** đúng đối tượng và sản phẩm chưa? phát hiện quan trọng có nguồn không? nguồn nào bị chặn, dữ liệu nào thiếu?
  Cơ hội/Idea nào đáng ưu tiên, cần kiểm chứng thêm hoặc không phù hợp? **Không cần duyệt từng dữ liệu thô.**
- **Khi sang Strategy:** người dùng duyệt khách hàng mục tiêu, chủ đề lớn, thông điệp và kênh (Duyệt 01).

Phiên chính có thể giao phần thu thập cho subagent để tránh quá dài. Khả năng điều khiển Chrome của subagent phải được kiểm thử trong môi
trường sử dụng. Kết quả phải ghi về Google Sheets, không chỉ trả về một đoạn văn dài trong chat.
