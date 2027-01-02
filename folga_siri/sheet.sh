#!/bin/bash
# tez ko'rik: bash sheet.sh <nom> <kadrlar vergul bilan> [ustun]  -> $OUT/<nom>.jpg
O=${OUT:-/tmp/folga_st}; D=$O/$1; rm -rf "$D"; mkdir -p "$D"
IFS=, read -ra F <<< "$2"; H=$(( (${#F[@]} + 1) / 2 ))
 HASH="#s${SC:-0.25}" node render.mjs "$D" "$2" 1 0.9
ffmpeg -v error -y -pattern_type glob -i "$D/*.jpg" -vf "scale=400:-1,tile=${3:-6}x$(( (${#F[@]} + ${3:-6} - 1) / ${3:-6} ))" -frames:v 1 "$O/$1.jpg"
