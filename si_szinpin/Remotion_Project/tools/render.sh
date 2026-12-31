#!/bin/bash
# To'liq render: bo'laklab (uzilib qolsa, tayyor bo'laklar qayta ishlanmaydi). bash tools/render.sh
# Subtitrsiz: SUB=0 bash tools/render.sh && M=out/master_subsiz.mp4 bash tools/finalize.sh ../nom.mp4
set -e; cd "$(dirname "$0")/.."; if [ "${SUB:-1}" = 0 ]; then X=_subsiz; Q='{"subs":false}'; else X=; Q='{"subs":true}'; fi; mkdir -p out/seg$X; N=16350; K=1090
[ -f out/bundle/index.html ] || npx remotion bundle src/index.ts --out-dir out/bundle --log=error
for ((a=0;a<N;a+=K)); do b=$((a+K-1)); [ $b -ge $N ] && b=$((N-1)); s=out/seg$X/$(printf %05d $a).mp4
 [ -f $s ] && continue
 npx remotion render out/bundle Doc out/seg$X/tmp.mp4 --frames=$a-$b --codec=h264 --crf=15 --x264-preset=veryfast --concurrency=4 --muted --props="$Q" --color-space=bt709 --log=error && mv out/seg$X/tmp.mp4 $s; echo "$s $(date +%T)"
done
for f in out/seg$X/[0-9]*.mp4; do echo "file 'seg$X/$(basename $f)'"; done > out/list$X.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list$X.txt -c copy out/master$X.mp4; echo TAYYOR
