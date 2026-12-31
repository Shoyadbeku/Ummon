#!/bin/bash
# To'liq render: bo'laklab (uzilib qolsa, tayyor bo'laklar qayta ishlanmaydi). bash tools/render.sh
set -e; cd "$(dirname "$0")/.."; mkdir -p out/seg; N=16350; K=1090
[ -f out/bundle/index.html ] || npx remotion bundle src/index.ts --out-dir out/bundle --log=error
for ((a=0;a<N;a+=K)); do b=$((a+K-1)); [ $b -ge $N ] && b=$((N-1)); s=out/seg/$(printf %05d $a).mp4
 [ -f $s ] && continue
 npx remotion render out/bundle Doc out/seg/tmp.mp4 --frames=$a-$b --codec=h264 --crf=15 --x264-preset=veryfast --concurrency=4 --muted --color-space=bt709 --log=error && mv out/seg/tmp.mp4 $s; echo "$s $(date +%T)"
done
for f in out/seg/[0-9]*.mp4; do echo "file 'seg/$(basename $f)'"; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -c copy out/master.mp4; echo TAYYOR
