#!/bin/bash
# tez ko'rik: ./prev.sh "0,30,60" chiqish.jpg [ustunlar] [masshtab]
set -e; mkdir -p out; D=$(mktemp -d out/st.XXXX); IFS=, read -ra F <<< "$1"; n=${#F[@]}; k=$(( (n+3)/4 ))
for i in 0 1 2 3; do L=$(IFS=,; echo "${F[*]:i*k:k}"); [ -n "$L" ] && HASH="#s${4:-0.25}" node render.mjs $D $L 1 0.9 > $D/log$i 2>&1 & done; wait
grep -h "PAGE\|ERR\|rror" $D/log* | sort | uniq -c | head -8 || true; tail -qn1 $D/log0
i=0; for x in "${F[@]}"; do ln -s $(printf "f%04d.jpg" $x) $D/s$(printf %03d $i).jpg; i=$((i+1)); done
ffmpeg -v error -y -i $D/s%03d.jpg -vf "scale=360:-1,tile=${3:-6}x$(( (n+${3:-6}-1)/${3:-6} ))" -frames:v 1 "$2"; rm -rf $D
