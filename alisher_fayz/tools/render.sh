#!/bin/bash
# render.sh <chiqish.mp4> <vaqtinchalik papka> : 8 bo'lak, bir vaqtda 2 ta (Chrome xotirasi to'lib qolmasligi uchun). Tayyor bo'lak qayta render qilinmaydi.
cd "$(dirname "$0")/../remotion" || exit 1
OUT=$1; T=$2; N=2439; K=8; mkdir -p "$T"; export T
[ -d "$T/bundle" ] || npx remotion bundle src/index.ts --out-dir="$T/bundle" --log=error || exit 1
part(){ i=$1; a=$2; b=$3; [ -f "$T/p$i.mp4" ] && exit 0
 for try in 1 2; do npx remotion render "$T/bundle" Main "$T/w$i.mp4" --frames=$a-$b --muted --concurrency=2 --codec=h264 --crf=14 --x264-preset=veryfast --browser-executable=/opt/pw-browsers/chromium_headless_shell --log=error > "$T/p$i.log" 2>&1 && mv "$T/w$i.mp4" "$T/p$i.mp4" && exit 0; done; echo "XATO: bo'lak $i"; exit 1; }
export -f part
for i in $(seq 0 $((K-1))); do echo $i $((i*N/K)) $(((i+1)*N/K-1)); done | xargs -P 2 -L 1 bash -c 'part $0 $1 $2' || exit 1
for i in $(seq 0 $((K-1))); do echo "file '$T/p$i.mp4'"; done > "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -c copy "$OUT"
