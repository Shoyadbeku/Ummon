#!/bin/bash
# Tez ko'rik: OUT=papka bash sheet.sh <nom> <kadr,kadr,...> [masshtab]  -> $OUT/<nom>.jpg (har safar yangi papkaga yozadi)
D=$(mktemp -d "${OUT:-/tmp}/st_$1.XXXX")
IFS=, read -ra F <<< "$2"; N=${#F[@]}; J=4
for ((j=0;j<J;j++)); do L=""; for ((i=j;i<N;i+=J)); do L+="${F[i]},"; done; [ -n "$L" ] && HASH="#s${3:-0.2}" node render.mjs "$D" "${L%,}" 1 0.9 & done; wait
C=$(( N<6?N:6 )); ffmpeg -loglevel error -y -pattern_type glob -i "$D/*.jpg" -vf "scale=330:-1,tile=${C}x$(( (N+C-1)/C ))" -frames:v 1 "${OUT:-/tmp}/$1.jpg"
