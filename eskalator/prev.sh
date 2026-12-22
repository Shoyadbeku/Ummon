#!/bin/bash
# prev.sh <out.png> <frames,comma> [cols]: quick low-res contact sheet
O=$1; F=$2; C=${3:-6}; D=$(mktemp -d); IFS=, read -ra A <<< "$F"; n=${#A[@]}; for p in 0 1 2; do L=""; for ((i=p;i<n;i+=3)); do L+="${L:+,}${A[i]}"; done; [ -n "$L" ] && HASH="${H:-#s0.2}" node render.mjs $D $L 1 0.9 & done; wait
ls $D/f*.jpg | sed "s/^/file '/;s/$/'/" > $D/l; ffmpeg -v error -y -f concat -safe 0 -i $D/l -vf "tile=${C}x$(( (n+C-1)/C )):padding=6" -frames:v 1 $O; rm -r $D
