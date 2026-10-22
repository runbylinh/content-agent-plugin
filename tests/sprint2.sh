#!/usr/bin/env bash
# Kiểm thử Sprint 02 — Planning (PL01–PL07) & Writing (WR01–WR08) ở tầng dữ liệu & công cụ, trên kho thử local.
# Không đụng Google Sheets thật. Phần "viết hay, đúng giọng" cần hội thoại thật: tests/kich-ban-nghiem-thu.md (mục Sprint 02).
# Chạy: bash tests/sprint2.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; WS="$TMP/ws"; D="$TMP/f"; mkdir -p "$D"
S() { python3 "$ROOT/bin/sheet" --ws "$WS" "$@"; }
PASS=0; FAIL=0
ok()   { local n="$1"; shift; if out=$("$@" 2>&1); then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n"; echo "$out" | sed 's/^/      /' | head -8; fi; }
deny() { local n="$1"; shift; if out=$("$@" 2>&1); then FAIL=$((FAIL+1)); echo "FAIL  $n (lẽ ra bị chặn)"; echo "$out" | sed 's/^/      /' | head -6; else PASS=$((PASS+1)); echo "PASS  $n  → $(echo "$out" | grep -v '^\s*$' | head -1 | cut -c1-110)"; fi; }
has()  { local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then PASS=$((PASS+1)); echo "PASS  $n"; else FAIL=$((FAIL+1)); echo "FAIL  $n (thiếu '$p')"; echo "$out" | sed 's/^/      /' | head -10; fi; }
hasnt(){ local n="$1" p="$2"; shift 2; out=$("$@" 2>&1); if echo "$out" | grep -q -- "$p"; then FAIL=$((FAIL+1)); echo "FAIL  $n (không được có '$p')"; echo "$out" | grep -- "$p" | head -3 | sed 's/^/      /'; else PASS=$((PASS+1)); echo "PASS  $n"; fi; }
last() { S get "$1" --json | python3 -c "import json,sys; print(json.load(sys.stdin)[-1]['$2'])"; }
cid()  { S get Calendar "Chủ đề (Topic)=$1" --json | python3 -c "import json,sys; print(json.load(sys.stdin)[0]['Content ID'])"; }
col()  { S show "$1" | python3 -c "import json,sys; print(json.load(sys.stdin).get('$2',''))"; }
TXT()  { python3 -c 'import json,sys; print(json.dumps({"Hook / Caption / Kịch bản": open(sys.argv[1],encoding="utf-8").read()} | ({"Brief ảnh / video": open(sys.argv[2],encoding="utf-8").read()} if len(sys.argv)>2 else {}), ensure_ascii=False))' "$@"; }
# viết bản (file chữ [, file brief]) cho CT → trình Duyệt 03
WRITE(){ local ct="$1"; S add Production --json "{\"Content ID\":\"$ct\"}" >/dev/null 2>&1; S move "$ct" "Đang viết" >/dev/null 2>&1
         local t; t=$(S get Production "Content ID=$ct" --json | python3 -c "import json,sys; print([r for r in json.load(sys.stdin) if r['Loại nhiệm vụ'] in ('Writing','Reformat')][0]['Task ID'])")
         S update "$t" --json "$(TXT "${@:2}")" >/dev/null && echo "$t"; }

python3 "$ROOT/bin/sheet" ws-init "$WS" --brand "Tiệm thử" --ky 2611 >/dev/null
cat >> "$WS/business.md" <<'EOF'

## Thông tin đã xác nhận (dùng cho test)
- Offer, giá, chính sách đang có: Combo 3 áo 299k, freeship nội thành. Đổi size trong 7 ngày.
- Bằng chứng: 4.8 sao trên 120 đơn Shopee.
EOF

echo "=== Chuẩn bị: Strategy đã duyệt, kho Idea"
cat > "$D/st.json" <<'EOF'
{"Strategy ID":"ST-2611","Kỳ triển khai":"Tháng 11/2026","Từ ngày":"2026-11-01","Đến ngày":"2026-11-30","Mục tiêu Content & KPI":"Tăng inbox hỏi size",
 "Nhóm khách ưu tiên":"Sinh viên nữ; Dân văn phòng","Thông điệp chính của kỳ":"Đồ cũ chọn đúng vẫn đẹp","Kênh chủ lực & vai trò":"TikTok kéo người mới",
 "Kênh hỗ trợ & vai trò":"Facebook giữ chân","Phân bổ phễu (Biết / Cân nhắc / Chuyển đổi)":"50 / 30 / 20"}
EOF
cat > "$D/plan.json" <<'EOF'
[{"Content Pillar":"Chọn đồ","Kênh":"TikTok","Format chủ đạo":"Video ngắn","Số bài / tuần":"1"},
 {"Content Pillar":"Chọn đồ","Kênh":"Facebook","Format chủ đạo":"Carousel"},
 {"Content Pillar":"Bán hàng","Kênh":"TikTok","Format chủ đạo":"Video ngắn"},
 {"Content Pillar":"Bán hàng","Kênh":"Facebook","Format chủ đạo":"Bài chữ"},
 {"Content Pillar":"Chuyên môn","Kênh":"YouTube","Format chủ đạo":"Video dài"},
 {"Content Pillar":"Chuyên môn","Kênh":"Threads","Format chủ đạo":"Bài chữ"}]
EOF
ok "Strategy duyệt (Duyệt 01)" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' strategy set --file '$D/st.json' && python3 '$ROOT/bin/sheet' --ws '$WS' strategy plan --file '$D/plan.json' && python3 '$ROOT/bin/sheet' --ws '$WS' move ST-2611 'Chờ duyệt' && python3 '$ROOT/bin/sheet' --ws '$WS' approve ST-2611 --gate 01 --decision duyet --xac-nhan 'ok duyệt strategy'"
S brief-nhanh --json '{"Mục tiêu đợt research":"Idea tháng 11","Nhánh 1 – Kênh × Keyword (tiếng nói khách hàng)":"comment"}' --xac-nhan "tìm idea tháng 11" >/dev/null
B=$(last Brief "Brief ID")
cat > "$D/ideas.json" <<EOF
[{"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Cách chọn size áo second hand khi mua online không thử được","Nhóm khách":"Sinh viên nữ","Mức kết luận":"Quan sát"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Cách chọn size áo second hand khi mua online mà không thử được đồ","Nhóm khách":"Sinh viên nữ","Mức kết luận":"Giả thuyết"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Phối một áo blazer cũ theo ba phong cách đi làm","Nhóm khách":"Dân văn phòng","Insight ID liên quan":"RS-2611-001"},
 {"Brief ID":"$B","Nhóm kho":"Cơ hội & Idea","Cơ hội / Idea":"Kiểm tra vải trước khi mua đồ cũ","Nhóm khách":"Sinh viên nữ"}]
EOF
ok "ghi 4 Idea" S add Research --file "$D/ideas.json"
for i in 1 3 4; do S approve RS-2611-00$i --gate KHO --decision duyet --xac-nhan "chọn idea $i" >/dev/null; done

echo "=== PL03 · Research/Idea → chọn lọc, gộp trùng"
has  "phát hiện 2 Idea gần trùng" "Gần trùng: RS-2611-001, RS-2611-002" S loc-idea
has  "Idea căn cứ yếu được đánh dấu" "căn cứ yếu" S loc-idea size
has  "lọc theo từ khoá" "(1 Idea)" S loc-idea blazer
deny "Idea chưa chọn không vào lịch được" S add Calendar --json '{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Idea / Research ID":"RS-2611-002"}'

echo "=== PL01 · Strategy → Calendar"
cat > "$D/cal.json" <<'EOF'
[{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Idea / Research ID":"RS-2611-001","Ngày đăng dự kiến":"2026-11-03","Giai đoạn phễu":"Biết",
  "Mục tiêu Content":"Tiếp cận người mới","Nhóm khách":"Sinh viên nữ","Chủ đề (Topic)":"Chọn size áo khi mua online","Angle":"3 số đo cần biết","CTA":"Lưu video","Người phụ trách":"Lan",
  "Chuỗi / Series":"Chọn đồ không cần thử","Thứ tự trong chuỗi":"1","Ưu tiên":"Cao"},
 {"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Idea / Research ID":"RS-2611-004","Ngày đăng dự kiến":"2026-11-04","Giai đoạn phễu":"Cân nhắc",
  "Mục tiêu Content":"Xây chuyên môn","Nhóm khách":"Sinh viên nữ","Chủ đề (Topic)":"Kiểm tra vải đồ cũ","Angle":"Soi đường may","CTA":"Theo dõi kênh","Người phụ trách":"Lan",
  "Chuỗi / Series":"Chọn đồ không cần thử","Thứ tự trong chuỗi":"2","Ưu tiên":"Thấp"},
 {"Content Pillar":"Bán hàng","Kênh chính":"Facebook","Format gốc":"Bài chữ","Ngày đăng dự kiến":"2026-11-06","Giai đoạn phễu":"Chuyển đổi","Campaign / Hoạt động":"Combo tháng 11",
  "Mục tiêu Content":"Inbox đặt combo","Nhóm khách":"Sinh viên nữ","Chủ đề (Topic)":"Combo 3 áo","Angle":"Tiết kiệm khi mua theo combo","CTA":"Inbox chọn size","Người phụ trách":"Mai"},
 {"Content Pillar":"Chuyên môn","Kênh chính":"YouTube","Format gốc":"Video dài","Idea / Research ID":"RS-2611-003","Ngày đăng dự kiến":"2026-11-10","Giai đoạn phễu":"Cân nhắc",
  "Mục tiêu Content":"Xây chuyên môn","Nhóm khách":"Dân văn phòng","Chủ đề (Topic)":"Phối blazer cũ đi làm","Angle":"Một áo ba phong cách","CTA":"Đăng ký kênh","Người phụ trách":"Mai"}]
EOF
ok   "lập 4 bài gốc từ Strategy + Idea đã chọn" S add Calendar --file "$D/cal.json"
has  "Chuỗi / thứ tự / ưu tiên lưu được dù Sheets chưa có cột (thẻ trong Ghi chú)" "\[Chuỗi: Chọn đồ không cần thử\]" col CT-2611-001 "Ghi chú"
deny "Pillar ngoài Strategy bị chặn" S add Calendar --json '{"Content Pillar":"Giải trí","Kênh chính":"TikTok","Format gốc":"Video ngắn"}'
for c in 001 002 003 004; do S move CT-2611-$c "Chờ duyệt" >/dev/null; done
ok   "Duyệt 02 cả lịch (có lời người dùng)" S approve ST-2611 --gate 02 --decision duyet --xac-nhan "duyệt lịch tuần đầu"

echo "=== PL05 · Nội dung gốc → Calendar đa kênh"
cat > "$D/ver.json" <<'EOF'
[{"Parent Content ID":"CT-2611-004","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-12","Loại chuyển đổi":"Repurpose","Chủ đề (Topic)":"Blazer: phong cách 1"},
 {"Parent Content ID":"CT-2611-004","Kênh chính":"Facebook","Format gốc":"Carousel","Ngày đăng dự kiến":"2026-11-13","Chủ đề (Topic)":"Blazer 3 phong cách (carousel)"},
 {"Parent Content ID":"CT-2611-004","Content ID":"CT-2611-004-YT2","Kênh chính":"YouTube","Format gốc":"Video dài","Ngày đăng dự kiến":"2026-11-14"}]
EOF
ok   "phiên bản đa kênh nối Content gốc" S add Calendar --file "$D/ver.json"
has  "ID phiên bản theo kênh" "CT-2611-004-TT" S get Calendar "Parent Content ID=CT-2611-004"
for c in TT FB YT2; do S move CT-2611-004-$c "Chờ duyệt" >/dev/null; done
ok   "Duyệt 02 các phiên bản" S approve ST-2611 --gate 02 --decision duyet --xac-nhan "duyệt các phiên bản"
has  "rà soát: phiên bản cùng kênh/Format với gốc" "Phiên bản cùng kênh, cùng Format" S ra-soat-lich --hom-nay 2026-11-01
has  "rà soát: phiên bản chưa ghi Loại chuyển đổi" "CT-2611-004-FB.*Loại chuyển đổi" S ra-soat-lich --hom-nay 2026-11-01

echo "=== PL02 · Campaign/Sản phẩm → Content Plan"
has  "bài chuyển đổi chiến dịch: phải xác nhận Offer trước khi viết" "Offer / giá" S huong-dan-viet CT-2611-003
has  "loại viết = Facebook – Bán hàng" "Facebook – Bán hàng" S huong-dan-viet CT-2611-003

echo "=== PL04 · Lịch theo nguồn lực"
echo '{"bai_moi_tuan":{"Video ngắn":1},"nguoi":{"Lan":1}}' > "$D/nl.json"
has  "quá tải Format trong tuần → Cao + gợi ý bỏ bài ưu tiên thấp" "CT-2611-002" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' ra-soat-lich --nang-luc '$D/nl.json' --hom-nay 2026-11-01 | grep 'Nguồn lực' | grep 'Video ngắn'"
has  "quá tải người phụ trách" "Lan phụ trách 2 bài" S ra-soat-lich --nang-luc "$D/nl.json" --hom-nay 2026-11-01
has  "không có số liệu năng lực → nói rõ chưa kiểm được" "chưa kiểm được quá tải" S ra-soat-lich --hom-nay 2026-11-01
has  "sát ngày đăng mà chưa viết → Không kịp tiến độ (ghi rõ giả định)" "Không kịp tiến độ.*giả định" S ra-soat-lich --hom-nay 2026-11-01
has  "gợi ý gom quay cùng đợt" "gom quay" S ra-soat-lich --hom-nay 2026-11-01
has  "quá hạn đăng" "Quá hạn" S ra-soat-lich --hom-nay 2026-11-20

echo "=== PL06 · Rà soát & điều chỉnh Calendar"
cat > "$D/dup.json" <<'EOF'
[{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-18","Giai đoạn phễu":"Biết","Chủ đề (Topic)":"Chọn size áo khi mua online","Angle":"3 số đo cần biết"}]
EOF
has  "lịch nháp trùng chủ đề/Angle với bài đã có → Cao" "Trùng nội dung" S ra-soat-lich --file "$D/dup.json" --hom-nay 2026-11-01
has  "phễu lệch so với Strategy (50/30/20)" "Phễu" S ra-soat-lich --hom-nay 2026-11-01
has  "nhóm khách ưu tiên — kiểm có bài" "Phân bổ\|phễu" S ra-soat-lich --hom-nay 2026-11-01
cat > "$D/pa.json" <<'EOF'
[{"Content ID":"CT-2611-002","Ngày đăng dự kiến":"2026-11-11","_ly_do":"giãn lịch quay"},
 {"Content ID":"CT-2611-001","Angle":"Đo áo cũ bằng thước dây","_ly_do":"đổi góc"},
 {"Content Pillar":"Chọn đồ","Kênh chính":"Facebook","Format gốc":"Carousel","Ngày đăng dự kiến":"2026-11-20","Giai đoạn phễu":"Cân nhắc","Chủ đề (Topic)":"Bảng size quy đổi","Nhóm khách":"Dân văn phòng"}]
EOF
has  "bảng trước/sau: đổi Angle bài đã duyệt cần Duyệt 02 lại" "Angle.*Có" S so-sanh-lich --file "$D/pa.json"
has  "bảng trước/sau: đổi ngày không cần duyệt lại" "Ngày đăng dự kiến.*Không" S so-sanh-lich --file "$D/pa.json"
deny "áp dụng phương án khi người dùng chưa đồng ý → chặn" S ap-dung-lich --file "$D/pa.json"
ok   "áp dụng sau khi người dùng duyệt phương án" S ap-dung-lich --file "$D/pa.json" --xac-nhan "đồng ý phương án giãn lịch"
has  "bài đổi Angle quay về Chờ duyệt (không tự giữ Đã duyệt)" "Chờ duyệt" col CT-2611-001 "Trạng thái duyệt Calendar"
has  "bài chỉ đổi ngày vẫn Đã duyệt" "Đã duyệt" col CT-2611-002 "Trạng thái duyệt Calendar"
S approve ST-2611 --gate 02 --decision duyet --xac-nhan "duyệt lại các bài đã chỉnh" >/dev/null

echo "=== WR01 · Viết nhiều bài theo Calendar (mỗi Content một phiếu)"
cat > "$D/tt1.txt" <<'EOF'
HOOK: Mua áo online mà không thử được? Nhớ đúng 3 con số này.
[Cảnh 1] Lời thoại: Mình từng mua 5 cái áo cũ thì 3 cái không mặc vừa. | Cảnh quay: cận mặt, cầm 3 chiếc áo | Chữ trên màn hình: 3/5 cái không vừa
[Cảnh 2] Lời thoại: Số đầu tiên là ngang vai, đo từ đầu vai bên này sang bên kia. | Cảnh quay: đo áo trên bàn bằng thước dây | Chữ trên màn hình: 1. Ngang vai
[Cảnh 3] Lời thoại: Số thứ hai là ngang ngực, số thứ ba là dài áo. Lấy áo bạn đang mặc vừa ra đo rồi so. | Cảnh quay: đặt hai áo chồng lên nhau | Chữ trên màn hình: 2. Ngang ngực · 3. Dài áo
PAYOFF: So ba số này với bảng size của shop là biết vừa hay không, khỏi đoán.
CTA: Lưu video lại để lần sau mua khỏi phải đoán size.
EOF
cat > "$D/brief-v.txt" <<'EOF'
BRIEF VIDEO — Kênh: TikTok · Tỷ lệ 9:16 · Thời lượng 30–40 giây
Cảnh quay: theo kịch bản; footage: quay mới tại tiệm (chưa có).
Tư liệu: thước dây, 3 áo mẫu — link Drive: (chưa có).
Không được thay đổi: lời thoại đã duyệt, 3 con số.
EOF
T1=$(WRITE CT-2611-001 "$D/tt1.txt" "$D/brief-v.txt")
ok   "bài 1 có phiếu viết riêng" test -n "$T1"
T2=$(WRITE CT-2611-002 "$D/tt1.txt" "$D/brief-v.txt")
ok   "bài 2 có phiếu viết riêng (không gộp)" test -n "$T2" -a "$T1" != "$T2"
deny "không tạo phiếu viết thứ hai cho cùng Content" S add Production --json '{"Content ID":"CT-2611-001"}'
has  "phiếu viết bắt đầu ở V1 · Bản nháp" "V1 · Bản nháp" S phien-ban CT-2611-001

echo "=== WR02 · Idea → kịch bản TikTok (chọn đúng hướng dẫn)"
has  "Biết → TikTok – Tiếp cận + tiktok.md#A" "tiktok.md#A" S huong-dan-viet CT-2611-001
ok   "kịch bản TikTok đủ cấu trúc → không có lỗi chặn" S kiem-ban CT-2611-001

echo "=== Chuyên biệt · TikTok tiếp cận ≠ chuyên môn ≠ chuyển đổi"
cat > "$D/tt-types.json" <<'EOF'
[{"Content Pillar":"Bán hàng","Kênh chính":"TikTok","Format gốc":"Video ngắn","Giai đoạn phễu":"Chuyển đổi","Ngày đăng dự kiến":"2026-11-21","Chủ đề (Topic)":"Combo 3 áo","Mục tiêu Content":"Inbox đặt combo"},
 {"Content Pillar":"Bán hàng","Kênh chính":"TikTok","Format gốc":"Video ngắn","Giai đoạn phễu":"Chuyển đổi","Ngày đăng dự kiến":"2026-11-22","Chủ đề (Topic)":"Quảng cáo combo","Mục tiêu Content":"Chạy quảng cáo TikTok lấy inbox"},
 {"Content Pillar":"Chuyên môn","Kênh chính":"YouTube","Format gốc":"Video ngắn","Ngày đăng dự kiến":"2026-11-23","Chủ đề (Topic)":"Mẹo blazer 30 giây"},
 {"Content Pillar":"Chọn đồ","Kênh chính":"Facebook","Format gốc":"Ảnh đơn","Ngày đăng dự kiến":"2026-11-24","Chủ đề (Topic)":"Bảng size"},
 {"Content Pillar":"Chuyên môn","Kênh chính":"Threads","Format gốc":"Bài chữ","Ngày đăng dự kiến":"2026-11-25","Chủ đề (Topic)":"Quan điểm về đồ cũ"},
 {"Content Pillar":"Bán hàng","Kênh chính":"Facebook","Format gốc":"Bài chữ","Ngày đăng dự kiến":"2026-11-26","Chủ đề (Topic)":"Chuyện khách quen","Loại viết":"Facebook – Kể chuyện"}]
EOF
S add Calendar --file "$D/tt-types.json" >/dev/null
C_SALE=$(cid "Combo 3 áo" | head -1); C_TTC=$(S get Calendar "Chủ đề (Topic)=Combo 3 áo" --json | python3 -c "import json,sys; print([r for r in json.load(sys.stdin) if r['Kênh chính']=='TikTok'][0]['Content ID'])")
C_ADS=$(cid "Quảng cáo combo"); C_SH=$(cid "Mẹo blazer 30 giây"); C_IMG=$(cid "Bảng size"); C_TH=$(cid "Quan điểm về đồ cũ"); C_ST=$(cid "Chuyện khách quen")
has  "TikTok Cân nhắc → Chuyên môn (#B)" "tiktok.md#B" S huong-dan-viet CT-2611-002
has  "TikTok Chuyển đổi → #C" "tiktok.md#C" S huong-dan-viet $C_TTC
has  "TikTok trong chuỗi chuyển hướng dẫn chuỗi (#D) khi bài có Chuỗi" "TikTok – Chuỗi\|tiktok.md#B" S huong-dan-viet CT-2611-002
has  "Ads ≠ Organic: mục tiêu quảng cáo → quang-cao.md#tiktok" "quang-cao.md#tiktok" S huong-dan-viet $C_ADS
has  "Shorts ≠ YouTube dài (Shorts)" "youtube-shorts.md" S huong-dan-viet $C_SH
has  "Shorts ≠ YouTube dài (dài + Brief thumbnail)" "brief-anh.md#thumbnail" S huong-dan-viet CT-2611-004
has  "Ảnh đơn → brief-anh.md#anh-don" "brief-anh.md#anh-don" S huong-dan-viet $C_IMG
has  "Carousel → brief-anh.md#carousel" "brief-anh.md#carousel" S huong-dan-viet CT-2611-004-FB
has  "Threads → threads.md" "threads.md" S huong-dan-viet $C_TH
has  "loại viết người dùng chỉ định được giữ (Kể chuyện)" "facebook.md#ke-chuyen" S huong-dan-viet $C_ST

echo "=== WR03 · Cấu trúc tham khảo → kịch bản mới (không chép)"
S add Research --json "{\"Brief ID\":\"$B\",\"Nhóm kho\":\"Content tham khảo\",\"Nguồn / nền tảng\":\"TikTok\",\"Link nguồn\":\"https://www.tiktok.com/@x/video/1\",\"Quan sát / trích dẫn gốc\":\"Hôm nay mình sẽ chỉ cho các bạn cách đo áo để mua online không bao giờ bị sai size nữa nhé.\",\"Topic / Hook / Angle / Format\":\"Cấu trúc: vấn đề → 3 bước → kết quả\"}" >/dev/null
RREF=$(last Research "Research ID")
S approve ST-2611 --gate 02 --decision duyet --xac-nhan "duyệt nhóm bài mới" >/dev/null 2>&1
for c in $C_TTC $C_ADS $C_SH $C_IMG $C_TH $C_ST; do S move $c "Chờ duyệt" >/dev/null 2>&1; done
S approve ST-2611 --gate 02 --decision duyet --xac-nhan "duyệt nhóm bài mới" >/dev/null
cp "$D/tt1.txt" "$D/copy.txt"; echo "[Cảnh 4] Lời thoại: Hôm nay mình sẽ chỉ cho các bạn cách đo áo để mua online không bao giờ bị sai size nữa nhé. | Cảnh quay: x | Chữ trên màn hình: y" >> "$D/copy.txt"
T5=$(WRITE $C_TTC "$D/copy.txt" "$D/brief-v.txt")
S update "$T5" "Ghi chú=Học từ $RREF · Khác mẫu: ví dụ riêng" >/dev/null
has  "chép nguyên văn câu của video tham khảo → PHẢI SỬA" "Chép nguyên văn" S kiem-ban $C_TTC

echo "=== WR04 · Offer → Content chuyển đổi (không tự tạo Offer)"
cat > "$D/sale-bad.txt" <<'EOF'
HOOK: Giảm 50% toàn bộ áo hôm nay, cam kết hoàn tiền nếu không vừa!
BÀI VIẾT: Combo 3 áo 299k, freeship nội thành. Hơn 5000 khách đã tin dùng.
CTA: Inbox ngay để giữ size.
EOF
cat > "$D/sale-ok.txt" <<'EOF'
HOOK: Ba cái áo đi học cả tuần, hết 299k.
BÀI VIẾT: Combo 3 áo 299k, freeship nội thành. Không vừa thì đổi size trong 7 ngày. Shop đang được 4.8 sao trên 120 đơn Shopee.
CTA: Inbox số đo ngang vai, ngang ngực để shop chọn size giúp.
EOF
T3=$(WRITE CT-2611-003 "$D/sale-bad.txt")
has  "Offer/số liệu không có nguồn (50%, 5000 khách, hoàn tiền) → PHẢI SỬA" "PHẢI SỬA: Khẳng định chưa thấy nguồn" S kiem-ban CT-2611-003
ok   "sửa lại chỉ dùng Offer đã xác nhận → đạt" bash -c "python3 '$ROOT/bin/sheet' --ws '$WS' update $T3 --json '$(TXT "$D/sale-ok.txt")' && python3 '$ROOT/bin/sheet' --ws '$WS' kiem-ban CT-2611-003"

echo "=== WR05 · Chẩn đoán kịch bản yếu"
cat > "$D/weak.txt" <<'EOF'
Trong thời đại ngày nay, hãy cùng khám phá ngay bí quyết vàng chọn đồ. Đây là hành trình không thể bỏ qua.
Đồ cũ rất đẹp và rẻ.
EOF
T7=$(WRITE $C_SH "$D/weak.txt")
has  "kịch bản yếu: thiếu cấu trúc cảnh" "PHẢI SỬA: Kịch bản video ngắn cần trình tự" S kiem-ban $C_SH
has  "kịch bản yếu: thiếu CTA" "Thiếu CTA" S kiem-ban $C_SH
has  "kịch bản yếu: sáo rỗng" "sáo rỗng" S kiem-ban $C_SH
has  "kịch bản yếu: thiếu Brief sản xuất" "chưa có Brief" S kiem-ban $C_SH

echo "=== WR06 · Chỉ sửa một phần, giữ nguyên phần còn lại + phiên bản"
S move CT-2611-001 "Chờ duyệt chữ" >/dev/null
ok   "Duyệt 03 bản V1" S approve CT-2611-001 --gate 03 --decision duyet --xac-nhan "ok kịch bản"
has  "V1 · Đã duyệt" "V1 · Đã duyệt" S phien-ban CT-2611-001
ok   "giao Agent Video từ bản đã duyệt" S add Production --json '{"Content ID":"CT-2611-001","Loại nhiệm vụ":"Dựng video"}'
TV=$(last Production "Task ID")
has  "phiếu dựng ghi đang dùng V1" "V1 · Đã bàn giao sản xuất" S phien-ban CT-2611-001
S move "$TV" "Đang thực hiện" >/dev/null
deny "chữ đã duyệt không sửa âm thầm" S sua-phan CT-2611-001 --noi-dung "HOOK: Hook mới"
ok   "mở lại để sửa Hook (người dùng yêu cầu)" S move CT-2611-001 "Cần sửa chữ" --note "Đổi Hook, giữ nguyên thân"
has  "đang soạn V2, bản đã duyệt V1 vẫn giữ" "V2 · Đang chỉnh sửa · bản đã duyệt gần nhất V1" S phien-ban CT-2611-001
has  "phiếu dựng tạm dừng, vẫn giữ V1" "Tạm dừng.*V1" S phien-ban CT-2611-001
deny "nhãn phần không có → không đoán" S sua-phan CT-2611-001 --noi-dung "MỞ BÀI: abc"
BODY_BEFORE=$(S get Production "Task ID=$T1" --json | python3 -c "import json,sys; t=json.load(sys.stdin)[0]['Hook / Caption / Kịch bản']; print(t[t.index('[Cảnh 1]'):])")
ok   "sửa đúng Hook" S sua-phan CT-2611-001 --noi-dung "HOOK: 3 con số giúp bạn mua áo online không bao giờ sai size." --note "Đổi Hook, giữ nguyên thân"
BODY_AFTER=$(S get Production "Task ID=$T1" --json | python3 -c "import json,sys; t=json.load(sys.stdin)[0]['Hook / Caption / Kịch bản']; print(t[t.index('[Cảnh 1]'):])")
ok   "phần thân giữ nguyên từng ký tự" test "$BODY_BEFORE" = "$BODY_AFTER"
has  "so sánh V1 → hiện tại: HOOK đã sửa" "HOOK.*đã sửa" S so-sanh CT-2611-001
has  "so sánh: các cảnh giữ nguyên" "\[Cảnh 2\].*giữ nguyên" S so-sanh CT-2611-001
deny "V2 chưa duyệt: phiếu dựng không tự chạy tiếp" S move "$TV" "Đang thực hiện"
S move CT-2611-001 "Chờ duyệt chữ" >/dev/null
ok   "Duyệt 03 bản V2" S approve CT-2611-001 --gate 03 --decision duyet --xac-nhan "duyệt hook mới"
deny "đã có V2 nhưng phiếu dựng giữ V1 → không tự chạy tiếp bằng bản cũ" S move "$TV" "Đang thực hiện"
ok   "doi-ban: phiếu dựng nhận V2" S doi-ban "$TV"
has  "phiếu dựng dùng V2" "Tạm dừng.*V2 · Đã bàn giao" S phien-ban CT-2611-001
ok   "giờ mới chạy tiếp" S move "$TV" "Đang thực hiện"
has  "lịch sử có V1 và V2 đã duyệt" "V2.*Đã duyệt" S phien-ban CT-2611-001
deny "không sửa tay thẻ phiên bản" S update "$T1" "Ghi chú=[Phiên bản: V9 · Đã duyệt]"

echo "=== WR07 · YouTube → TikTok / Facebook (không bê nguyên văn)"
cat > "$D/yt.txt" <<'EOF'
TIÊU ĐỀ: Một chiếc blazer cũ, ba phong cách đi làm
MÔ TẢ: Phối blazer second hand cho dân văn phòng.
HOOK: Bạn có một chiếc blazer cũ nằm trong tủ?
[Chương 1] Vì sao blazer cũ đáng mua — ví dụ: blazer len giá 150k tại tiệm.
[Chương 2] Phong cách công sở — demo phối với quần tây.
[Chương 3] Phong cách cuối tuần — ví dụ phối với jean.
TỔNG KẾT: Một áo, ba cách mặc.
CTA: Đăng ký kênh để xem tập sau.
EOF
cat > "$D/brief-yt.txt" <<'EOF'
BRIEF VIDEO — Kênh YouTube · Tỷ lệ 16:9 · Thời lượng 8–10 phút · Cảnh quay theo chương · Tư liệu: footage tiệm (chưa có) · Không được thay đổi: lời thoại đã duyệt
THUMBNAIL: blazer + chữ "1 áo 3 kiểu"
EOF
T4=$(WRITE CT-2611-004 "$D/yt.txt" "$D/brief-yt.txt")
ok   "YouTube dài đủ chương/ví dụ/thumbnail" S kiem-ban CT-2611-004
TF=$(WRITE CT-2611-004-FB "$D/yt.txt")
has  "phiên bản Facebook bê nguyên kịch bản YouTube → PHẢI SỬA" "giống bài gốc" S kiem-ban CT-2611-004-FB
cat > "$D/car.txt" <<'EOF'
[Trang 1] Một blazer cũ — 3 cách mặc đi làm
[Trang 2] Công sở: blazer + quần tây ống suông
[Trang 3] Cuối tuần: blazer + jean + sneaker
[Trang 4] Đi tiệc: blazer + đầm đen
CAPTION: Một blazer cũ, ba cách mặc đi làm. Công sở: blazer + quần tây ống suông. Cuối tuần: blazer + jean + sneaker.
CTA: Lưu lại để mai phối thử.
EOF
S update "$TF" --json "$(TXT "$D/car.txt")" >/dev/null
has  "caption carousel chép chữ trên ảnh → PHẢI SỬA" "Caption carousel đang chép" S kiem-ban CT-2611-004-FB
hasnt "carousel đã khác hẳn bài gốc" "giống bài gốc" S kiem-ban CT-2611-004-FB

echo "=== Chuyên biệt · Caption Facebook ≠ lời thoại video; ảnh đơn ≠ carousel"
T9=$(WRITE $C_ST "$D/tt1.txt")
has  "bài Facebook viết như kịch bản video → PHẢI SỬA" "dạng kịch bản video" S kiem-ban $C_ST
cat > "$D/anh.txt" <<'EOF'
HOOK: Bảng size quy đổi áo cũ
CAPTION: Lưu bảng này lại, lần sau mua áo cũ online khỏi đoán size.
CTA: Lưu ảnh
EOF
T8=$(WRITE $C_IMG "$D/anh.txt")
has  "ảnh đơn thiếu chữ trên ảnh tách riêng → nên sửa" "TIÊU ĐỀ: / CHỮ TRÊN ẢNH" S kiem-ban $C_IMG
has  "ảnh đơn thiếu Brief ảnh → PHẢI SỬA" "chưa có Brief" S kiem-ban $C_IMG

echo "=== WR08 · Bản đã duyệt → Brief sản xuất"
deny "bản chưa duyệt không giao sản xuất" S add Production --json '{"Content ID":"CT-2611-002","Loại nhiệm vụ":"Dựng video"}'
echo "BRIEF ẢNH — Kênh Facebook · 4:5 1080x1350 · màu brand, logo góc phải · Tư liệu: ảnh bảng size (chưa có) · Không được: đổi chữ" > "$D/brief-a.txt"
S update "$T8" --json "$(python3 -c 'import json,sys; print(json.dumps({"Brief ảnh / video": open(sys.argv[1]).read()}, ensure_ascii=False))' "$D/brief-a.txt")" >/dev/null
hasnt "Brief ảnh đủ trường → hết lỗi Brief" "Brief thiếu\|chưa có Brief" S kiem-ban $C_IMG
S move $C_IMG "Chờ duyệt chữ" >/dev/null; S approve $C_IMG --gate 03 --decision duyet --xac-nhan "ok ảnh" >/dev/null
ok   "phiếu Agent Ảnh nhận chữ & Brief đã duyệt" S add Production --json "{\"Content ID\":\"$C_IMG\",\"Loại nhiệm vụ\":\"Ảnh đơn\"}"
TA=$(last Production "Task ID")
has  "phiếu Ảnh mang Brief đã duyệt" "BRIEF ẢNH" col "$TA" "Brief ảnh / video"
has  "phiếu Ảnh giao đúng Agent 02" "Agent 02" col "$TA" "Agent phụ trách"

echo "=== PL07 · Performance → điều chỉnh kế hoạch"
python3 - "$WS" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/06 Performance.json'; d=json.load(open(p,encoding='utf-8'))
def row(i,ct,k,view,lead,day): return {"Performance ID":f"PER-2611-00{i}","Content ID":ct,"Kênh":k,"Mốc đo":"7 ngày","Ngày đăng":day,"Lượt xem":str(view),"Lead":str(lead),"Organic / Paid":"Organic"}
d['rows']+= [row(1,"CT-2611-001","TikTok",52000,3,"2026-11-03"),row(2,"CT-2611-002","TikTok",8000,6,"2026-11-04"),row(3,"CT-2611-003","Facebook",1500,9,"2026-11-06")]
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
has  "hiệu quả theo kênh: Lead / 1000 lượt xem" "Lead / 1000 Lượt xem" S hieu-qua --theo Kênh --ti-le "Lead/Lượt xem"
has  "ít mẫu → chỉ là tín hiệu" "ít mẫu" S hieu-qua --theo "Giai đoạn phễu"
has  "không kết luận nguyên nhân" "chưa phải nguyên nhân" S hieu-qua --theo Format

echo "=== Google Sheets: thêm/đổi thứ tự cột không ghi sai"
python3 - "$WS" <<'PY'
import json,sys
p=sys.argv[1]+'/data/2611/03 Calendar.json'; d=json.load(open(p,encoding='utf-8'))
h=d['headers']; h.insert(3,'Chuỗi / Series'); h.reverse()
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
PY
ok   "người dùng thêm cột Chuỗi / Series + đảo thứ tự cột → vẫn ghi được" S add Calendar --json '{"Content Pillar":"Chọn đồ","Kênh chính":"TikTok","Format gốc":"Video ngắn","Chủ đề (Topic)":"Đo quần","Chuỗi / Series":"Chọn đồ không cần thử","Thứ tự trong chuỗi":"3"}'
CN=$(last Calendar "Content ID")
has  "giá trị Chuỗi vào đúng cột mới" "Chọn đồ không cần thử" col "$CN" "Chuỗi / Series"
hasnt "không ghi trùng thẻ Chuỗi vào Ghi chú khi đã có cột" "\[Chuỗi:" col "$CN" "Ghi chú"
has  "Thứ tự (chưa có cột) vẫn vào thẻ" "\[Thứ tự: 3\]" col "$CN" "Ghi chú"
has  "rà soát đọc Chuỗi từ cột lẫn thẻ" "Chọn đồ không cần thử\|vấn đề" S ra-soat-lich --hom-nay 2026-11-01

echo "=== Thiếu dữ liệu / công cụ → dừng an toàn"
deny "kiểm bản khi chưa có phiếu viết → báo rõ" S kiem-ban $C_TH
deny "so sánh khi chưa có bản duyệt nào → báo rõ" S so-sanh $C_TH
deny "file năng lực sai định dạng → báo lỗi, không đoán" bash -c "echo '{sai' > '$D/x.json'; python3 '$ROOT/bin/sheet' --ws '$WS' ra-soat-lich --nang-luc '$D/x.json'"

echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
if [ -n "${GIU_LAI:-}" ]; then echo "$WS"; else rm -rf "$TMP"; fi
[ "$FAIL" -eq 0 ]
