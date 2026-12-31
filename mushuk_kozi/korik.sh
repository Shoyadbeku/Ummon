#!/bin/bash
# Tez ko'rik: bash korik.sh <chiqish papkasi> <kadrlar "0,30,60"> [ustunlar] -> varaq.jpg
set -e; D=$1; F=$2; C=${3:-8}; rm -rf "$D"; mkdir -p "$D"
IFS=, read -ra A <<< "$F"; N=${#A[@]}
for k in 0 1 2; do L=$(for ((i=k;i<N;i+=3)); do echo -n "${A[$i]},"; done); [ -n "$L" ] && HASH="#s${SC:-0.2}" node render.mjs "$D" "${L%,}" 1 0.9 & done; wait
ffmpeg -loglevel error -y -pattern_type glob -i "$D/f*.jpg" -vf "scale=${WD:-240}:-1,tile=${C}x$(( (N+C-1)/C ))" -frames:v 1 "$D/varaq.jpg"
