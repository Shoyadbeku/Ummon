#!/bin/bash
# Tez ko'rik: bash sheet.sh <papka> <kadrlar 0,30,60> [masshtab] [ustunlar] -> <papka>.jpg. 4 ta jarayonda chizadi
O=$1; SC=${3:-0.2}; rm -rf "$O"; mkdir -p "$O"; IFS=, read -ra F <<< "$2"
for k in 0 1 2 3; do L=""; for ((i=k;i<${#F[@]};i+=4)); do L+="${F[i]},"; done; [ -n "$L" ] && HASH="#s$SC" node render.mjs "$O" "${L%,}" 1 0.9 & done; wait
montage "$O"/f*.jpg -tile "${4:-8}x" -geometry +4+4 "$O.jpg" 2>/dev/null || ffmpeg -v error -y -pattern_type glob -i "$O/f*.jpg" -vf "tile=${4:-8}x$(( (${#F[@]}+${4:-8}-1)/${4:-8} )):padding=4" -frames:v 1 "$O.jpg"
