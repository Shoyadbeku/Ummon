#!/bin/bash
# sheet.sh <out.jpg> <frames,comma> [cols] : tez ko'rik varag'i (2 jarayon)
O=$1; IFS=, read -ra F <<< "$2"; C=${3:-7}; D=$(mktemp -d); n=${#F[@]}; h=$(( (n+1)/2 ))
a=$(IFS=,; echo "${F[*]:0:h}"); b=$(IFS=,; echo "${F[*]:h}")
HASH="#s0.3" node render.mjs $D $a 1 0.9 | grep -v "GL Driver\|^done" & [ -n "$b" ] && HASH="#s0.3" node render.mjs $D $b 1 0.9 | grep -v "GL Driver\|^done" & wait
ffmpeg -v error -y -pattern_type glob -i "$D/*.jpg" -vf "scale=${W:-280}:-1,tile=${C}x$(( (n+C-1)/C ))" -frames:v 1 $O; 
