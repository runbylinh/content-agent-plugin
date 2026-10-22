#!/usr/bin/env bash
# Kiểm thử công cụ đọc video (bin/video). Cần FFmpeg (runtime video-edit hoặc PATH). Chép lời thật chạy khi có bộ chép lời + model.
# Chạy: bash tests/video.sh   (thêm --nhanh để bỏ phần chép lời thật)
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$ROOT/bin/video"
TMP="$(mktemp -d)"
FAST=0; [ "${1:-}" = "--nhanh" ] && FAST=1
FF="$HOME/.video-agent/env/bin/ffmpeg"; [ -x "$FF" ] || FF="$(command -v ffmpeg || true)"
PASS=0; FAIL=0
chk() { local name="$1" cond="$2"; if eval "$cond"; then PASS=$((PASS+1)); echo "PASS  $name"; else FAIL=$((FAIL+1)); echo "FAIL  $name"; fi; }
J() { python3 -c "import json,sys; d=json.load(open('$1')); print(eval(sys.argv[1]))" "$2"; }

if [ -z "$FF" ]; then echo "Không có FFmpeg — bỏ qua kiểm thử video."; exit 0; fi
cd "$TMP"
"$FF" -y -hide_banner -loglevel error -f lavfi -i "color=c=red:s=720x1280:d=3" -f lavfi -i "color=c=blue:s=720x1280:d=3" -f lavfi -i "color=c=green:s=720x1280:d=4" \
  -filter_complex "[0][1][2]concat=n=3:v=1:a=0[v]" -map "[v]" -c:v libx264 -pix_fmt yuv420p khong-am.mp4
"$FF" -y -hide_banner -loglevel error -f lavfi -i "testsrc2=s=1080x1080:d=6" -f lavfi -i "anullsrc=r=44100:cl=mono" -t 6 -c:v libx264 -pix_fmt yuv420p -c:a aac im-lang.mp4
"$FF" -y -hide_banner -loglevel error -f lavfi -i "testsrc2=s=1920x1080:d=20" -f lavfi -i "sine=f=440:d=20" -c:v libx264 -pix_fmt yuv420p -c:a aac dai.mp4
echo "khong phai video" > hong.mp4
if command -v say >/dev/null && say -v '?' | grep -q vi_VN; then
  say -v Linh -o giong.aiff "Bạn có biết vì sao chiếc áo này chỉ một trăm nghìn không? Mình sẽ chỉ cho bạn ba cách chọn đồ cũ mà vẫn đẹp."
  "$FF" -y -hide_banner -loglevel error -f lavfi -i "color=c=red:s=720x1280:d=4" -f lavfi -i "color=c=yellow:s=720x1280:d=6" -i giong.aiff \
    -filter_complex "[0][1]concat=n=2:v=1:a=0[v]" -map "[v]" -map 2:a -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest co-tieng.mp4
fi

python3 "$V" kiem-tra > kt.json 2>&1
chk "kiem-tra thấy FFmpeg" "grep -q ffmpeg kt.json"

python3 "$V" phan-tich khong-am.mp4 im-lang.mp4 hong.mp4 --out out > tom-tat.json 2>/dev/null
chk "nhiều file một lần: trả 3 kết quả" "[ \"\$(J tom-tat.json 'len(d)')\" = 3 ]"
chk "video không có kênh âm thanh → báo rõ" "[ \"\$(J out/khong-am/ket-qua.json 'd[\"loi_thoai\"][\"status\"]')\" = khong_co_am_thanh ]"
chk "không âm thanh: không có lời thoại bịa" "[ \"\$(J out/khong-am/ket-qua.json 'len(d[\"loi_thoai\"][\"segments\"])')\" = 0 ]"
chk "video im lặng → khong_co_tieng" "[ \"\$(J out/im-lang/ket-qua.json 'd[\"loi_thoai\"][\"status\"]')\" = khong_co_tieng ]"
chk "file hỏng → status loi, có lời giải thích" "[ \"\$(J tom-tat.json 'd[2][\"status\"]')\" = loi ]"
chk "đo tỷ lệ 9:16" "[ \"\$(J out/khong-am/ket-qua.json 'd[\"thong_tin\"][\"ty_le\"]')\" = 9:16 ]"
chk "phát hiện 2 lần chuyển cảnh" "[ \"\$(J out/khong-am/ket-qua.json 'd[\"nhip_cat\"][\"so_lan_chuyen_canh\"]')\" = 2 ]"
chk "có khung mở đầu + khung chuyển cảnh" "J out/khong-am/ket-qua.json '[f[\"ly_do\"] for f in d[\"khung_hinh\"]]' | grep -q 'chuyển cảnh'"
chk "khung ảnh tồn tại thật" "[ -f out/khong-am/khung/k_001.jpg ] && [ -f out/khong-am/luoi_01.jpg ]"
chk "có mã tệp để chống trùng" "J out/khong-am/ket-qua.json 'd[\"thong_tin\"][\"ma_tep\"]' | grep -q sha256:"

python3 "$V" phan-tich dai.mp4 --out out --toi-da-phut 0.1 --khong-phien-am > /dev/null 2>&1
chk "video quá dài → chỉ đọc phần đầu, ghi rõ phần chưa đọc" "J out/dai/ket-qua.json 'd[\"chua_doc_duoc\"]' | grep -q 'Đoạn từ'"
chk "video ngang 16:9" "[ \"\$(J out/dai/ket-qua.json 'd[\"thong_tin\"][\"ty_le\"]')\" = 16:9 ]"

VIDEO_AGENT_HOME=/khong-co PATH=/usr/bin:/bin python3 "$V" phan-tich khong-am.mp4 --out out2 > thieu.json 2>/dev/null; RC=$?
chk "máy không có FFmpeg → báo thiếu công cụ, thoát 1" "[ $RC = 1 ] && grep -q khong_co_ffmpeg thieu.json"

"$FF" -y -hide_banner -loglevel error -f lavfi -i "testsrc2=s=1280x720:d=200" -f lavfi -i "sine=f=300:d=200" -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac workshop.mp4
python3 "$V" phan-tich workshop.mp4 --out out --dai --khong-phien-am > /dev/null 2>&1
chk "video dài (--dai): đọc hết, không cắt 10 phút" "[ \"\$(J out/workshop/ket-qua.json 'len(d[\"chua_doc_duoc\"])')\" = 0 ]"
chk "video dài: khung thưa ≈1/phút" "[ \"\$(J out/workshop/ket-qua.json 'len(d[\"khung_hinh\"])')\" -le 5 ]"

if [ "$FAST" = 0 ] && [ -f giong.aiff ]; then
  python3 "$V" phan-tich giong.aiff --out out > /dev/null 2>&1
  chk "ghi âm ý tưởng (chỉ âm thanh) → chép lời, không báo thiếu hình là lỗi" "[ \"\$(J out/giong/ket-qua.json 'd[\"loi_thoai\"][\"status\"]')\" = ok ] && [ \"\$(J out/giong/ket-qua.json 'len(d[\"chua_doc_duoc\"])')\" = 0 ]"
  chk "có file lời thoại có mốc thời gian" "grep -q '^\[00:0' out/giong/loi-thoai.txt"
fi

if [ "$FAST" = 0 ] && [ -f co-tieng.mp4 ]; then
  python3 "$V" phan-tich co-tieng.mp4 --out out > /dev/null 2>&1
  ST=$(J out/co-tieng/ket-qua.json 'd["loi_thoai"]["status"]')
  if [ "$ST" = ok ]; then
    chk "chép lời tiếng Việt có mốc thời gian" "J out/co-tieng/ket-qua.json 'd[\"loi_thoai\"][\"segments\"][0]' | grep -qi 'áo'"
  else
    chk "không chép được lời → ghi rõ lý do ($ST), không bịa" "[ \"\$(J out/co-tieng/ket-qua.json 'len(d[\"loi_thoai\"][\"segments\"])')\" = 0 ]"
  fi
fi
echo; echo "Kết quả: $PASS PASS, $FAIL FAIL"
rm -rf "$TMP"
[ "$FAIL" -eq 0 ]
