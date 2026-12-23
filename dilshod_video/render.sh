#!/bin/bash
# Bo'laklab render (to'xtasa, tayyor bo'laklar saqlanadi) -> out/Final_Video.mp4
set -e; cd "$(dirname "$0")"; mkdir -p out/seg; EX=(); [ -x /opt/pw-browsers/chromium ] && EX=(--browser-executable=/opt/pw-browsers/chromium --chrome-mode=chrome-for-testing)
npx remotion bundle src/index.ts --out-dir=out/b --log=error >/dev/null; : > out/seg/list.txt
for i in 0 1 2 3 4 5 6 7; do a=$((i*280)); f=out/seg/$i.mp4; echo "file '$i.mp4'" >> out/seg/list.txt
 [ -f $f ] || { npx remotion render out/b Main out/seg/tmp.mp4 "${EX[@]}" --muted --timeout=120000 --log=error --frames=$a-$((a+279)) --concurrency=4 --crf=16 --color-space=bt709; mv out/seg/tmp.mp4 $f; }; echo "bo'lak $i tayyor $(date +%T)"; done
ffmpeg -v error -y -f concat -safe 0 -i out/seg/list.txt -i public/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 12M -bufsize 24M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/Final_Video.mp4; echo TAYYOR
