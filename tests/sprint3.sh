#!/usr/bin/env bash
# Kiểm thử Sprint 03 — Hành trình khách hàng & phễu Content (tuyến Content, điểm nghẽn, giữ chân / tái mua) và thư viện kiến thức nền.
# Chỉ tầng dữ liệu & công cụ, trên kho thử local. Không đụng Google Sheets thật.
# Chạy: bash tests/sprint3.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; WS="$TMP/ws"; D="$TMP/f"; mkdir -p "$D"
S() { python3 "$ROOT/bin/sheet" --ws "$WS" "$@"; }
PASS=0; FAIL=0
ok()   { local n="$1"; shift; if out=$("$@" 2>&1); then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n"; echo "$out" | sed 's/^/      /' | head -8; fi; }
has()  { local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n (thiếu '$p')"; echo "$out" | sed 's/^/      /' | head -10; fi; }
hasnt(){ local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then FAIL=$((FAIL+1)); echo "FAIL  $n (không được có '$p')"; echo "$out" | grep -- "$p" | head -3 | sed 's/^/      /'; else PASS=$((PASS+1)); echo "PASS  $n"; fi; }
col()  { S show "$1" | python3 -c "import json,sys; print(json.load(sys.stdin).get('$2',''))"; }

python3 "$ROOT/bin/sheet" ws-init "$WS" --brand "Tiệm thử" --ky 2611 >/dev/null

echo "=== Strategy có Funnel Map: điểm nghẽn ở Cân nhắc"
cat > "$D/st.json" <<'EOF'
{"Strategy ID":"ST-2611","Kỳ triển khai":"Tháng 11/2026","Từ ngày":"2026-11-01","Đến ngày":"2026-11-30","Mục tiêu Content & KPI":"Tăng inbox hỏi hàng",
 "Nhóm khách ưu tiên":"Sinh viên nữ","Thông điệp chính của kỳ":"Đồ cũ chọn đúng vẫn đẹp","Kênh chủ lực & vai trò":"TikTok kéo người mới",
 "Vấn đề / Insight trọng tâm":"Nhiều người xem nhưng lo chất lượng đồ cũ. Điểm nghẽn: Cân nhắc",
 "Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)":"Ưu tiên Cân nhắc (giả thuyết, cần kiểm chứng)"}
EOF
cat > "$D/plan.json" <<'EOF'
[{"Content Pillar":"Mua đồ thông minh","Kênh":"TikTok","Format chủ đạo":"Video ngắn","Giai đoạn phễu":"Cân nhắc","Ghi chú":"[Tuyến: Kiến thức / Hướng dẫn]"},
 {"Content Pillar":"Mua đồ thông minh","Kênh":"Facebook","Format chủ đạo":"Carousel","Giai đoạn phễu":"Cân nhắc"},
 {"Content Pillar":"Khách quen","Kênh":"Facebook","Format chủ đạo":"Bài chữ","Giai đoạn phễu":"Giữ chân / Tái mua"}]
EOF
ok "Strategy duyệt (Duyệt 01) — bảng có giai đoạn 'Giữ chân / Tái mua'" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' strategy set --file '$D/st.json' && python3 '$ROOT/bin/sheet' --ws '$WS' strategy plan --file '$D/plan.json' && python3 '$ROOT/bin/sheet' --ws '$WS' move ST-2611 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' approve ST-2611 --gate 01 --decision duyet --xac-nhan 'ok duyệt strategy'"
has  "'Giữ chân / Tái mua' lưu thành giá trị dropdown chuẩn 'Sau mua'" "Sau mua" S strategy show

echo "=== Calendar: tuyến Content, giai đoạn 4, cân bằng"
cat > "$D/cal.json" <<'EOF'
[{"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-02","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"3 sai lầm khi mua đồ cũ","Angle":"Tránh mua hớ","Tuyến Content":"Kiến thức / Tips","Việc Content cần làm":"Thu hút người mới","Loại phân phối":"Owned","Nguồn Content":"BGC","CTA":"Theo dõi","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-03","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Mẹo săn đồ đầu mùa","Angle":"Đi sớm","Tuyến Content":"Kiến thức / Tips","CTA":"Lưu","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-05","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Mẹo phối áo len cũ","Angle":"Một áo hai cách","Tuyến Content":"Kiến thức / Tips","CTA":"Lưu","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-07","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Mẹo giặt đồ len","Angle":"Không bị xù","Tuyến Content":"Kiến thức / Tips","CTA":"Lưu","Người phụ trách":"Lan","Mục tiêu Content":"Tiếp cận"},
 {"Content Pillar":"Mua đồ thông minh","Kênh chính":"Facebook","Format gốc":"Carousel","Ngày đăng dự kiến":"2026-11-08","Giai đoạn phễu":"Cân nhắc","Chủ đề (Topic)":"Cách kiểm tra chất liệu","Angle":"Soi đường may","Tuyến Content":"Kiến thức / Tips","CTA":"Lưu bài","Người phụ trách":"Mai","Mục tiêu Content":"Tạo tin tưởng"},
 {"Content Pillar":"Khách quen","Kênh chính":"Facebook","Format gốc":"Bài chữ","Ngày đăng dự kiến":"2026-11-09","Giai đoạn phễu":"Giữ chân / Tái mua","Chủ đề (Topic)":"Bảo quản đồ len","Angle":"Giữ đồ bền","Tuyến Content":"Sản phẩm / Offer","CTA":"Nhắn tin","Người phụ trách":"Mai","Mục tiêu Content":"Khách quay lại"}]
EOF
ok   "lập 6 bài gốc (giai đoạn 'Giữ chân / Tái mua' + tuyến Content)" S add Calendar --file "$D/cal.json"
has  "giai đoạn 'Giữ chân / Tái mua' ghi thành 'Sau mua'" "Sau mua" col CT-2611-006 "Giai đoạn phễu"
has  "Tuyến Content lưu được dù Sheets chưa có cột (thẻ trong Ghi chú)" "\[Tuyến: Kiến thức / Tips\]" col CT-2611-001 "Ghi chú"
has  "Việc Content cần làm / Loại phân phối / Nguồn Content cũng lưu thẻ" "\[Phân phối: Owned\]" col CT-2611-001 "Ghi chú"
has  "rà soát: lệch tuyến (5/6 bài cùng một tuyến)" "bài cùng tuyến 'Kiến thức / Tips'" S ra-soat-lich
has  "rà soát: điểm nghẽn Cân nhắc nhưng lịch dồn vào Biết" "điểm nghẽn ở giai đoạn Cân nhắc" S ra-soat-lich
has  "rà soát: tuyến không thường dùng cho giai đoạn đang ghi" "thường dùng cho" S ra-soat-lich
has  "rà soát in phân bổ tuyến" "Tuyến Content:" S ra-soat-lich
has  "phân bổ phễu dùng nhãn 'Giữ chân / Tái mua'" "Giữ chân / Tái mua" S ra-soat-lich --json

echo "=== Phương án điều chỉnh (chưa ghi) hết cảnh báo điểm nghẽn"
cat > "$D/pa.json" <<'EOF'
[{"Content ID":"CT-2611-002","Giai đoạn phễu":"Cân nhắc","Tuyến Content":"So sánh / Giải đáp"},
 {"Content ID":"CT-2611-003","Giai đoạn phễu":"Cân nhắc","Tuyến Content":"Chứng minh / Review"}]
EOF
hasnt "phương án cân lại → không còn cảnh báo điểm nghẽn" "điểm nghẽn ở giai đoạn" S ra-soat-lich --file "$D/pa.json"
hasnt "phương án cân lại → không còn lệch tuyến" "bài cùng tuyến" S ra-soat-lich --file "$D/pa.json"

echo "=== Bản đồ phễu (sheet pheu) + hiệu quả theo tuyến"
python3 - "$WS" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/06 Performance.json'; d=json.load(open(p,encoding='utf-8'))
def row(i,ct,view,click,inbox,lead,don): return {"Performance ID":f"PER-2611-00{i}","Content ID":ct,"Kênh":"TikTok","Mốc đo":"7 ngày","Lượt xem":str(view),"Click":str(click),"Inbox":str(inbox),"Lead":str(lead),"Đơn hàng":str(don),"Organic / Paid":"Organic"}
d['rows']+= [row(1,"CT-2611-001",40000,0,0,0,0),row(2,"CT-2611-002",30000,0,0,0,0),row(3,"CT-2611-003",25000,0,0,0,0),row(4,"CT-2611-005",3000,40,12,6,0)]
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
has  "pheu: bảng theo giai đoạn × tuyến" "Kiến thức / Tips (4)" S pheu
has  "pheu: Biết nhiều xem nhưng không ai đi tiếp" "không ai đi tiếp" S pheu
has  "pheu: in điểm nghẽn Strategy đã ghi" "Strategy ghi điểm nghẽn: Cân nhắc" S pheu
has  "pheu --json có tín hiệu" "tin_hieu" S pheu --json
has  "hiệu quả theo Tuyến Content" "Kiến thức / Tips" S hieu-qua --theo "Tuyến Content"
has  "hiệu quả theo giai đoạn dùng nhãn mới" "Giữ chân / Tái mua\|Biết" S hieu-qua --theo "Giai đoạn phễu"

echo "=== Thư viện kiến thức nền có đủ và được skill trỏ tới"
for f in pheu.md kien-thuc/README.md kien-thuc/he-thong-content.md kien-thuc/nguon-content.md kien-thuc/kenh-mang-luoi.md \
         kien-thuc/phan-phoi-chuyen-doi.md kien-thuc/trien-khai-noi-dung.md kien-thuc/ke-hoach-marketing.md; do
  ok "có references/$f" test -s "$ROOT/references/$f"
done
has  "skill strategy đọc pheu.md" "pheu.md" cat "$ROOT/skills/strategy/SKILL.md"
has  "skill calendar đọc pheu.md" "pheu.md" cat "$ROOT/skills/calendar/SKILL.md"
has  "skill track trỏ tới chẩn đoán theo tầng" "sheet pheu" cat "$ROOT/skills/track/SKILL.md"
has  "skill write trỏ tới kiến thức triển khai" "kien-thuc/trien-khai-noi-dung.md" cat "$ROOT/skills/write/SKILL.md"
hasnt "không đưa dữ liệu case thật thành quy tắc (Second Story / Biluxury)" "Second Story\|Biluxury" cat "$ROOT"/references/kien-thuc/*.md "$ROOT/references/pheu.md"

echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
if [ -n "${GIU_LAI:-}" ]; then echo "$WS"; else rm -rf "$TMP"; fi
[ "$FAIL" -eq 0 ]
