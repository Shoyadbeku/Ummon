#!/bin/bash
# quick look: sheet.sh <outdir> <frames,comma> [scale] [cols]; 4 parallel processes, then a contact sheet <outdir>.jpg
O=$1; C=${4:-8}; rm -rf "$O"; mkdir -p "$O"; IFS=, read -ra F <<< "$2"
for p in 0 1 2 3; do L=""; for ((i=p;i<${#F[@]};i+=4)); do L="$L,${F[$i]}"; done; [ -n "$L" ] && HASH="#s${3:-0.2}" node render.mjs "$O" "${L:1}" 1 0.9 2>&1 | grep -E "ERR|rror:" & done; wait
N=${#F[@]}; ffmpeg -v error -y -pattern_type glob -i "$O/*.jpg" -vf "scale=${W:-300}:-1,tile=${C}x$(( (N+C-1)/C )):padding=4" -frames:v 1 "$O.jpg"
