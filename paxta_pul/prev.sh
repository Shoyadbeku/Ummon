#!/bin/bash
# Tez ko'rik: bash prev.sh <papka> <kadrlar 0,30,...> [masshtab] -> uch jarayon parallel
D=$1; IFS=, read -ra F <<< "$2"; Z=${3:-0.15}
for p in 0 1 2; do L=""; for i in "${!F[@]}"; do [ $((i%3)) = $p ] && L="$L,${F[$i]}"; done; [ -n "$L" ] && HASH="#s$Z" node render.mjs $D ${L#,} 1 0.9 & done; wait
