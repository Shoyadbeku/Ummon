#!/bin/bash
# Tez ko'rik: bash prev.sh <papka> <kadrlar: 0,30,60> [ustunlar] [masshtab]  -> <papka>.jpg
# kadrlar 3 ta parallel jarayonga bo'linadi
set -e; O=$1; IFS=, read -ra F <<<"$2"; N=3
for ((k=0;k<N;k++)); do L=""; for ((i=k;i<${#F[@]};i+=N)); do L+="${F[i]},"; done; [ -n "$L" ] && HASH="#s${4:-0.2}" node render.mjs "$O" "${L%,}" 1 0.9 & done; wait
rm -f "$O"/list; for f in "${F[@]}"; do printf "file 'f%04d.jpg'\n" "$f" >> "$O/list"; done
ffmpeg -loglevel error -y -f concat -i "$O/list" -vf "tile=${3:-8}x$(( (${#F[@]} + ${3:-8} - 1) / ${3:-8} ))" -frames:v 1 "$O.jpg"
