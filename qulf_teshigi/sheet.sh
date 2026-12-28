#!/bin/bash
# Tez ko'rik: bash sheet.sh <chiqish.jpg> <kadrlar: 0,15,30,...> [masshtab 0.2] ; 4 ta parallel jarayon, bitta kollaj
set -e; OUT=$1; IFS=, read -ra F <<<"$2"; S=${3:-0.2}; D=$(mktemp -d); N=${#F[@]}
for k in 0 1 2 3; do L=(); for ((i=k;i<N;i+=4)); do L+=("${F[i]}"); done; [ ${#L[@]} -gt 0 ] && (HASH="#s$S" node render.mjs $D "$(IFS=,; echo "${L[*]}")" 1 0.9 | grep -v 'GPU stall' || true) & done; wait
i=0; for x in "${F[@]}"; do cp $D/f$(printf %04d $x).jpg $D/s$(printf %03d $i).jpg; i=$((i+1)); done
C=${COLS:-8}; ffmpeg -v error -y -i $D/s%03d.jpg -vf "tile=${C}x$(((N+C-1)/C))" -frames:v 1 "$OUT"; rm -r $D
