#!/usr/bin/env bash
# Kiểm thử theo 12 Use Case (Sprint 01) — tầng dữ liệu & công cụ, trên kho thử local (không đụng Google Sheets thật).
# Phần "agent hiểu đúng yêu cầu / viết hay" cần chạy hội thoại thật: xem tests/kich-ban-nghiem-thu.md.
# Chạy: bash tests/uc.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; WS="$TMP/ws"
S() { python3 "$ROOT/bin/sheet" --ws "$WS" "$@"; }
PASS=0; FAIL=0
ok()   { local n="$1"; shift; if out=$("$@" 2>&1); then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n"; echo "$out" | sed 's/^/      /' | head -8; fi; }
deny() { local n="$1"; shift; if out=$("$@" 2>&1); then FAIL=$((FAIL+1)); echo "FAIL  $n (lẽ ra bị chặn)"; echo "$out" | sed 's/^/      /' | head -5; else PASS=$((PASS+1)); echo "PASS  $n  → $(echo "$out" | head -1 | cut -c1-100)"; fi; }
has()  { local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n (thiếu '$p')"; echo "$out" | sed 's/^/      /' | head -8; fi; }
hasnt(){ local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then FAIL=$((FAIL+1)); echo "FAIL  $n (không được có '$p')"; else PASS=$((PASS+1)); echo "PASS  $n"; fi; }
last() { S get "$1" --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['$2'])"; }
FF="$HOME/.video-agent/env/bin/ffmpeg"; [ -x "$FF" ] || FF="$(command -v ffmpeg || true)"

python3 "$ROOT/bin/sheet" ws-init "$WS" --brand "Thương hiệu thử" --ky 2611 >/dev/null
BRF() { S brief-nhanh --json "{\"Mục tiêu đợt research\":\"$1\",\"Nhánh 2 – Đối thủ, Creator × Keyword\":\"$2\",\"Nhánh 1 – Kênh × Keyword (tiếng nói khách hàng)\":\"$2\"}" --xac-nhan "$3" >/dev/null && last Brief "Brief ID"; }

echo "=== UC01 · Một video tham khảo → kịch bản mới"
if [ -n "$FF" ]; then
  "$FF" -y -hide_banner -loglevel error -f lavfi -i "color=c=red:s=720x1280:d=3" -f lavfi -i "color=c=blue:s=720x1280:d=3" -filter_complex "[0][1]concat=n=2:v=1:a=0[v]" -map "[v]" -c:v libx264 -pix_fmt yuv420p "$TMP/mau.mp4"
  ok   "đọc file MP4 (không tiếng → báo rõ)" python3 "$ROOT/bin/video" phan-tich "$TMP/mau.mp4" --out "$WS/nhap/tham-khao"
  has  "bản ghi nêu không có lời thoại" "không có lời thoại" cat "$WS/nhap/tham-khao/mau/ban-ghi.md"
  FP=$(python3 -c "import json; print(json.load(open('$WS/nhap/tham-khao/mau/ket-qua.json'))['thong_tin']['ma_tep'])")
else FP="sha256:0000000000000001"; echo "SKIP  (không có FFmpeg) phần đọc video"; fi
B1=$(BRF "Phân tích Content tham khảo: video mẫu — cách mở đầu" "File người dùng gửi" "phân tích video này rồi viết kịch bản cho brand tôi")
ok   "lưu Content tham khảo có mã tệp" S add Research --json "{\"Brief ID\":\"$B1\",\"Nhóm kho\":\"Content tham khảo\",\"Nguồn / nền tảng\":\"File người dùng gửi\",\"Topic / Hook / Angle / Format\":\"Hook: câu hỏi\",\"Mức kết luận\":\"Quan sát\",\"Ghi chú / giới hạn\":\"Phân tích tham khảo · Mã tệp: $FP · Chưa đọc được: lời thoại\"}"
R1=$(last Research "Research ID")
deny "gửi lại cùng video → chặn trùng" S add Research --json "{\"Brief ID\":\"$B1\",\"Nhóm kho\":\"Content tham khảo\",\"Ghi chú / giới hạn\":\"Mã tệp: $FP\"}"
ok   "phân tích lại lần mới (--lan-moi) → phiên bản nối dòng cũ" S add Research --lan-moi --json "{\"Brief ID\":\"$B1\",\"Nhóm kho\":\"Content tham khảo\",\"Ghi chú / giới hạn\":\"Mã tệp: $FP\"}"
has  "dòng mới ghi Lần phân tích 2 + dẫn dòng cũ" "Lần phân tích 2" S show "$(last Research 'Research ID')"
ok   "viết kịch bản lẻ (không Strategy/Calendar)" S request --json "{\"Kênh chính\":\"TikTok\",\"Format gốc\":\"Video ngắn\",\"Chủ đề (Topic)\":\"Hướng A\",\"Ghi chú\":\"Từ Content tham khảo $R1\"}" --xac-nhan "viết hướng A"
C1=$(last Calendar "Content ID")
ok   "phiếu viết" S add Production --json "{\"Content ID\":\"$C1\",\"Hook / Caption / Kịch bản\":\"[Cảnh 1] …\",\"Ghi chú\":\"Học từ $R1 · Khác mẫu: ví dụ riêng\"}"
deny "chưa duyệt chữ → không giao Agent Video" S add Production --json "{\"Content ID\":\"$C1\",\"Loại nhiệm vụ\":\"Dựng video\"}"

echo "=== UC02 · Một kênh TikTok → định hướng & cấu trúc"
B2=$(BRF "Nghiên cứu kênh TikTok @kenh-a — cấu trúc kịch bản" "TikTok: @kenh-a — 3 video" "nghiên cứu kênh này")
ok   "ghi 3 video (1 video không truy cập được)" S add Research --json "[{\"Brief ID\":\"$B2\",\"Nhóm kho\":\"Content tham khảo\",\"Link nguồn\":\"https://www.tiktok.com/@kenh-a/video/1\",\"Chỉ số công khai\":\"12K view (xem 22/10)\",\"Mức kết luận\":\"Dữ liệu gốc\",\"Ghi chú / giới hạn\":\"Nổi bật\"},{\"Brief ID\":\"$B2\",\"Nhóm kho\":\"Content tham khảo\",\"Link nguồn\":\"https://www.tiktok.com/@kenh-a/video/2\",\"Mức kết luận\":\"Dữ liệu gốc\",\"Ghi chú / giới hạn\":\"Gần đây · lời thoại: chưa đọc (không có phụ đề)\"},{\"Brief ID\":\"$B2\",\"Nhóm kho\":\"Content tham khảo\",\"Link nguồn\":\"https://www.tiktok.com/@kenh-a/video/3\",\"Mức kết luận\":\"Dữ liệu gốc\",\"Ghi chú / giới hạn\":\"Không truy cập được — trang yêu cầu đăng nhập\"}]"
V1=$(S get Research "Link nguồn~kenh-a/video/1" --json | python3 -c "import json,sys; print(json.load(sys.stdin)[0]['Research ID'])")
ok   "dòng định hướng kênh + cấu trúc kịch bản" S add Research --json "[{\"Brief ID\":\"$B2\",\"Nhóm kho\":\"Content tham khảo\",\"Quan sát / trích dẫn gốc\":\"Định hướng kênh @kenh-a: …\",\"Reference ID liên quan\":\"$V1\",\"Mức kết luận\":\"Quan sát\",\"Ghi chú / giới hạn\":\"Đã xem 2/3 video\"},{\"Brief ID\":\"$B2\",\"Nhóm kho\":\"Content tham khảo\",\"Quan sát / trích dẫn gốc\":\"Cấu trúc kịch bản: Nêu nghịch lý\",\"Số lần lặp trong mẫu\":\"2/2 video đọc được\",\"Reference ID liên quan\":\"$V1\",\"Mức kết luận\":\"Tín hiệu lặp lại\"}]"
has  "truy ngược cấu trúc → video nguồn" "$V1" S trace "$(last Research 'Research ID')"
has  "tìm lại cấu trúc đã lưu (bộ nhớ nguồn)" "Cấu trúc kịch bản" S tim-lien-quan "cấu trúc kịch bản"

echo "=== UC03 · Comment/review → Insight & Content"
printf 'Tên,Bình luận\nA,Áo này size M mặc vừa người 50kg không shop?\nB,Áo này size M mặc vừa người 50kg không shop??\nC,ship về Đà Nẵng mấy ngày\nD,có bị phai màu khi giặt không\nE,😍😍\n' > "$TMP/cmt.csv"
ok   "làm sạch bình luận" python3 "$ROOT/bin/y-kien" lam-sach "$TMP/cmt.csv" --nguon "TikTok @thu" --out "$WS/nhap/y-kien/cmt"
has  "gộp trùng, đếm lặp" "(×2)" cat "$WS/nhap/y-kien/cmt/y-kien.md"
B3=$(BRF "Customer Voice: bình luận video @thu" "Bình luận TikTok @thu (file người dùng gửi)" "phân tích comment này rồi gợi ý video")
ok   "ghi Insight: quan sát tách giả thuyết" S add Research --json "{\"Brief ID\":\"$B3\",\"Nhóm kho\":\"Insight khách hàng\",\"Nhánh nghiên cứu\":\"Tiếng nói khách hàng\",\"Quan sát / trích dẫn gốc\":\"YK-001 (×2) hỏi size theo cân nặng\",\"Vấn đề / nhu cầu\":\"Không biết chọn size\",\"Insight / giả thuyết\":\"Giả thuyết: lo mua sai size\",\"Số lần lặp trong mẫu\":\"2/4\",\"Mức kết luận\":\"Tín hiệu lặp lại\"}"
ok   "Idea FAQ (chưa vào lịch)" S add Research --json "{\"Brief ID\":\"$B3\",\"Nhóm kho\":\"Cơ hội & Idea\",\"Cơ hội / Idea\":\"Series: chọn size theo cân nặng\",\"Insight ID liên quan\":\"$(last Research 'Research ID')\",\"Trạng thái Research\":\"Idea đề xuất\"}"

echo "=== UC08 · Inbox/CSKH → Content chuyển đổi (che thông tin cá nhân)"
printf 'Chị Lan 0912345678: giá bao nhiêu, có ship COD không\nanh Minh minh@gmail.com hỏi có bảo hành không\nGIÁ BAO NHIÊU, có ship cod không\nchưa mua vì sợ không vừa\n' > "$TMP/inbox.txt"
ok   "làm sạch Inbox" python3 "$ROOT/bin/y-kien" lam-sach "$TMP/inbox.txt" --nguon "Inbox Fanpage T10" --out "$WS/nhap/y-kien/inbox"
hasnt "không còn SĐT trong dữ liệu đã làm sạch" "0912345678" cat "$WS/nhap/y-kien/inbox/y-kien.md"
hasnt "không còn email" "minh@gmail.com" cat "$WS/nhap/y-kien/inbox/y-kien.md"
hasnt "che tên sau cách xưng hô (chị Lan, anh Minh)" "Lan\|Minh" cat "$WS/nhap/y-kien/inbox/y-kien.md"
has  "câu hỏi giá/COD gần giống → hiện thành cụm từ lặp để gom nhóm" '"gia bao nhieu" × 2' cat "$WS/nhap/y-kien/inbox/y-kien.md"

echo "=== UC09 · Search demand → Content Series"
B9=$(BRF "Nhu cầu tìm kiếm: chọn size quần áo cũ" "Google Search gợi ý, TikTok Search" "khách đang tìm gì về chọn size")
ok   "ghi câu hỏi tìm kiếm (không có search volume)" S add Research --json "{\"Brief ID\":\"$B9\",\"Nhóm kho\":\"Insight khách hàng\",\"Nhánh nghiên cứu\":\"Nhu cầu tìm kiếm\",\"Nguồn / nền tảng\":\"Google gợi ý\",\"Link nguồn\":\"https://www.google.com/search?q=chon+size+ao\",\"Quan sát / trích dẫn gốc\":\"cách chọn size áo theo cân nặng; size M bao nhiêu kg\",\"Mức kết luận\":\"Dữ liệu gốc\",\"Ghi chú / giới hạn\":\"Không có số lượt tìm kiếm — Google không hiển thị\"}"
has  "dữ liệu cũ về size được tìm lại (tránh research lại)" "size" S tim-lien-quan size

echo "=== UC10 · Ads/Offer đối thủ"
B10=$(BRF "Ads & Offer đối thủ X" "Meta Ads Library: thương hiệu X" "phân tích quảng cáo đối thủ X")
ok   "ghi quảng cáo (Quảng cáo & Offer), không CPA/ROAS" S add Research --json "{\"Brief ID\":\"$B10\",\"Nhóm kho\":\"Content tham khảo\",\"Nhánh nghiên cứu\":\"Quảng cáo & Offer\",\"Nguồn / nền tảng\":\"Meta Ads Library · X\",\"Link nguồn\":\"https://www.facebook.com/ads/library/?id=1\",\"Quan sát / trích dẫn gốc\":\"Bản đồ Offer: lời hứa giao 2h · freeship · CTA Mua ngay\",\"Mức kết luận\":\"Quan sát\",\"Ghi chú / giới hạn\":\"Quảng cáo chạy từ 01/10 — không suy ra hiệu quả/ngân sách\"}"

echo "=== UC11 · So sánh nhiều kênh"
ok   "dòng so sánh dẫn tới định hướng từng kênh" S add Research --json "{\"Brief ID\":\"$B2\",\"Nhóm kho\":\"Content tham khảo\",\"Quan sát / trích dẫn gốc\":\"So sánh kênh: @kenh-a · @kenh-b — khoảng trống: hướng dẫn chọn size\",\"Reference ID liên quan\":\"$V1\",\"Mức kết luận\":\"Quan sát\",\"Ghi chú / giới hạn\":\"Chỉ số xem khác ngày — không xếp hạng\"}"

echo "=== Chuẩn bị số liệu đăng (UC04, UC05)"
python3 - "$WS" <<'PY'
import json,sys
ws=sys.argv[1]; d=f"{ws}/data/2611"
cal=json.load(open(f"{d}/03 Calendar.json",encoding="utf-8")); per=json.load(open(f"{d}/06 Performance.json",encoding="utf-8"))
def row(h,v): r={k:"" for k in h}; r.update(v); return r
for i,(lead,view,goal) in enumerate([(30,8000,"Lead"),(4,9000,"Lead"),(5,7000,"Lead"),(3,20000,"Lead"),(0,500,"")],start=101):
    cid=f"CT-2611-{i}"
    cal["rows"].append(row(cal["headers"],{"Content ID":cid,"Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":f"Bài {i}","Mục tiêu Content":goal,"Trạng thái Content":"Đã đăng","Trạng thái duyệt Calendar":"Đã duyệt"}))
    per["rows"].append(row(per["headers"],{"Performance ID":f"PER-2611-{i}","Content ID":cid,"Kênh":"TikTok","Mốc đo":"7 ngày","Organic / Paid":"Organic","Lượt xem":str(view),"Lead":str(lead) if i!=105 else "","Độ tin cậy dữ liệu":"Một phần"}))
json.dump(cal,open(f"{d}/03 Calendar.json","w",encoding="utf-8"),ensure_ascii=False); json.dump(per,open(f"{d}/06 Performance.json","w",encoding="utf-8"),ensure_ascii=False)
PY

echo "=== UC04 · Bài hiệu quả → series"
has  "so Lead với trung vị cùng kênh+format+mốc" "Lead: 30" S hieu-qua CT-2611-101
has  "nêu chênh lệch so với nhóm" "+" S hieu-qua CT-2611-101 --chi-so Lead
has  "nhắc: chênh lệch không phải nguyên nhân" "không chứng minh nguyên nhân" S hieu-qua CT-2611-101
ok   "bài phát triển dẫn về bài gốc" S request --json '{"Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Phần 2","Ghi chú":"Phát triển từ CT-2611-101 (Lead cao hơn nhóm)"}' --xac-nhan "phát triển thêm 5 bài từ video này"
has  "tìm lại bài gốc + số liệu khi viết tiếp" "PER-2611-101" S tim-lien-quan "Bài 101"

echo "=== UC05 · Bài kém → chẩn đoán"
has  "bài view cao nhưng Lead thấp: hiện cả hai, không gọi flop" "Lượt xem: 20000" S hieu-qua CT-2611-104
has  "thiếu mục tiêu → không kết luận đạt/không đạt" "Chưa có mục tiêu" S hieu-qua CT-2611-105
has  "liệt kê chỉ số thiếu" "Thiếu:" S hieu-qua CT-2611-105

echo "=== UC06 · Video dài → bộ content đa kênh"
if [ -n "$FF" ]; then
  "$FF" -y -hide_banner -loglevel error -f lavfi -i "testsrc2=s=1280x720:d=150" -f lavfi -i "sine=f=300:d=150" -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac "$TMP/workshop.mp4"
  ok   "đọc video dài (--dai)" python3 "$ROOT/bin/video" phan-tich "$TMP/workshop.mp4" --dai --khong-phien-am --out "$WS/nhap/nguon"
fi
ok   "bài cắt từ đoạn có timestamp nguồn" S request --json '{"Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Đoạn 1","Ghi chú":"Nguồn: workshop.mp4 [12:30–14:05]"}' --xac-nhan "đọc workshop và viết 10 kịch bản TikTok"
has  "timestamp nguồn được lưu" "12:30–14:05" S show "$(last Calendar 'Content ID')"

echo "=== UC07 · Ý tưởng thô → bài hoàn chỉnh"
ok   "bài từ ý tưởng thô (không cần lịch)" S request --json '{"Kênh chính":"Facebook","Format gốc":"Bài chữ","Chủ đề (Topic)":"Chuyện khách đầu tiên","Ghi chú":"Ý tưởng thô của người dùng — giữ giọng kể"}' --xac-nhan "viết giúp tôi ý này thành bài"
C7=$(last Calendar "Content ID")
ok   "phiếu viết" S add Production --json "{\"Content ID\":\"$C7\",\"Hook / Caption / Kịch bản\":\"Bài viết …\"}"
ok   "trình Duyệt 03" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move $C7 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move $C7 'Chờ duyệt chữ'"
deny "bài độc lập vẫn không bỏ qua Duyệt 03" S approve "$C7" --gate 04 --decision duyet --xac-nhan "ok"

echo "=== UC12 · Product/Campaign Brief → Plan & Calendar"
deny "lập lịch chiến dịch khi chưa có Strategy duyệt" S add Calendar --json '{"Content Pillar":"Ra mắt","Kênh chính":"TikTok","Format gốc":"Video ngắn","Campaign / Hoạt động":"Mở bán sản phẩm A"}'
ok   "Strategy kỳ có chiến dịch" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' strategy set --json '{\"Strategy ID\":\"ST-2611\",\"Kỳ triển khai\":\"T11\",\"Mục tiêu Content & KPI\":\"Lead mở bán\",\"Nhóm khách ưu tiên\":\"Nữ 18–25\",\"Thông điệp chính của kỳ\":\"…\",\"Kênh chủ lực & vai trò\":\"TikTok\",\"Campaign / hoạt động trọng điểm\":\"Mở bán sản phẩm A 15/11 (đã xác nhận)\"}' && python3 '$ROOT/bin/sheet' --ws '$WS' strategy plan --json '[{\"Content Pillar\":\"Ra mắt\",\"Kênh\":\"TikTok\",\"Format chủ đạo\":\"Video ngắn\"}]' && python3 '$ROOT/bin/sheet' --ws '$WS' move ST-2611 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' approve ST-2611 --gate 01 --decision duyet --xac-nhan 'duyệt strategy'"
ok   "bài chiến dịch vào lịch" S add Calendar --json '{"Content Pillar":"Ra mắt","Kênh chính":"TikTok","Format gốc":"Video ngắn","Campaign / Hoạt động":"Mở bán sản phẩm A","Chủ đề (Topic)":"Teaser"}'
C12=$(last Calendar "Content ID")
deny "chưa Duyệt 02 → chưa viết theo kế hoạch" S add Production --json "{\"Content ID\":\"$C12\"}"

echo "=== Kỹ thuật"
deny "thiếu cột ID (đổi tên không ánh xạ) → dừng, không ghi" bash -c "python3 - '$WS' <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/05 Distribution.json'; d=json.load(open(p,encoding='utf-8'))
d['headers']=['Mã lần đăng' if h=='Distribution ID' else h for h in d['headers']]; json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
python3 '$ROOT/bin/sheet' --ws '$WS' add Distribution --json '{\"Content ID\":\"$C12\"}'"
has  "check chỉ ra cột ID thiếu + gợi ý ánh xạ" "Distribution ID" S check
ok   "ánh xạ cột ID rồi đọc lại được" S map Distribution "Distribution ID" "Mã lần đăng"
deny "ghi thẳng giá trị duyệt qua lớp lưu trữ (bỏ qua lệnh) → chặn" python3 -c "
import sys; sys.path.insert(0,'$ROOT/bin')
from sheetlib.flows import Flows
from pathlib import Path
e=Flows(Path('$WS'))
e.b.update(e.title('Calendar'), 'Content ID', '$C12', {'Trạng thái duyệt Calendar':'Đã duyệt'})"
ok   "bật chế độ duyệt trên Sheets" S che-do-duyet tren-sheet
deny "chế độ trên Sheets: agent không tự duyệt được dù có lời xác nhận" S approve ST-2611 --gate 02 --decision duyet --items "$C12" --xac-nhan "duyệt đi"
python3 - "$WS" "$C12" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/03 Calendar.json'; d=json.load(open(p,encoding='utf-8'))
for r in d['rows']:
    if r['Content ID']==sys.argv[2]: r['Trạng thái duyệt Calendar']='Đã duyệt'; r['Người duyệt Calendar']='Linh'
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
has  "người dùng chọn Đã duyệt trên Sheets → sync áp dụng" "Đã lên lịch" S sync
ok   "phiên mới: đọc lại tiến độ từ Sheets (tiến trình mới)" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' status | grep -q 'Agent: viết'"
has  "phiên mới: tìm lại phân tích tham khảo đã làm" "Phân tích tham khảo" S get Research "Ghi chú / giới hạn~Phân tích tham khảo" --json

echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
rm -rf "$TMP"
[ "$FAIL" -eq 0 ]
