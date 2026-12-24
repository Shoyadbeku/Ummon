#!/bin/bash
# Tez ko'rik: bash ko_rik.sh <papka> <kadrlar: 0,30,60> [ustunlar]. 4 ta parallel jarayon, bitta jadval rasmga yig'adi.
D=$1; IFS=, read -ra F <<< "$2"; rm -rf "$D"; mkdir -p "$D"
for k in 0 1 2 3; do L=(); for i in "${!F[@]}"; do [ $((i % 4)) = $k ] && L+=("${F[$i]}"); done
  [ ${#L[@]} -gt 0 ] && HASH="${HASH:-#s0.2}" node render.mjs "$D" "$(IFS=,; echo "${L[*]}")" 1 0.9 | grep -v "GL Driver" & done; wait
N=${#F[@]}; C=${3:-8}; ffmpeg -loglevel error -y -pattern_type glob -i "$D/f*.jpg" -vf "scale=${W:-250}:-2,tile=${C}x$(((N + C - 1) / C))" -frames:v 1 -update 1 "$D.jpg"
