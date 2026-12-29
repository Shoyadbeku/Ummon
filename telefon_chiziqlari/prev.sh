#!/bin/bash
# Tez ko'rik: bash prev.sh <papka> "0,30,60,..." -> 4 ta parallel jarayon, keyin umumiy varaq (papka/sheet.jpg)
D=$1; IFS=, read -ra F <<< "$2"; mkdir -p $D; rm -f $D/f*.jpg; for k in 0 1 2 3; do L=(); for ((i=k;i<${#F[@]};i+=4)); do L+=(${F[i]}); done; [ ${#L[@]} -gt 0 ] && (HASH="#s${SC:-0.2}" node render.mjs $D $(IFS=,; echo "${L[*]}") 1 0.9 2>&1 | grep -v "GPU stall\|GL Driver") & done; wait
ls $D/f*.jpg | sort > $D/l; montage $(cat $D/l) -tile ${COLS:-8}x -geometry ${GW:-250}x+3+3 $D/sheet.jpg 2>/dev/null || ffmpeg -v error -y -pattern_type glob -i "$D/f*.jpg" -vf "scale=${GW:-250}:-1,tile=${COLS:-8}x${ROWS:-6}:padding=4" -frames:v 1 $D/sheet.jpg
