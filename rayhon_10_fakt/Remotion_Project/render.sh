#!/usr/bin/env bash
# Without subtitles: OUT=out_ns COMP=RayhonSubtitrsiz NAME=Final_YouTube_Video_16x9_subtitrsiz bash render.sh
# Renders 10 independent segments (2 workers, resumable), joins them, adds the mastered sound. Output: H.264 High@4.1, yuv420p, faststart.
cd "$(dirname "$0")"; OUT=${OUT:-out}; COMP=${COMP:-Rayhon}; NAME=${NAME:-Final_YouTube_Video_16x9}; export OUT COMP; mkdir -p $OUT; export EX=${CHROME:-/opt/pw-browsers/chromium}; N=13391; K=1340
[ -f $OUT/bundle/index.html ] || npx remotion bundle src/index.ts --out-dir $OUT/bundle >/dev/null
seg(){ [ -f $OUT/s$1.mp4 ] && return; for try in 1 2 3; do npx remotion render $OUT/bundle $COMP $OUT/tmp$1.mp4 --frames=$2-$3 --muted --concurrency=2 --codec=h264 --crf=15 --x264-preset=veryfast --jpeg-quality=92 --offthreadvideo-cache-size-in-bytes=700000000 --browser-executable=$EX --log=error && mv $OUT/tmp$1.mp4 $OUT/s$1.mp4 && echo "seg $1 ok $(date +%T)" && return; done; echo "seg $1 FAILED"; }
export -f seg
for i in $(seq 0 9); do a=$((i*K)); b=$((a+K-1)); [ $b -ge $N ] && b=$((N-1)); echo "$i $a $b"; done | xargs -P 2 -L 1 bash -c 'seg $0 $1 $2'
for i in $(seq 0 9); do [ -f $OUT/s$i.mp4 ] || { echo "missing segment $i" >&2; exit 1; }; echo "file 's$i.mp4'"; done > $OUT/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $OUT/list.txt -i public/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v high -level:v 4.1 -pix_fmt yuv420p -r 30 -refs 3 -bf 2 -g 60 -crf 19 -maxrate 12M -bufsize 20M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -t 446.352 -movflags +faststart $OUT/$NAME.mp4 && echo FINAL
