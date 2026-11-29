#!/usr/bin/env bash
# Renderni 1200 kadrlik bo'laklarga bo'lib bajaradi (har biri 3 martagacha qayta uriniladi), so'ng ovoz bilan birlashtiradi.
cd "$(dirname "$0")/.."
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
TOTAL=18886; STEP=1200; mkdir -p out/chunks
i=0
for ((a=0; a<TOTAL; a+=STEP)); do
  b=$((a+STEP-1)); ((b>TOTAL-1)) && b=$((TOTAL-1))
  f=out/chunks/c$(printf %02d $i).mp4
  if [ ! -s $f ]; then
    for try in 1 2 3; do
      npx remotion render /tmp/bundle Main $f --frames=$a-$b --muted --concurrency=4 --browser-executable=$B --log=error --codec=h264 --crf=20 --pixel-format=yuv420p --timeout=120000 >> /tmp/render_chunks.log 2>&1 && break
      rm -f $f; echo "retry chunk $i" >> /tmp/render_chunks.log
    done
  fi
  echo "chunk $i done $a-$b" >> /tmp/render_chunks.log
  i=$((i+1))
done
ls out/chunks/c*.mp4 | sed "s#^#file '$PWD/#; s#\$#'#" > out/chunks/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/chunks/list.txt -i public/audio/final_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/Final_Video.mp4
echo ALLDONE >> /tmp/render_chunks.log
