#!/bin/bash
# tez ko'rik: bash prev.sh <chiqish papkasi> <kadrlar: 0,30,60> [masshtab] -> 3 ta parallel jarayon
O=$1; S=${3:-0.25}; IFS=, read -ra F <<< "$2"; P=("" "" "")
for i in "${!F[@]}"; do P[$((i%3))]+="${F[$i]},"; done
for k in 0 1 2; do [ -n "${P[$k]}" ] && HASH="#s$S" node render.mjs "$O" "${P[$k]%,}" 1 0.9 | grep -v "GL Driver" & done; wait
