#!/usr/bin/env bash
# Kiểm thử chế độ kết nối Google Sheets của Claude (không Apps Script) trên Google Sheets GIẢ LẬP (tests/google_sim.py).
# Vòng: pull (đọc) → lệnh sheet → push (in lệnh ghi) → áp lên lưới giả lập → pull lại → kiểm tra ô.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; WS="$TMP/ws"; G="$TMP/grid.json"; SIM="python3 $ROOT/tests/google_sim.py"
S() { python3 "$ROOT/bin/sheet" --ws "$WS" "$@"; }
PASS=0; FAIL=0
ok()   { local n="$1"; shift; if out=$("$@" 2>&1); then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n"; echo "$out" | sed 's/^/      /' | head -8; fi; }
deny() { local n="$1"; shift; if out=$("$@" 2>&1); then FAIL=$((FAIL+1)); echo "FAIL  $n (lẽ ra bị chặn)"; echo "$out" | sed 's/^/      /' | head -5; else PASS=$((PASS+1)); echo "PASS  $n  → $(echo "$out" | head -1 | cut -c1-100)"; fi; }
eq()   { local n="$1" want="$2"; shift 2; got=$("$@" 2>&1); if [ "$got" = "$want" ]; then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n (muốn '$want', được '$got')"; fi; }
PULL() { $SIM read "$G" "$TMP/pull.json" && S pull --file "$TMP/pull.json" >/dev/null; }
PUSH() { S push > "$TMP/push.json" && $SIM apply "$G" "$TMP/push.json" >/dev/null && S push --xong >/dev/null; }
last() { S get "$1" --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['$2'])"; }

python3 "$ROOT/bin/sheet" ws-init "$WS" --brand "Thử Google" --ky 2611 >/dev/null
$SIM init "$G"
ok   "connect --google (không cần Apps Script)" S connect --google --sheet-url "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcdefGh/edit"
eq   "mặc định duyệt trên Sheets" "Chế độ duyệt: tren-sheet" S che-do-duyet
ok   "pull-plan in đủ vùng cần đọc" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' pull-plan | grep -q \"'03 Calendar'!A1\""
deny "chưa đọc file → lệnh báo rõ, không đoán" S get Calendar
ok   "pull: đọc file về máy" PULL
ok   "check: tiêu đề dòng 3, file dùng được" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' check | grep -q 'dòng 3'"
ok   "init: tạo 2 tab ẩn (hàng chờ)" S init --dong-y
ok   "push in lệnh addSheet ẩn + ghi tiêu đề" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' push | grep -q addSheet"
deny "còn thay đổi chưa ghi → chặn đọc lại (mất thay đổi)" S pull --file "$TMP/pull.json"
ok   "push → áp lên Google giả lập → --xong" PUSH
ok   "đọc lại sau khi ghi" PULL
eq   "tab ẩn _Log duyệt có trên Google giả lập" "Log ID" $SIM cell "$G" "_Log duyệt" A1

echo "=== Strategy (biểu mẫu) qua kết nối"
ok   "strategy set" S strategy set --json '{"Strategy ID":"ST-2611","Kỳ triển khai":"T11","Mục tiêu Content & KPI":"Inbox","Nhóm khách ưu tiên":"Sinh viên","Thông điệp chính của kỳ":"x","Kênh chủ lực & vai trò":"TikTok"}'
ok   "strategy plan" S strategy plan --json '[{"Content Pillar":"Chọn đồ","Kênh":"TikTok","Format chủ đạo":"Video ngắn"}]'
ok   "push Strategy" PUSH
eq   "Strategy ID nằm đúng ô cột C" "ST-2611" $SIM cell "$G" "02 Strategy" C3
ok   "đọc lại" PULL
ok   "trình duyệt Strategy" S move ST-2611 "Chờ duyệt"
ok   "push" PUSH
deny "chế độ duyệt trên Sheets: agent không tự Duyệt 01" S approve ST-2611 --gate 01 --decision duyet --xac-nhan "ok"
python3 - "$G" <<'PY'
import json,sys
g=json.load(open(sys.argv[1])); rows=g["tabs"]["02 Strategy"]
for r in rows:
    if r and r[0]=="Trạng thái duyệt Strategy": r[2]="Đã duyệt"
    if r and r[0]=="Người duyệt": r[2]="Linh"
json.dump(g,open(sys.argv[1],"w"),ensure_ascii=False)
PY
ok   "người dùng chọn Đã duyệt trên Sheets → đọc lại thấy" bash -c "$SIM read '$G' '$TMP/pull.json' && python3 '$ROOT/bin/sheet' --ws '$WS' pull --file '$TMP/pull.json' >/dev/null && python3 '$ROOT/bin/sheet' --ws '$WS' strategy show | grep -q 'Đã duyệt'"

echo "=== Calendar / Production qua kết nối"
ok   "thêm bài vào lịch" S add Calendar --json '{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Chọn size","Chuỗi / Series":"Chọn đồ"}'
eq   "mọi thay đổi gộp thành MỘT lệnh ghi" '"so_lenh": 1,' bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' push | grep -o '\"so_lenh\": 1,'"
ok   "push" PUSH
eq   "bài đầu tiên dùng lại dòng 4 có sẵn mặc định (Content ID ở A4)" "CT-2611-001" $SIM cell "$G" "03 Calendar" A4
ok   "đọc lại" PULL
eq   "thẻ Chuỗi + phiên bản Strategy lưu vào Ghi chú (file chưa có cột)" "[Strategy v: v1.0] [Chuỗi: Chọn đồ]" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' show CT-2611-001 | python3 -c \"import json,sys; print(json.load(sys.stdin)['Ghi chú'])\""
ok   "thêm bài 2 → dòng 5" S add Calendar --json '{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Kiểm vải"}'
ok   "push" PUSH
eq   "bài 2 ở dòng 5" "CT-2611-002" $SIM cell "$G" "03 Calendar" A5
python3 - "$G" <<'PY'
import json,sys
g=json.load(open(sys.argv[1])); g["tabs"]["03 Calendar"].append([""]*26 + ["người dùng tự ghi chú dòng 6"])
json.dump(g,open(sys.argv[1],"w"),ensure_ascii=False)
PY
ok   "đọc lại (người dùng có ghi chú ở dòng 6 không có ID)" PULL
ok   "thêm bài 3" S add Calendar --json '{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Phối đồ"}'
ok   "push" PUSH
eq   "không ghi đè dòng có chữ của người dùng" "người dùng tự ghi chú dòng 6" $SIM cell "$G" "03 Calendar" AA6
eq   "bài 3 xuống dòng 7" "CT-2611-003" $SIM cell "$G" "03 Calendar" A7
ok   "đọc lại" PULL
ok   "trình Duyệt 02 (nhiều ô trong một lệnh)" S move CT-2611-001 "Chờ duyệt"
ok   "push" PUSH
eq   "chỉ ghi ô thay đổi (Trạng thái duyệt Calendar = cột X)" "Chờ duyệt" $SIM cell "$G" "03 Calendar" X4

echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
rm -rf "$TMP"
[ "$FAIL" -eq 0 ]
