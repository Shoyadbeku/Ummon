#!/bin/bash
# tez ko'rik: bash prev.sh <chiqish.jpg> <ustun> <kadrlar> [<kadrlar> ...]  (har guruh alohida jarayon)
o=$1; c=$2; shift 2; d=$(mktemp -d); for r in "$@"; do (HASH="${H:-#s0.3}" timeout 110 node render.mjs $d $r 1 0.9 2>&1 | grep -v Driver | head -8) & done; wait
n=$(ls $d | wc -l); ffmpeg -v error -y -pattern_type glob -i "$d/*.jpg" -vf "scale=${WD:-310}:-1,tile=${c}x$(( (n+c-1)/c ))" -frames:v 1 $o; rm -rf $d
