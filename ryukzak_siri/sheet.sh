#!/bin/bash
# quick look: sheet.sh <outdir> <frames,comma> [scale] [cols]; renders in 4 parallel processes and tiles the frames into <outdir>/sheet.jpg
O=$1; mkdir -p $O; rm -f $O/f*.jpg; IFS=, read -ra F <<< "$2"; for p in 0 1 2 3; do L=""; for ((i=p;i<${#F[@]};i+=4)); do L="$L,${F[$i]}"; done; [ -n "$L" ] && HASH="#s${3:-0.2}" node render.mjs $O "${L:1}" 1 0.9 2>&1 | grep -E "ERR|rror|PAGE" | grep -v "GPU stall" & done; wait
ffmpeg -loglevel error -y -pattern_type glob -i "$O/f*.jpg" -vf "scale=300:-1,tile=${4:-6}x$(( (${#F[@]} + ${4:-6} - 1) / ${4:-6} ))" -frames:v 1 $O/sheet.jpg
