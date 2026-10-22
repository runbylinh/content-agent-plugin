# Chế độ kết nối Google Sheets (không Apps Script)

Dùng khi `sheet info` có `"backend": "google"`. Agent đọc ghi file Google Sheets của người dùng qua **kết nối Google Sheets của Claude**
(công cụ `get_spreadsheet`, `get_values`, `update_spreadsheet`). Lệnh `sheet` chạy trên bản đọc lưu ở máy, vẫn giữ đủ luật
(cột theo tên, không ghi ô công thức, đúng chuyển trạng thái, điểm duyệt) và chỉ in ra **đúng các ô cần ghi**.

## Vòng làm việc — luôn theo thứ tự
1. **Đọc (pull)** — đầu phiên, và mỗi khi người dùng nói đã sửa / đã duyệt trên Sheets:
   - `sheet pull-plan [Tab…]` (không ghi Tab = đọc tất cả; chỉ cần vài tab thì ghi tên chuẩn: `Calendar Production`).
   - `get_spreadsheet` (fields: `sheets.properties.sheetId`, `sheets.properties.title`, `sheets.properties.hidden`) để có tên tab + sheetId.
   - `get_values` từng vùng `doc_cac_vung` (tab chưa có trong file thì bỏ qua).
   - Ghi **nguyên văn** kết quả vào `nhap/_doc-sheets.json`:
     `{"sheets": [...tên tab], "hidden": [...tab ẩn], "sheet_ids": {"<tab>": sheetId}, "values": {"<tab>": <mảng values>}}`
   - `sheet pull --file nhap/_doc-sheets.json`.
2. **Làm việc** bằng các lệnh `sheet` như bình thường (add, update, move, approve, strategy…). Các thay đổi dồn vào hàng chờ.
3. **Ghi (push)** — sau mỗi nhóm việc, **trước khi trình người dùng duyệt** và **trước khi kết thúc phiên**:
   - `sheet push` → thường là **một** lệnh `update_spreadsheet` với mảng `requests` → gửi **nguyên văn** mảng đó (không thêm, bớt, sửa ô nào).
   - Thành công → `sheet push --xong`. Lỗi → báo người dùng, **không** chạy `--xong`, thử lại `sheet push`.

## Quy tắc
- **Không bao giờ** ghi vào Google Sheets bằng tay ngoài các lệnh `sheet push` in ra — mọi luật duyệt nằm ở lệnh `sheet`.
  Đặc biệt không tự ghi "Đã duyệt", người duyệt, ngày duyệt.
- Còn hàng chờ thì `sheet pull` bị chặn (tránh mất thay đổi) → push trước.
- Mặc định chế độ duyệt **trên Sheets** (`sheet che-do-duyet`): agent không ghi được duyệt 01–04; người dùng tự chọn "Đã duyệt"
  trong file → pull → `sheet sync`.
- File lớn: chỉ pull tab cần cho việc đang làm (vd viết bài: `Calendar Production Research`).
- Không có công cụ `get_values` / `update_spreadsheet` trong phiên → nhờ người dùng bật **Connectors → Google Sheets**, rồi thử lại. Không đoán dữ liệu.
- Google Doc cho bản viết dài và tải file lên Drive không tự làm được ở chế độ này: lưu bản viết trong ô, hoặc dùng kết nối Google Drive nếu có.
