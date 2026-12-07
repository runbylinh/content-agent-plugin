#!/usr/bin/env bash
# Kiểm thử Sprint 04 — Research → Strategy (ST01–ST04) và Strategy → Planning → Calendar cuốn chiếu (PL08–PL12): 20 tình huống bắt buộc.
# Chỉ trên kho thử local + một workspace giả kết nối Google (không đọc/ghi Google Sheets thật). Ngày cố định bằng --hom-nay 2026-11-02 (thứ Hai).
# Chạy: bash tests/sprint4.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; WS="$TMP/ws"; D="$TMP/f"; mkdir -p "$D"
S() { python3 "$ROOT/bin/sheet" --ws "$WS" "$@"; }
HN="--hom-nay 2026-11-02"
PASS=0; FAIL=0
ok()   { local n="$1"; shift; if out=$("$@" 2>&1); then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n"; echo "$out" | sed 's/^/      /' | head -8; fi; }
deny() { local n="$1"; shift; if out=$("$@" 2>&1); then FAIL=$((FAIL+1)); echo "FAIL  $n (lẽ ra bị chặn)"; echo "$out" | sed 's/^/      /' | head -6; else PASS=$((PASS+1)); echo "PASS  $n  → $(echo "$out" | grep -v '^\s*$' | head -1 | cut -c1-110)"; fi; }
has()  { local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n (thiếu '$p')"; echo "$out" | sed 's/^/      /' | head -12; fi; }
hasnt(){ local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then FAIL=$((FAIL+1)); echo "FAIL  $n (không được có '$p')"; echo "$out" | grep -- "$p" | head -3 | sed 's/^/      /'; else PASS=$((PASS+1)); echo "PASS  $n"; fi; }
col()  { S show "$1" | python3 -c "import json,sys; print(json.load(sys.stdin).get('$2',''))"; }
inject(){ python3 - "$WS" "$1" "$2" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/'+sys.argv[2]+'.json'; d=json.load(open(p,encoding='utf-8'))
d['rows']+=json.loads(sys.argv[3]); json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
}

python3 "$ROOT/bin/sheet" ws-init "$WS" --brand "Tiệm thử" --ky 2611 >/dev/null
S brief-nhanh --json '{"Mục tiêu đợt research":"Cơ hội tháng 11","Nhánh 1 – Kênh × Keyword (tiếng nói khách hàng)":"comment"}' --xac-nhan "research tháng 11" >/dev/null
B=$(S get Brief --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['Brief ID'])")

echo "=== 1–2 · ST01 Research → cơ hội: thiếu mục tiêu Marketing, Idea trùng"
cat > "$D/rs.json" <<EOF
[{"Brief ID":"$B","Nhóm kho":"Insight khách hàng","Nhánh nghiên cứu":"Tiếng nói khách hàng","Vấn đề / nhu cầu":"Sợ mua đồ cũ bị hớ","Mức kết luận":"Tín hiệu lặp lại","Độ tin cậy":"Cao","Nhóm khách":"Người mua"},
 {"Brief ID":"$B","Nhóm kho":"Insight khách hàng","Nhánh nghiên cứu":"Nhu cầu tìm kiếm","Vấn đề / nhu cầu":"Tìm chỗ bán lại quần áo cũ","Mức kết luận":"Quan sát","Độ tin cậy":"Trung bình","Nhóm khách":"Người bán lại"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Cơ hội: hướng dẫn kiểm tra chất lượng đồ cũ trước khi mua","Nhóm khách":"Người mua","Insight ID liên quan":"RS-2611-001","Nhiệm vụ Content":"Tăng tin tưởng","Hướng Content":"How-to, checklist","Lý do ưu tiên":"Rào cản lặp lại nhiều"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Hướng dẫn kiểm tra chất lượng quần áo cũ trước khi mua","Nhóm khách":"Người mua","Insight ID liên quan":"RS-2611-001"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Quy trình thu mua quần áo cũ","Nhóm khách":"Người bán lại","Insight ID liên quan":"RS-2611-002"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Video xu hướng phối đồ mùa đông","Nhóm khách":"Người mua"}]
EOF
ok   "ghi Research + cơ hội (trường Nhiệm vụ/Hướng/Lý do lưu dạng thẻ)" S add Research --file "$D/rs.json"
has  "1. thiếu mục tiêu Marketing → cảnh báo, không tự dựng" "Chưa có mục tiêu kinh doanh" S co-hoi
has  "ST01: cơ hội có căn cứ + bằng chứng mạnh" "1 nguồn, 1 mạnh" S co-hoi
has  "ST01: Idea không có căn cứ bị đánh dấu" "không nối Insight" S co-hoi
has  "ST01: chưa gắn nhiệm vụ Content được nhắc" "chưa gắn nhiệm vụ Content" S co-hoi
has  "2. Idea trùng → gom nhóm, không tách Pillar" "Gom nhóm (gần trùng): RS-2611-003, RS-2611-004" S co-hoi
has  "Nhiệm vụ Content lưu thẻ trong Ghi chú / giới hạn" "\[Nhiệm vụ: Tăng tin tưởng\]" col RS-2611-003 "Ghi chú / giới hạn"

echo "=== ST04 · rà soát Strategy dự thảo"
cat > "$D/st0.json" <<'EOF'
{"Strategy ID":"ST-2611","Kỳ triển khai":"Tháng 11/2026","Từ ngày":"2026-11-01","Đến ngày":"2026-11-30",
 "Nhóm khách ưu tiên":"Người mua; Người bán lại","Thông điệp chính của kỳ":"Đồ cũ chọn đúng vẫn đẹp","Kênh chủ lực & vai trò":"TikTok tiếp cận",
 "Căn cứ Brief ID / Research ID":"RS-2611-001, RS-2611-099"}
EOF
cat > "$D/plan0.json" <<'EOF'
[{"Content Pillar":"Mua đồ thông minh","Kênh":"TikTok","Format chủ đạo":"Video ngắn","Giai đoạn phễu":"Biết","Số bài / tuần":"2","Vai trò kênh":"Chủ lực"},
 {"Content Pillar":"Mua đồ thong minh","Kênh":"Facebook","Format chủ đạo":"Carousel","Giai đoạn phễu":"Biết","Số bài / tuần":"1"}]
EOF
ok   "Strategy dự thảo" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' strategy set --file '$D/st0.json' && python3 '$ROOT/bin/sheet' --ws '$WS' strategy plan --file '$D/plan0.json'"
has  "1. ST04 thiếu mục tiêu kinh doanh → Cao" "\[Cao\] Thiếu đầu vào · Mục tiêu kinh doanh của kỳ" S ra-soat-strategy
has  "ST04 Research ID không tồn tại" "RS-2611-099" S ra-soat-strategy
has  "ST04 Pillar gần trùng" "Hai Pillar gần trùng" S ra-soat-strategy
has  "4. hai nhóm khách → thiếu Funnel Map riêng" "chưa có Funnel Map / điểm nghẽn cho" S ra-soat-strategy

echo "=== 3–4 · Funnel Map theo 2 nhóm khách, một Pillar nhiều tuyến & giai đoạn"
cat > "$D/st.json" <<'EOF'
{"Mục tiêu kinh doanh của kỳ":"Tăng khách đến cửa hàng và nguồn hàng ký gửi","Mục tiêu Content & KPI":"Tăng inbox hỏi hàng; Lead bán lại",
 "Căn cứ Brief ID / Research ID":"RS-2611-001, RS-2611-002",
 "Hành trình khách hàng & điểm nghẽn":"Người mua: biết → lo chất lượng → hỏi giá; Điểm nghẽn: Cân nhắc. Người bán lại: chưa biết cửa hàng thu mua → hỏi quy trình (giả thuyết).",
 "Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)":"Ưu tiên Cân nhắc vì điểm nghẽn ở rào cản chất lượng"}
EOF
cat > "$D/plan.json" <<'EOF'
[{"Content Pillar":"Mua đồ thông minh","Kênh":"TikTok","Format chủ đạo":"Video ngắn","Giai đoạn phễu":"Biết","Số bài / tuần":"2","Vai trò kênh":"Chủ lực","Căn cứ Research ID":"RS-2611-001","KPI tham chiếu":"View, theo dõi","Ghi chú":"[Tuyến: Kiến thức / Tips]"},
 {"Content Pillar":"Mua đồ thông minh","Kênh":"TikTok","Format chủ đạo":"Video ngắn","Giai đoạn phễu":"Cân nhắc","Số bài / tuần":"2","Vai trò kênh":"Chủ lực","Căn cứ Research ID":"RS-2611-001","KPI tham chiếu":"Lưu, inbox","Ghi chú":"[Tuyến: Chứng minh / Review]"},
 {"Content Pillar":"Mua đồ thông minh","Kênh":"Facebook","Format chủ đạo":"Carousel","Giai đoạn phễu":"Cân nhắc","Số bài / tuần":"2","Vai trò kênh":"Hỗ trợ","Căn cứ Research ID":"RS-2611-001","KPI tham chiếu":"Lưu"},
 {"Content Pillar":"Thu mua đồ cũ","Kênh":"Facebook","Format chủ đạo":"Bài chữ","Giai đoạn phễu":"Chuyển đổi","Số bài / tuần":"1","Vai trò kênh":"Chủ lực","Căn cứ Research ID":"RS-2611-002","KPI tham chiếu":"Lead bán lại"}]
EOF
ok   "Strategy hoàn thiện (ô hành trình chưa có trong file → khối [Hành trình])" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' strategy set --file '$D/st.json' && python3 '$ROOT/bin/sheet' --ws '$WS' strategy plan --file '$D/plan.json'"
has  "4. Funnel Map lưu được (khối [Hành trình] trong ô Vấn đề / Insight)" "\[Hành trình\] Người mua" S strategy show
hasnt "4. đủ Funnel Map cho cả 2 nhóm → hết cảnh báo" "chưa có Funnel Map" S ra-soat-strategy
hasnt "3. một Pillar nhiều tuyến/giai đoạn không bị coi là trùng Pillar" "Hai Pillar gần trùng" S ra-soat-strategy

echo "=== 5 · Strategy chưa duyệt → không vào Calendar chính thức, không lập khung"
deny "5. thêm bài khi Strategy chưa duyệt bị chặn" S add Calendar --json '{"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn"}'
deny "5. khung kế hoạch từ Strategy chưa duyệt bị chặn" S khung-ke-hoach $HN
ok   "Duyệt 01 (lời người dùng)" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move ST-2611 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' approve ST-2611 --gate 01 --decision duyet --xac-nhan 'ok duyệt strategy tháng 11'"

echo "=== 6, 9, 10 · khung 4 tuần, tần suất theo năng lực, gốc vs chuyển thể"
cat > "$D/nl.json" <<'EOF'
{"bai_moi_tuan": {"Video ngắn": 2, "Bài chữ": 2}, "chuyen_the_moi_tuan": 2, "so_ngay_chuan_bi": {"Video ngắn": 4}, "ngay_duyet": 1}
EOF
cat > "$D/moc.json" <<'EOF'
{"Combo tháng 11": {"tu": "2026-11-05", "den": "2026-11-12"}}
EOF
has  "6. khung kế hoạch 4 tuần từ Strategy đã duyệt" "Khung 4 tuần từ 2026-11-09" S khung-ke-hoach $HN --nang-luc "$D/nl.json" --moc "$D/moc.json"
has  "9. Strategy muốn 4 video/tuần, team làm 2 → cảnh báo quá tải" "NGUY CƠ QUÁ TẢI: Video ngắn: Strategy muốn 4/tuần, năng lực 2/tuần" S khung-ke-hoach $HN --nang-luc "$D/nl.json"
has  "10. phân biệt nội dung gốc / chuyển thể / lượt đăng" "Mỗi tuần: 3 nội dung gốc + 2 chuyển thể = 5 lượt đăng" S khung-ke-hoach $HN --nang-luc "$D/nl.json"
has  "không có lịch sử đăng → tần suất thử nghiệm" "tần suất thử nghiệm" S khung-ke-hoach $HN --nang-luc "$D/nl.json"
has  "tuần có Campaign kết thúc → ưu tiên Chuyển đổi" "Chuyển đổi · hết Campaign Combo" S khung-ke-hoach --tu 2026-11-09 --so-tuan 2 $HN --moc "$D/moc.json"
has  "số tuần cấu hình được (6 tuần cho Campaign dài)" "Khung 6 tuần" S khung-ke-hoach $HN --so-tuan 6
deny "20. lưu khung cần lời duyệt của người dùng" S khung-ke-hoach $HN --nang-luc "$D/nl.json" --moc "$D/moc.json" --luu
ok   "lưu khung sau khi người dùng duyệt" S khung-ke-hoach $HN --nang-luc "$D/nl.json" --moc "$D/moc.json" --luu --xac-nhan "duyệt khung 4 tuần"

echo "=== 18 · phiên mới đọc lại Strategy version, khung, trạng thái duyệt"
has  "18. status hiện Strategy + phiên bản + trạng thái" "Strategy: ST-2611 · v1.0 · Đã duyệt" S status
has  "18. status hiện khung đã duyệt" "Khung kế hoạch: 4 tuần" S status

echo "=== Calendar 14 ngày + bài đã duyệt không bị ghi đè (11)"
cat > "$D/cal1.json" <<'EOF'
[{"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-04","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"3 sai lầm khi mua đồ cũ","Angle":"Tránh mua hớ","CTA":"Theo dõi","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận","Tuyến Content":"Kiến thức / Tips"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-06","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Mẹo săn đồ đầu mùa","Angle":"Đi sớm","CTA":"Lưu","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận","Campaign / Hoạt động":"Combo tháng 11","Tuyến Content":"Kiến thức / Tips"}]
EOF
ok   "lập 2 bài tuần đầu" S add Calendar --file "$D/cal1.json"
has  "Phiên bản Strategy tự gắn vào bài (truy vết)" "\[Strategy v: v1.0\]" col CT-2611-001 "Ghi chú"
ok   "Duyệt 02 tuần đầu" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-001 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' move CT-2611-002 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' approve ST-2611 --gate 02 --decision duyet --xac-nhan 'duyệt lịch tuần 1'"
cat > "$D/cal2.json" <<'EOF'
[{"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-10","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Mẹo phối áo len cũ","Angle":"Một áo hai cách","CTA":"Lưu","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận","Tuyến Content":"Kiến thức / Tips"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-11","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Mẹo giặt đồ len","Angle":"Không bị xù","CTA":"Lưu","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận","Tuyến Content":"Kiến thức / Tips"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-12","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Đồ cũ có bền không","Angle":"Soi chất vải","CTA":"Theo dõi","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận","Tuyến Content":"Kiến thức / Tips"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-14","Giai đoạn phễu":"Biết","Campaign / Hoạt động":"Combo tháng 11","Chủ đề (Topic)":"Combo áo len","Angle":"Phối nhanh","CTA":"Nhắn tin","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận","Tuyến Content":"Sản phẩm / Offer"}]
EOF
ok   "11. thêm tuần 2 (lịch cuốn chiếu) không đụng bài đã duyệt" S add Calendar --file "$D/cal2.json"
has  "11. bài đã duyệt giữ nguyên trạng thái" "Đã duyệt" col CT-2611-001 "Trạng thái duyệt Calendar"
has  "rà soát 14 ngày (--so-ngay cấu hình được)" "6 bài" S ra-soat-lich --so-ngay 14 $HN
has  "14. lịch dồn Biết, thiếu Chuyển đổi → cảnh báo có lý do" "giai đoạn Biết\|ở giai đoạn Chuyển đổi" S ra-soat-lich --so-ngay 14 $HN
has  "điểm nghẽn Cân nhắc chưa được ưu tiên" "điểm nghẽn ở giai đoạn Cân nhắc" S ra-soat-lich --so-ngay 14 $HN
has  "9. vượt năng lực 2 video/tuần → quá tải theo tuần" "năng lực 2/tuần" S ra-soat-lich --so-ngay 14 $HN --nang-luc "$D/nl.json"
has  "12. Campaign kết thúc 12/11 → bài 14/11 bị cảnh báo (mốc từ khung đã lưu)" "sau khi Campaign kết thúc (2026-11-12)" S ra-soat-lich --so-ngay 14 $HN

echo "=== 13 · Design/Video quá hạn → dời hoặc dùng bài dự phòng"
inject "04 Production" '[{"Task ID":"TASK-2611-090","Content ID":"CT-2611-002","Loại nhiệm vụ":"Dựng video","Hạn hoàn thành":"2026-10-31","Trạng thái sản xuất":"Đang thực hiện"}]'
inject "03 Calendar" '[{"Content ID":"CT-2611-050","Content Pillar":"Mua đồ thông minh","Kênh chính":"Facebook","Format gốc":"Bài chữ","Ngày đăng dự kiến":"2026-11-20","Giai đoạn phễu":"Cân nhắc","Chủ đề (Topic)":"Bài dự phòng","Trạng thái Content":"Chờ đăng","Trạng thái duyệt Calendar":"Đã duyệt","Ghi chú":"[Dự phòng]"}]'
has  "13. phiếu quá hạn → Cao + gợi ý dời / bài dự phòng" "thay bằng bài đã sẵn sàng: CT-2611-050" S ra-soat-lich --so-ngay 30 $HN
has  "lịch sản xuất tính ngược hạn (bài 04/11 video: bắt đầu viết trước)" "CT-2611-001 | Video ngắn" S lich-san-xuat --so-ngay 14 $HN
has  "lịch sản xuất báo trễ phiếu quá hạn" "phiếu sản xuất quá hạn" S lich-san-xuat --so-ngay 14 $HN
has  "lịch sản xuất: bài đăng 04/11 cần 4 ngày → đã trễ hôm nay 02/11" "trễ: lẽ ra bắt đầu viết" S lich-san-xuat --so-ngay 14 $HN

echo "=== 7–8 · giờ đăng: chưa có dữ liệu → thử nghiệm; có dữ liệu → nêu căn cứ và giới hạn"
has  "7. không có Performance → không bịa giờ vàng" "Chưa đủ dữ liệu so sánh giờ đăng" S gio-dang --kenh TikTok
ok   "7. phương án thử 2 khung giờ cho bài TikTok sắp tới" S gio-dang --kenh TikTok --thu "12:00,20:00" --so-ngay 14 $HN --ra "$D/gio.json"
has  "7. phương án ghi rõ là thử nghiệm + múi giờ" "Thử nghiệm 12:00 vs 20:00" cat "$D/gio.json"
has  "7. so sánh trước/sau trước khi áp dụng" "Giờ đăng dự kiến" S so-sanh-lich --file "$D/gio.json"
deny "20. áp dụng giờ đăng cần lời duyệt" S ap-dung-lich --file "$D/gio.json"
ok   "áp dụng giờ sau khi người dùng duyệt" S ap-dung-lich --file "$D/gio.json" --xac-nhan "ok thử 2 khung giờ"
has  "giờ đăng + căn cứ lưu được" "\[Giờ: 12:00\]" col CT-2611-001 "Ghi chú"
python3 - "$WS" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/06 Performance.json'; d=json.load(open(p,encoding='utf-8'))
rows=[]
for i,(ct,t,v) in enumerate([("CT-2611-001","12:05",200),("CT-2611-002","12:10",1100),("CT-2611-003","12:00",1000),
                              ("CT-2611-004","20:00",3000),("CT-2611-005","20:15",2600),("CT-2611-006","20:30",2800)],1):
    rows.append({"Performance ID":f"PER-2611-0{i:02d}","Content ID":ct,"Kênh":"TikTok","Mốc đo":"7 ngày","Ngày đăng":f"2026-10-2{i} {t}","Lượt xem":str(v),"Inbox":"0","Lead":"0","Organic / Paid":"Organic"})
d['rows']+=rows; json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
has  "8. có dữ liệu → so sánh khung, nói rõ chưa phải giờ vàng" "chưa phải 'giờ vàng'" S gio-dang --kenh TikTok --khung "06-15,15-24"
has  "8. bảng có mức bằng chứng theo số bài" "Vừa" S gio-dang --kenh TikTok --khung "06-15,15-24"

echo "=== 15 · PL12 rà soát tuần: vài bài ít view → không đổi Strategy"
has  "15. chẩn đoán cấp Content Item" "Content Item" S ra-soat-tuan --hom-nay 2026-10-28 --so-ngay 7
has  "15. Pillar chưa có Lead ít bài → chưa đủ bằng chứng" "Chưa đủ bằng chứng" S ra-soat-tuan --hom-nay 2026-10-28 --so-ngay 7
has  "15. nhắc nguyên tắc không đổi Strategy vì một tuần" "Không đổi Content Strategy" S ra-soat-tuan --hom-nay 2026-10-28 --so-ngay 7
has  "15. Strategy vẫn Đã duyệt" "Đã duyệt" col ST-2611 "Trạng thái duyệt Strategy"
has  "PL12 liệt kê việc chờ duyệt và lịch 14 ngày tới" "14 ngày tới" S ra-soat-tuan $HN

echo "=== 16–17 · đổi thứ tự cột / thiếu cột quan trọng"
cp -R "$WS" "$TMP/ws2"
python3 - "$TMP/ws2" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/03 Calendar.json'; d=json.load(open(p,encoding='utf-8'))
d['headers']=list(reversed(d['headers'])); json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
has  "16. đảo thứ tự cột → vẫn đọc đúng theo tên" "3 sai lầm khi mua đồ cũ" python3 "$ROOT/bin/sheet" --ws "$TMP/ws2" show CT-2611-001
python3 - "$TMP/ws2" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/03 Calendar.json'; d=json.load(open(p,encoding='utf-8'))
d['headers']=[h for h in d['headers'] if h!='Trạng thái duyệt Calendar']
for r in d['rows']: r.pop('Trạng thái duyệt Calendar',None)
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
deny "17. thiếu cột duyệt → dừng, không ghi sai" python3 "$ROOT/bin/sheet" --ws "$TMP/ws2" add Calendar --json '{"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Trạng thái duyệt Calendar":"Bản nháp"}'
has  "17. kiểm tra file báo thiếu cột" "Trạng thái duyệt Calendar" python3 "$ROOT/bin/sheet" --ws "$TMP/ws2" check

echo "=== 19 · không có quyền / chưa đọc được Sheets → báo giới hạn"
python3 "$ROOT/bin/sheet" ws-init "$TMP/wsg" --brand G --ky 2611 >/dev/null
python3 "$ROOT/bin/sheet" --ws "$TMP/wsg" connect --google --sheet-url "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcdEF/edit" >/dev/null
deny "19. chưa đọc được Google Sheets → báo, không giả dữ liệu" python3 "$ROOT/bin/sheet" --ws "$TMP/wsg" khung-ke-hoach

echo "=== 20 · mọi đường ghi tuân thủ điểm duyệt"
deny "20. không tự ghi Đã duyệt vào Calendar" S add Calendar --json '{"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Trạng thái duyệt Calendar":"Đã duyệt"}'
deny "20. Strategy đã duyệt không sửa âm thầm" S strategy set --json '{"Thông điệp chính của kỳ":"đổi"}'
deny "20. không tự ghi trạng thái Strategy" S update ST-2611 --json '{"Trạng thái duyệt Strategy":"Đã duyệt"}'
has  "tài liệu lập lịch có đủ quy tắc tần suất/giờ/cuốn chiếu" "giờ vàng" cat "$ROOT/references/lap-lich.md"
has  "skill calendar trỏ tới lap-lich.md" "lap-lich.md" cat "$ROOT/skills/calendar/SKILL.md"
has  "skill strategy có ST01–ST04" "ra-soat-strategy" cat "$ROOT/skills/strategy/SKILL.md"

echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
if [ -n "${GIU_LAI:-}" ]; then echo "$WS"; else rm -rf "$TMP"; fi
[ "$FAIL" -eq 0 ]
