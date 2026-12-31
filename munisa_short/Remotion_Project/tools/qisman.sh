#!/bin/bash
# Faqat o'zgargan kadrlarni qayta render qilib, master.mp4 ga joylaydi: bash tools/qisman.sh 1105-1210 2075-2155
set -euo pipefail; [ -d out/b ] || npx remotion bundle src/index.ts --out-dir out/b --log=error; P=0; I="-i out/master.mp4"; F=""; C=""; n=0; k=0
for r in "$@"; do a=${r%-*}; b=${r#*-}; npx remotion render out/b Short out/p_$a.mp4 --frames=$a-$b --concurrency=4 --muted --crf 14 --log=error
 k=$((k+1)); I="$I -i out/p_$a.mp4"; F="$F[0]trim=start_frame=$P:end_frame=$a,setpts=PTS-STARTPTS[a$k];[$k]setpts=PTS-STARTPTS[b$k];"; C="$C[a$k][b$k]"; P=$((b+1)); done
F="$F[0]trim=start_frame=$P,setpts=PTS-STARTPTS[z];$C[z]concat=n=$((2*k+1)):v=1[v]"
echo "$F" > out/f.txt; echo "$I" > out/i.txt
ffmpeg -v error -y $I -filter_complex "$F" -map "[v]" -r 30 -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuvj420p out/master2.mp4
