#!/bin/bash
# Tez ko'rik: ./prev.sh CHIQISH.jpg USTUNLAR "0,30,60" "90,120" ... (har guruh alohida jarayon)
o=$1; c=$2; shift 2; d=$(mktemp -d); i=0
for r in "$@"; do (HASH="#s${SCL:-0.25}" timeout 170 node render.mjs $d $r 1 0.9 2>&1 | grep -v Driver | head -5) & done; wait
n=$(ls $d | wc -l); ffmpeg -v error -y -pattern_type glob -i "$d/*.jpg" -vf "scale=${WID:-300}:-1,tile=${c}x$(( (n+c-1)/c ))" -frames:v 1 $o; rm -rf $d
