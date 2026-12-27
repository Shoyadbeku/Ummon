#!/bin/bash
# Tez ko'rik: bash sheet.sh PAPKA "0,30,60" [masshtab] -> PAPKA/sheet.jpg (3 parallel jarayon)
O=$1; S=${3:-0.25}; mkdir -p "$O"; rm -f "$O"/f*.jpg "$O"/n*.jpg
IFS=, read -ra F <<< "$2"; P=("" "" "")
for i in "${!F[@]}"; do P[$((i%3))]+="${F[$i]},"; done
for i in 0 1 2; do [ -n "${P[$i]}" ] && HASH="#s$S" node render.mjs "$O" "${P[$i]%,}" 1 0.9 & done; wait
n=0; for f in "$O"/f*.jpg; do cp "$f" "$O/$(printf n%03d.jpg $n)"; n=$((n+1)); done
C=${4:-7}; ffmpeg -v error -y -i "$O/n%03d.jpg" -vf "scale=${5:-280}:-1,tile=${C}x$(( (n+C-1)/C ))" -frames:v 1 "$O/sheet.jpg"
