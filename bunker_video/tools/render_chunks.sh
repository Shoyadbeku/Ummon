#!/bin/bash
# Memory-safe render: video in chunks (muted) + audio-only pass, then lossless concat/mux.
set -e
cd "$(dirname "$0")/.."
mkdir -p out/chunks
T=$(node -e "console.log(Math.ceil(594.27*30))")
C=4500
for ((s=0; s<T; s+=C)); do
  e=$((s+C-1)); [ $e -ge $T ] && e=$((T-1))
  f=out/chunks/v_$(printf %05d $s).mp4
  [ -s "$f" ] && continue
  npx remotion render src/index.ts Documentary "$f" --frames=$s-$e --muted --concurrency=3 --crf=17 \
     --offthreadvideo-cache-size-in-bytes=800000000 --log=error
  echo "chunk $s-$e done"
done
[ -s out/chunks/audio.wav ] || npx remotion render src/index.ts Documentary out/chunks/audio.wav --codec=wav --log=error
ls out/chunks/v_*.mp4 | sed "s/^/file '..\//;s/$/'/" | sed "s#'../out/chunks/#'#" > out/chunks/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/chunks/list.txt -i out/chunks/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest out/master.mp4
echo ALLDONE
