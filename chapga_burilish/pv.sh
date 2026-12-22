#!/bin/bash
# quick look: ./pv.sh name "f1,f2,..." [scale] [cols]  -> ../work/pv/name.jpg contact sheet (3 parallel renders)
D=../work/st/$1; rm -rf "$D"; mkdir -p "$D" ../work/pv
IFS=, read -ra F <<< "$2"; for p in 0 1 2; do L=""; for ((i=p;i<${#F[@]};i+=3)); do L+="${F[i]},"; done; [ -n "$L" ] && HASH="#s${3:-0.25}" node render.mjs "$D" "${L%,}" 1 0.9 & done; wait
ffmpeg -v error -y -pattern_type glob -i "$D/*.jpg" -vf "scale=400:-1,tile=${4:-6}x$(( (${#F[@]}+${4:-6}-1)/${4:-6} ))" -frames:v 1 ../work/pv/$1.jpg
