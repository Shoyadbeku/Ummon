#!/bin/bash
# quick look: sheet.sh <outdir> <frames,comma> [scale] ; renders in 4 parallel processes
O=$1; mkdir -p $O; IFS=, read -ra F <<< "$2"; for p in 0 1 2 3; do L=""; for ((i=p;i<${#F[@]};i+=4)); do L="$L,${F[$i]}"; done; [ -n "$L" ] && HASH="#s${3:-0.25}" node render.mjs $O "${L:1}" 1 0.9 2>&1 | grep -E "ERR|error" & done; wait
