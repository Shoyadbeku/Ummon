#!/bin/bash
# Tez ko'rik varag'i: bash sheet.sh <papka> <ustunlar> <kadrlar: 0,20,40> [o'lcham s0.3]. 3 ta parallel jarayon
O=$1; C=$2; IFS=, read -ra F <<< "$3"; rm -rf "$O"; mkdir -p "$O"
for p in 0 1 2; do L=$(for i in "${!F[@]}"; do [ $((i % 3)) = $p ] && echo "${F[$i]}"; done | paste -sd,); [ -n "$L" ] && HASH="#${4:-s0.3}" timeout 110 node render.mjs "$O" "$L" 1 0.9 2>&1 | grep -v Driver & done; wait
ffmpeg -v error -y -pattern_type glob -i "$O/*.jpg" -vf "scale=${5:-330}:-1,tile=${C}x$(( (${#F[@]} + C - 1) / C )):padding=4" -frames:v 1 "$O.jpg"
