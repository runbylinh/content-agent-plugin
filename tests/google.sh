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
PEND() { python3 -c "import json,os,sys; p=sys.argv[1]; print(sum(len(i.get('cells') or {}) for i in json.load(open(p))) if os.path.exists(p) else 0)" "$WS/data/2611/_pending.json"; }
CELL_OF() { $SIM read "$G" "$TMP/g.json" && python3 -c "
import json,sys; g=json.load(open(sys.argv[1]))['values']['03 Calendar']; print(next(i+1 for i,r in enumerate(g) if r and r[0]==sys.argv[2]))" "$TMP/g.json" "$1"; }
dot() { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d.get('$1', ''))" "$TMP/push.json" 2>/dev/null; }
PUSH() {  # gửi lần lượt từng đợt (như agent) cho tới khi hàng chờ trống
  while S push > "$TMP/push.json" && grep -q '"dot"' "$TMP/push.json"; do
    $SIM apply "$G" "$TMP/push.json" >/dev/null && S push --xong --dot "$(dot dot)" >/dev/null || return 1
  done
}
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
ok   "strategy plan (Tỷ trọng / số bài dạng chữ số thập phân)" S strategy plan --json '[{"Content Pillar":"Chọn đồ","Kênh":"TikTok","Format chủ đạo":"Video ngắn","Tỷ trọng":"0.2","Số bài / tuần":"0,5"},{"Content Pillar":"Phối đồ","Kênh":"Facebook","Format chủ đạo":"Ảnh đơn","Tỷ trọng":"15%","Số bài / tuần":"2"}]'
NUMS() { S push > "$TMP/push.json"; python3 - "$TMP/push.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1])); out=[]
for op in d["lenh"]:
    for rq in op.get("requests", []):
        for v in rq.get("updateCells", {}).get("rows", [{}])[0].get("values", []):
            uv = v["userEnteredValue"]
            out.append(("n%g" % uv["numberValue"]) if "numberValue" in uv else "s")
print(" ".join(x for x in out if x.startswith("n")))
PY
}
eq   "lỗi 1: '0.2', '0,5', '15%', '2' ghi numberValue (ô Tổng tỷ trọng Pillar tính được)" "n0.2 n0.5 n0.15 n2" NUMS
eq   "lỗi 1: '15%' kèm định dạng phần trăm" "PERCENT" bash -c "grep -o '\"type\": \"PERCENT\"' '$TMP/push.json' | head -1 | grep -o PERCENT"
eq   "lỗi 1: giữ chữ cho số 0 đầu / số dài / dễ nhầm hàng nghìn" "s s s s n0.2 n0.15 n-3 n1.5" python3 -c "
import sys; sys.path.insert(0, '$ROOT/bin')
from sheetlib.connector import cell_value
print(' '.join(('n%g' % u['numberValue']) if 'numberValue' in u else 's' for u, f in map(cell_value, ['0912345678', '7351234567890123456', '1.000', 'ST-2611', '0.2', '0,15', '-3', '1.5'])))"
ok   "push Strategy" PUSH
eq   "Tỷ trọng ghi lên Sheets là số 0.2" "0.2" $SIM cell "$G" "02 Strategy" D31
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

echo "=== Lỗi 3: lựa chọn duyệt của người dùng trên Sheets không bị ghi đè"
ok   "trình Duyệt 02 bài 2" S move CT-2611-002 "Chờ duyệt"
ok   "đổi ghi chú bài 3 (ô thường)" S update CT-2611-003 --json '{"Ghi chú":"ghi chú mới của agent"}'
ok   "push in đợt ghi" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' push > '$TMP/push.json'"
eq   "đợt có ô duyệt kèm kiem_tra_truoc (giá trị gốc Bản nháp)" "'03 Calendar'!X5=Bản nháp" python3 -c "
import json; d=json.load(open('$TMP/push.json')); print(' '.join(c['range']+'='+c['phai_la'] for c in d.get('kiem_tra_truoc', [])))"
python3 - "$G" <<'PY'
import json,sys
g=json.load(open(sys.argv[1])); g["tabs"]["03 Calendar"][4][23]="Đã duyệt"
json.dump(g,open(sys.argv[1],"w"),ensure_ascii=False)
PY
deny "người dùng vừa chọn Đã duyệt ở X5 → đợt ghi bị dừng (không ghi đè)" $SIM apply "$G" "$TMP/push.json"
eq   "ô X5 vẫn là lựa chọn của người dùng" "Đã duyệt" $SIM cell "$G" "03 Calendar" X5
deny "đọc lại thường vẫn bị chặn khi còn hàng chờ" PULL
ok   "pull --gop: giữ Đã duyệt trên Sheets, báo ô bị bỏ" bash -c "$SIM read '$G' '$TMP/pull.json' && python3 '$ROOT/bin/sheet' --ws '$WS' pull --file '$TMP/pull.json' --gop | grep -q 'X5: trên Sheets đang là .Đã duyệt'"
eq   "bản đệm thấy Đã duyệt" "Đã duyệt" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' show CT-2611-002 | python3 -c \"import json,sys; print(json.load(sys.stdin)['Trạng thái duyệt Calendar'])\""
eq   "thay đổi không xung đột (ghi chú bài 3) vẫn chờ ghi, ô X5 bỏ khỏi hàng chờ" "1" PEND
ok   "push phần còn lại" PUSH
eq   "X5 vẫn Đã duyệt sau push" "Đã duyệt" $SIM cell "$G" "03 Calendar" X5
ok   "ghi chú bài 3 đã ghi" bash -c "$SIM cell '$G' '03 Calendar' AA7 | grep -q 'ghi chú mới của agent'"
ok   "đọc lại" PULL
ok   "sync áp dụng duyệt trên Sheets" S sync
ok   "push sau sync" PUSH
eq   "X5 vẫn Đã duyệt" "Đã duyệt" $SIM cell "$G" "03 Calendar" X5
ok   "đọc lại" PULL
ok   "agent sửa bài 3 khi người dùng chưa đổi gì → pull --gop giữ thay đổi" S update CT-2611-003 --json '{"Ghi chú":"lần 2"}'
ok   "pull --gop" bash -c "$SIM read '$G' '$TMP/pull.json' && python3 '$ROOT/bin/sheet' --ws '$WS' pull --file '$TMP/pull.json' --gop"
ok   "push" PUSH
ok   "thay đổi của agent được ghi" bash -c "$SIM cell '$G' '03 Calendar' AA7 | grep -q 'lần 2'"

echo "=== Lỗi 2: push lớn chia đợt nhỏ, hàng chờ chỉ xoá phần đã ghi"
ITEMS=$(python3 -c "
import json; print(json.dumps([{'Content Pillar':'Chọn đồ','Kênh chính':'TikTok','Format gốc':'Video ngắn','Chủ đề (Topic)':'Bài số %d — '%i + 'chữ dài '*40,'Angle':'góc %d'%i,'Hook đề xuất':'hook %d'%i,'CTA':'Nhắn tin','Ghi chú':'x'} for i in range(40)], ensure_ascii=False))")
ok   "thêm 40 bài một lúc" S add Calendar --json "$ITEMS"
ok   "push in đợt 1" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' push > '$TMP/push.json'"
eq   "chia ≥ 5 đợt, đang ở đợt 1" "1 ok" python3 -c "
import json; d=json.load(open('$TMP/push.json')); print(d['dot'], 'ok' if d['so_dot'] >= 5 else d['so_dot'])"
eq   "mọi đợt ≤ 15 yêu cầu và ≤ 8KB" "ok" bash -c "
n=\$(python3 -c \"import json; print(json.load(open('$TMP/push.json'))['so_dot'])\"); bad=0
for k in \$(seq 1 \$n); do python3 '$ROOT/bin/sheet' --ws '$WS' push --dot \$k | python3 -c \"
import json,sys; d=json.load(sys.stdin); r=d['lenh'][0]['requests']; sys.exit(0 if len(r) <= 15 and len(json.dumps(r, ensure_ascii=False)) <= 8000 else 1)\" || bad=1; done; [ \$bad = 0 ] && echo ok"
ok   "push lại → vẫn đợt 1 (kế hoạch giữ nguyên số đợt)" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' push > '$TMP/push.json' && grep -q '\"dot\": 1,' '$TMP/push.json'"
ok   "gửi đợt 1" $SIM apply "$G" "$TMP/push.json"
ok   "push --xong --dot 1" S push --xong --dot 1
deny "đánh dấu lại đợt 1 → báo đã ghi" S push --xong --dot 1
ok   "hàng chờ còn phần chưa ghi" test "$(PEND)" -gt 0
eq   "push tiếp → đợt 2" "2" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' push | python3 -c \"import json,sys; print(json.load(sys.stdin)['dot'])\""
deny "còn đợt chưa ghi → chặn đọc lại" PULL
ok   "gửi nốt từng đợt" PUSH
eq   "hàng chờ trống" "Không có gì chờ ghi." S push
eq   "bài cuối (CT-2611-043) đã lên Sheets" "CT-2611-043" bash -c "$SIM read '$G' '$TMP/pull.json' && python3 -c \"
import json; g=json.load(open('$TMP/pull.json'))['values']['03 Calendar']; print([r[0] for r in g if r and r[0].startswith('CT-')][-1])\""
ok   "đọc lại" PULL
eq   "đủ 43 bài sau khi đọc lại" "43" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' get Calendar --json | python3 -c \"import json,sys; print(len(json.load(sys.stdin)))\""
ok   "sửa 1 ô sau khi đã in đợt" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' update CT-2611-010 --json '{\"Angle\":\"góc A\"}' && python3 '$ROOT/bin/sheet' --ws '$WS' push > '$TMP/push.json' && python3 '$ROOT/bin/sheet' --ws '$WS' update CT-2611-010 --json '{\"Angle\":\"góc B\"}'"
ok   "gửi đợt đã in (góc A) + --xong" bash -c "$SIM apply '$G' '$TMP/push.json' >/dev/null && python3 '$ROOT/bin/sheet' --ws '$WS' push --xong --dot 1"
ok   "giá trị đổi sau khi in vẫn còn chờ ghi → push" PUSH
eq   "Sheets nhận giá trị mới nhất" "góc B" $SIM cell "$G" "03 Calendar" "M$(CELL_OF CT-2611-010)"
deny "--xong khi chưa in lệnh ghi → không xoá hàng chờ" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' update CT-2611-010 --json '{\"Angle\":\"góc C\"}' >/dev/null && python3 '$ROOT/bin/sheet' --ws '$WS' push --xong"

echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
rm -rf "$TMP"
[ "$FAIL" -eq 0 ]
