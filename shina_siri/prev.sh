#!/bin/bash
# Tez ko'rik: bash prev.sh <chiqish papkasi> <kadrlar> [masshtab]; 4 ta parallel jarayon
O=$1; IFS=, read -ra F <<< "$2"; rm -f "$O"/f*.jpg
for k in 0 1 2 3; do L=(); for i in "${!F[@]}"; do [ $((i % 4)) = $k ] && L+=("${F[$i]}"); done
  [ ${#L[@]} -gt 0 ] && HASH="#s${3:-0.2}" node render.mjs "$O" "$(IFS=,; echo "${L[*]}")" 1 0.9 & done; wait
