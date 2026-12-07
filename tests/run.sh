#!/usr/bin/env bash
# Kiểm thử tự động bộ máy `sheet` trên kho local (đúng cấu trúc file Sheets mẫu).
# Chạy: bash tests/run.sh   — in PASS/FAIL từng tình huống, thoát 1 nếu có FAIL.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
WS="$TMP/ws"
S() { python3 "$ROOT/bin/sheet" --ws "$WS" "$@"; }
PASS=0; FAIL=0
ok()   { local name="$1"; shift; if out=$("$@" 2>&1); then PASS=$((PASS+1)); echo "PASS  $name"; else FAIL=$((FAIL+1)); echo "FAIL  $name"; echo "$out" | sed 's/^/      /'; fi; }
deny() { local name="$1"; shift; if out=$("$@" 2>&1); then FAIL=$((FAIL+1)); echo "FAIL  $name (lẽ ra bị chặn)"; echo "$out" | sed 's/^/      /'; else PASS=$((PASS+1)); echo "PASS  $name  → $(echo "$out" | head -1 | cut -c1-110)"; fi; }
has()  { local name="$1" pat="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$pat"; then PASS=$((PASS+1)); echo "PASS  $name"; else FAIL=$((FAIL+1)); echo "FAIL  $name (thiếu '$pat')"; echo "$out" | sed 's/^/      /'; fi; }
field() { S show "$1" | python3 -c "import json,sys; print(json.load(sys.stdin).get('$2',''))"; }
eq()   { local name="$1" want="$2" got="$3"; if [ "$want" = "$got" ]; then PASS=$((PASS+1)); echo "PASS  $name"; else FAIL=$((FAIL+1)); echo "FAIL  $name: muốn '$want', có '$got'"; fi; }

python3 "$ROOT/bin/sheet" ws-init "$WS" --brand "Thương hiệu thử" --ky 2611 >/dev/null
ok   "nạp khung mẫu" S seed-demo
has  "check: file mẫu dùng được" "dùng được" S check
IDEA=$(S get Research "Nhóm kho=Cơ hội & Idea" --json --cols "Research ID" | python3 -c "import json,sys; print(json.load(sys.stdin)[0]['Research ID'])")
IDEA2=$(S get Research "Nhóm kho=Cơ hội & Idea" --json --cols "Research ID" | python3 -c "import json,sys; print(json.load(sys.stdin)[1]['Research ID'])")

echo "--- Strategy & chặn bỏ qua duyệt"
CAL='{"Content Pillar":"Minh bạch giá","Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Vì sao áo này 89k"}'
deny "Calendar khi chưa có Strategy" S add Calendar --json "$CAL"
deny "Calendar với Strategy ID không tồn tại" S add Calendar --json '{"Strategy ID":"ST-v99","Content Pillar":"X","Kênh chính":"TikTok","Format gốc":"Video ngắn"}'
deny "agent tự ghi Strategy Đã duyệt" S strategy set --json '{"Trạng thái duyệt Strategy":"Đã duyệt"}'
ok   "soạn Strategy" S strategy set --json '{"Strategy ID":"ST-2611","Kỳ triển khai":"Tháng 11/2026","Từ ngày":"2026-11-01","Đến ngày":"2026-11-30","Mục tiêu Content & KPI":"Tăng tin tưởng","Nhóm khách ưu tiên":"Nữ 17–28","Thông điệp chính của kỳ":"Đồ si tuyển chọn, giá minh bạch","Kênh chủ lực & vai trò":"TikTok – tiếp cận"}'
deny "trình Strategy khi chưa có kế hoạch" S move ST-2611 "Chờ duyệt"
ok   "ghi bảng Pillar × Kênh" S strategy plan --json '[{"Content Pillar":"Minh bạch giá","Kênh":"TikTok","Vai trò kênh":"Chủ lực","Format chủ đạo":"Video ngắn","Số bài / tuần":"2"},{"Content Pillar":"Minh bạch giá","Kênh":"Facebook","Vai trò kênh":"Hỗ trợ","Format chủ đạo":"Bài chữ"}]'
deny "ghi vào cột công thức" S strategy plan --json '[{"Content Pillar":"A","Số bài cả kỳ":"8"}]'
ok   "trình Duyệt 01" S move ST-2611 "Chờ duyệt"
deny "sửa Strategy đang chờ duyệt" S strategy set --json '{"Thông điệp chính của kỳ":"khác"}'
deny "Calendar khi Strategy mới Chờ duyệt" S add Calendar --json "$CAL"
deny "duyệt không có lời xác nhận" S approve ST-2611 --gate 01 --decision duyet
ok   "Duyệt 01" S approve ST-2611 --gate 01 --decision duyet --xac-nhan "ok duyệt strategy" --by "Linh"

echo "--- Calendar"
deny "Idea chưa được chọn" S add Calendar --json "{\"Content Pillar\":\"Minh bạch giá\",\"Kênh chính\":\"TikTok\",\"Format gốc\":\"Video ngắn\",\"Idea / Research ID\":\"$IDEA\"}"
ok   "KHO: chọn Idea ưu tiên" S approve "$IDEA" --gate KHO --decision duyet --xac-nhan "chọn idea định giá"
deny "Pillar không có trong Strategy" S add Calendar --json '{"Content Pillar":"Pillar lạ","Kênh chính":"TikTok","Format gốc":"Video ngắn"}'
ok   "thêm Content gốc CT-2611-001 (video)" S add Calendar --json "{\"Content Pillar\":\"Minh bạch giá\",\"Kênh chính\":\"TikTok\",\"Format gốc\":\"Video ngắn\",\"Idea / Research ID\":\"$IDEA\",\"Chủ đề (Topic)\":\"Vì sao áo 89k\"}"
ok   "thêm phiên bản CT-2611-001-FB" S add Calendar --json '{"Parent Content ID":"CT-2611-001","Kênh chính":"Facebook","Format gốc":"Bài chữ"}'
ok   "thêm CT-2611-002 (bài chữ)" S add Calendar --json '{"Content Pillar":"Minh bạch giá","Kênh chính":"Facebook","Format gốc":"Bài chữ","Chủ đề (Topic)":"5 mẹo chọn đồ si"}'
eq   "Strategy ID tự điền" "ST-2611" "$(field CT-2611-001 'Strategy ID')"
deny "duyệt lịch khi chưa trình" S approve ST-2611 --gate 02 --decision duyet --xac-nhan "ok"
ok   "trình lịch" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001-FB 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-002 'Chờ duyệt'"
ok   "Duyệt 02 một nhóm (CT-2611-001 + phiên bản)" S approve ST-2611 --gate 02 --decision duyet --items CT-2611-001 --xac-nhan "duyệt trước CT-2611-001"
eq   "CT-2611-001 sang Đã lên lịch" "Đã lên lịch" "$(field CT-2611-001 'Trạng thái Content')"
eq   "CT-2611-002 vẫn chờ duyệt" "Chờ duyệt" "$(field CT-2611-002 'Trạng thái duyệt Calendar')"
ok   "Duyệt 02 phần còn lại" S approve ST-2611 --gate 02 --decision duyet --xac-nhan "duyệt nốt"
deny "sửa Topic sau khi duyệt lịch" S update CT-2611-001 "Chủ đề (Topic)=Đổi đề"

echo "--- Viết & Duyệt 03"
deny "viết khi chưa duyệt lịch (KHO bỏ qua)" S add Production --json '{"Content ID":"CT-2611-999"}'
ok   "phiếu viết CT-2611-001" S add Production --json '{"Content ID":"CT-2611-001","Hook / Caption / Kịch bản":"Hook: Sợ bị hớ? ...","Brief ảnh / video":"Quay cận tem giá"}'
ok   "phiếu tái định dạng CT-2611-001-FB" S add Production --json '{"Content ID":"CT-2611-001-FB","Hook / Caption / Kịch bản":"Bài FB ..."}'
ok   "phiếu viết CT-2611-002" S add Production --json '{"Content ID":"CT-2611-002","Hook / Caption / Kịch bản":"5 mẹo ..."}'
deny "tạo phiếu viết thứ hai" S add Production --json '{"Content ID":"CT-2611-001"}'
ok   "CT-2611-001 → Đang viết → Chờ duyệt chữ" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Chờ duyệt chữ'"
deny "agent tự chuyển Đã duyệt chữ" S move CT-2611-001 "Đã duyệt chữ"
deny "agent tự ghi Trạng thái duyệt chữ" S update TASK-2611-001 "Trạng thái duyệt chữ=Đã duyệt"
ok   "Duyệt 03 – sửa" S approve CT-2611-001 --gate 03 --decision sua --xac-nhan "sửa hook" --note "Hook dài quá"
eq   "lượt sửa chữ = 1" "1" "$(field TASK-2611-001 'Số lượt sửa')"
ok   "sửa bản viết khi Cần sửa chữ" S update TASK-2611-001 "Hook / Caption / Kịch bản=Hook mới"
ok   "trình lại" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Chờ duyệt chữ'"
ok   "Duyệt 03 – duyệt" S approve CT-2611-001 --gate 03 --decision duyet --xac-nhan "ok chữ"
deny "sửa chữ đã duyệt âm thầm" S update TASK-2611-001 "Hook / Caption / Kịch bản=lén sửa"

echo "--- Sản xuất & Duyệt 04"
deny "chuyển Chờ sản xuất khi chưa có phiếu" S move CT-2611-001 "Chờ sản xuất"
ok   "phiếu dựng video" S add Production --json '{"Content ID":"CT-2611-001","Loại nhiệm vụ":"Dựng video"}'
eq   "phiếu video nhận chữ đã duyệt" "Hook mới" "$(field TASK-2611-004 'Hook / Caption / Kịch bản')"
ok   "CT-2611-001 → Chờ sản xuất → Đang sản xuất" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Chờ sản xuất' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Đang sản xuất'"
deny "sửa Brief khi Agent Video đang làm" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Đang thực hiện' >/dev/null && python3 '$ROOT/bin/sheet' --ws '$WS' update TASK-2611-004 'Brief ảnh / video=đổi'"
ok   "xuất file thử" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' update TASK-2611-004 'Link file hoàn chỉnh=https://drive/v1' && python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Đã xuất file thử'"
ok   "QA sửa lượt 1" S move TASK-2611-004 "Cần sửa" --note "phụ đề sai"
ok   "làm lại, sửa lượt 2" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Đang thực hiện' && python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Đã xuất file thử' && python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Cần sửa' --note 'nhạc to'"
deny "lượt 3 → tự Tạm dừng chờ quyết định" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Đang thực hiện' && python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Đã xuất file thử' && python3 '$ROOT/bin/sheet' --ws '$WS' move TASK-2611-004 'Cần sửa' --note 'lần 3'"
eq   "phiếu đang Tạm dừng" "Tạm dừng" "$(field TASK-2611-004 'Trạng thái sản xuất')"
deny "agent tự chạy tiếp phiếu Tạm dừng" S move TASK-2611-004 "Đang thực hiện"
ok   "gate SX: người phụ trách chấp nhận" S approve TASK-2611-004 --gate SX --decision duyet --xac-nhan "chấp nhận bản này"
ok   "CT-2611-001 → QA → Chờ duyệt cuối" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'QA' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Chờ duyệt cuối'"
deny "agent tự chuyển Chờ đăng" S move CT-2611-001 "Chờ đăng"
deny "ghi đã đăng trước Duyệt 04" S posted CT-2611-001 https://tiktok.com/x
ok   "Duyệt 04" S approve CT-2611-001 --gate 04 --decision duyet --xac-nhan "ok đăng được"

echo "--- Đăng nhiều lần & đo"
ok   "đăng TikTok" S posted CT-2611-001 https://tiktok.com/v/1 --kenh TikTok --ngay 2026-10-01
ok   "đăng lại lần 2 cùng Content (kênh khác)" S posted CT-2611-001 https://facebook.com/p/1 --kenh Facebook --ngay 2026-11-01
ok   "đăng lần 3 cùng kênh TikTok (Paid)" S posted CT-2611-001 https://tiktok.com/v/2 --kenh TikTok --organic Paid --ngay 2026-11-02
eq   "3 dòng Distribution" "3" "$(S get Distribution 'Content ID=CT-2611-001' --json | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))')"
has  "status nhắc mốc đo" "mốc 48 giờ" S status
deny "URL bài đăng không ghi qua update" S update DIS-2611-001 "Link bài đã đăng=x"
ok   "ghi kết quả 48 giờ cho DIS-2611-001" S add Performance --json '{"Content ID":"CT-2611-001","Distribution ID":"DIS-2611-001","Mốc đo":"48 giờ","Lượt xem":"1200"}'
deny "ghi cột công thức Performance" S add Performance --json '{"Content ID":"CT-2611-001","Mốc đo":"7 ngày","Tương tác / lượt xem (%)":"5"}'
ok   "CT-2611-001 → Đã đo" S move CT-2611-001 "Đã đo"

echo "--- Bài chữ, mở lại, yêu cầu riêng, chạy không Strategy"
ok   "CT-2611-002 viết → duyệt chữ" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-002 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-002 'Chờ duyệt chữ' && python3 '$ROOT/bin/sheet' --ws '$WS' approve CT-2611-002 --gate 03 --decision duyet --xac-nhan ok"
ok   "bài chữ Duyệt 04 thẳng" S approve CT-2611-002 --gate 04 --decision duyet --xac-nhan "đăng đi"
ok   "CT-2611-001-FB viết, duyệt chữ" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001-FB 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001-FB 'Chờ duyệt chữ' && python3 '$ROOT/bin/sheet' --ws '$WS' approve CT-2611-001-FB --gate 03 --decision duyet --xac-nhan ok"
deny "mở lại không có lý do" S move CT-2611-001-FB "Cần sửa chữ"
ok   "mở lại chữ có lý do" S move CT-2611-001-FB "Cần sửa chữ" --note "đổi giá"
ok   "yêu cầu riêng" S request --json '{"Kênh chính":"Facebook","Format gốc":"Bài chữ","Chủ đề (Topic)":"Thông báo nghỉ lễ"}' --xac-nhan "viết giúp bài nghỉ lễ"
ok   "Calendar không qua Strategy có xác nhận" S add Calendar --json '{"Kênh chính":"TikTok","Format gốc":"Video ngắn","Content Pillar":"Khác"}' --xac-nhan-dinh-huong "tháng này cứ làm theo định hướng tôi nói"
has  "nhật ký duyệt có lời người dùng" "chấp nhận bản này" S get Log --json

echo "--- Strategy đã duyệt: điều chỉnh"
deny "sửa Strategy đã duyệt âm thầm" S strategy set --json '{"Thông điệp chính của kỳ":"khác"}'
ok   "tạo phiên bản mới" S strategy revise --note "đổi kênh hỗ trợ"
has  "phiên bản v1.1" "v1.1" S strategy show

echo "--- Người dùng tự duyệt trên Sheets"
ok   "CT-2611-001-FB viết lại, trình duyệt chữ" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001-FB 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001-FB 'Chờ duyệt chữ'"
python3 - "$WS" <<'PY'
import json,sys
p=sys.argv[1]+"/data/2611/04 Production.json"
d=json.load(open(p,encoding="utf-8"))
for r in d["rows"]:
    if r["Content ID"]=="CT-2611-001-FB": r["Trạng thái duyệt chữ"]="Đã duyệt"; r["Người duyệt chữ"]="Linh"
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False)
PY
has  "sync nhận duyệt trên Sheets" "Đã duyệt chữ" S sync
eq   "CT-2611-001-FB sang Đã duyệt chữ" "Đã duyệt chữ" "$(field CT-2611-001-FB 'Trạng thái Content')"


echo "--- Content Reference & kênh TikTok (kỳ mới 2612, chưa có Strategy / Calendar)"
ok   "thêm file tháng mới (kỳ 2612)" S ky add 2612
deny "Brief nhanh thiếu lời người dùng" S brief-nhanh --json '{"Mục tiêu đợt research":"Phân tích video","Nhánh 2 – Đối thủ, Creator × Keyword":"File người dùng gửi"}'
ok   "Brief nhanh theo yêu cầu trực tiếp" S brief-nhanh --json '{"Mục tiêu đợt research":"Phân tích Content tham khảo: video A — cách mở đầu","Nhánh 2 – Đối thủ, Creator × Keyword":"TikTok @kenh-a (file người dùng gửi)"}' --xac-nhan "phân tích video này giúp tôi, tôi thích cách mở đầu"
BR=$(S get Brief --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['Brief ID'])")
eq   "Brief ID theo tháng của file" "RB-2612-01" "$BR"
eq   "Brief nhanh đã chốt" "Đã chốt" "$(field $BR 'Trạng thái brief')"
REF='{"Brief ID":"'$BR'","Nhóm kho":"Content tham khảo","Nhánh nghiên cứu":"Content đối thủ / Creator","Nguồn / nền tảng":"@kenh-a · TikTok","Link nguồn":"https://www.tiktok.com/@kenh-a/video/123?is_from_webapp=1","Topic / Hook / Angle / Format":"Hook: câu hỏi giá","Mức kết luận":"Quan sát","Ghi chú / giới hạn":"Phân tích tham khảo · Mã tệp: sha256:abc123def4567890 · Chưa đọc được: không"}'
ok   "lưu video tham khảo" S add Research --json "$REF"
RID=$(S get Research --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['Research ID'])")
eq   "Research ID theo tháng" "RS-2612-001" "$RID"
deny "cùng link (khác tham số theo dõi) → chặn trùng" S add Research --json '{"Brief ID":"'$BR'","Nhóm kho":"Content tham khảo","Link nguồn":"tiktok.com/@kenh-a/video/123/"}'
deny "cùng mã tệp, không link → chặn trùng" S add Research --json '{"Brief ID":"'$BR'","Nhóm kho":"Content tham khảo","Ghi chú / giới hạn":"Mã tệp: sha256:abc123def4567890"}'
has  "tim-nguon tìm được nguồn đã lưu" "$RID" S tim-nguon "https://tiktok.com/@kenh-a/video/123"
has  "tim-nguon theo nhiều kỳ" "Chưa có" S tim-nguon "https://tiktok.com/@khac/video/9" --tat-ca-ky
ok   "Idea từ video (Idea đề xuất)" S add Research --json '{"Brief ID":"'$BR'","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Bóc giá một món đồ","Reference ID liên quan":"'$RID'","Trạng thái Research":"Idea đề xuất"}'
IDEA3=$(S get Research "Nhóm kho=Cơ hội & Idea" --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['Research ID'])")
deny "Idea chưa duyệt không vào Calendar" S add Calendar --json '{"Kênh chính":"TikTok","Format gốc":"Video ngắn","Content Pillar":"X","Idea / Research ID":"'$IDEA3'"}' --xac-nhan-dinh-huong "ok"
ok   "chuyển video thành carousel: viết lẻ không cần Strategy/Calendar" S request --json '{"Kênh chính":"Instagram","Format gốc":"Carousel","Chủ đề (Topic)":"3 cách chọn đồ cũ","Ghi chú":"Từ Content tham khảo '$RID'"}' --xac-nhan "chuyển video này thành carousel"
CTN=$(S get Calendar --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['Content ID'])")
eq   "Content ID theo tháng" "CT-2612-001" "$CTN"
ok   "phiếu viết carousel" S add Production --json '{"Content ID":"'$CTN'","Hook / Caption / Kịch bản":"[Trang 1] …","Brief ảnh / video":"7 trang 1080x1350"}'
deny "giao Agent Ảnh khi chưa duyệt chữ" S add Production --json '{"Content ID":"'$CTN'","Loại nhiệm vụ":"Carousel"}'
deny "chuyển sản xuất khi chưa duyệt chữ" S move "$CTN" "Chờ sản xuất"
ok   "viết xong → trình Duyệt 03" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move $CTN 'Đang viết' && python3 '$ROOT/bin/sheet' --ws '$WS' move $CTN 'Chờ duyệt chữ'"
deny "bài lẻ cũng không bỏ qua Duyệt 03" S approve "$CTN" --gate 04 --decision duyet --xac-nhan "ok"
ok   "kênh TikTok: video thứ 2 & dòng cấu trúc kịch bản" S add Research --json '[{"Brief ID":"'$BR'","Nhóm kho":"Content tham khảo","Link nguồn":"https://www.tiktok.com/@kenh-a/video/456","Mức kết luận":"Dữ liệu gốc"},{"Brief ID":"'$BR'","Nhóm kho":"Content tham khảo","Quan sát / trích dẫn gốc":"Cấu trúc kịch bản: Nêu nghịch lý → giải thích → ví dụ → kết","Số lần lặp trong mẫu":"2/2 video","Reference ID liên quan":"'$RID'","Mức kết luận":"Tín hiệu lặp lại"}]'
has  "trace dòng cấu trúc về video nguồn" "$RID" S trace RS-2612-004

echo "--- Chuyển dòng sang tháng mới (giữ ID cũ)"
deny "chuyển kỳ không có lời người dùng" S chuyen-ky --tu 2611 --ids "$IDEA2"
ok   "chuyển Idea + bài chưa đăng từ T11" S chuyen-ky --tu 2611 --ids "$IDEA2,CT-2611-002" --xac-nhan "chuyển Idea chưa làm và bài chưa đăng"
eq   "Idea giữ ID cũ ở file mới" "$IDEA2" "$(S get Research "Research ID=$IDEA2" --json | python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["Research ID"])')"
has  "bài chuyển có ghi chú tháng cũ" "Chuyển từ T11/26" S show CT-2611-002
has  "phiếu việc đi kèm bài" "TASK-2611" S get Production "Content ID=CT-2611-002" --json
deny "bài đã đăng không chuyển (đo ở file cũ)" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' chuyen-ky --tu 2611 --ids CT-2611-001 --xac-nhan ok | grep -q 'Đã chuyển 1'"
ok   "quay lại kỳ 2611" S ky use 2611

echo "--- Đổi tên cột (ánh xạ)"
python3 - "$WS" <<'EOF'
import json,sys,glob
p=[f for f in glob.glob(sys.argv[1]+"/data/2611/03 Calendar.json")][0]
d=json.load(open(p,encoding="utf-8"))
d["headers"]=["Topic" if h=="Chủ đề (Topic)" else h for h in d["headers"]]+["Cột riêng của tôi"]
for r in d["rows"]:
    r["Topic"]=r.pop("Chủ đề (Topic)",""); r["Cột riêng của tôi"]=""
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False)
EOF
has  "check phát hiện cột đổi tên + gợi ý" "Có phải 'Topic'" S check
ok   "lưu ánh xạ" S map Calendar "Chủ đề (Topic)" "Topic"
eq   "đọc đúng cột sau ánh xạ" "Vì sao áo 89k" "$(field CT-2611-001 'Chủ đề (Topic)')"
has  "cột riêng được giữ" "Cột riêng của tôi" S check
ok   "ghi vào cột đã đổi tên (qua ánh xạ)" S request --json '{"Kênh chính":"Facebook","Format gốc":"Bài chữ","Chủ đề (Topic)":"Bài sau ánh xạ"}' --xac-nhan "viết bài này"
has  "giá trị nằm ở cột 'Topic' thật trong file" "Bài sau ánh xạ" python3 -c "import json; d=json.load(open('$WS/data/2611/03 Calendar.json',encoding='utf-8')); print([r.get('Topic') for r in d['rows']])"
python3 - "$WS" <<'PY'
import json,sys
p=sys.argv[1]+"/data/2611/03 Calendar.json"
d=json.load(open(p,encoding="utf-8")); d["headers"]=list(reversed(d["headers"]))
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False)
PY
eq   "đổi thứ tự cột vẫn đọc đúng" "Vì sao áo 89k" "$(field CT-2611-001 'Chủ đề (Topic)')"


echo
echo "Kết quả: $PASS PASS, $FAIL FAIL"
rm -rf "$TMP"
[ "$FAIL" -eq 0 ]
