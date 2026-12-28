#!/bin/bash
# grid.sh <outdir> <frames,comma> [scale] [cols]: quick look, 4 parallel processes, one contact sheet
rm -rf "$1"; bash sheet.sh "$1" "$2" "${3:-0.2}"; IFS=, read -ra F <<< "$2"; I=(); for f in "${F[@]}"; do I+=(-i "$1/f$(printf %04d $f).jpg"); done; N=${#F[@]}; C=${4:-7}; L=""; for ((i=0;i<N;i++)); do L+="[$i:v]scale=300:-1[v$i];"; done; for ((i=0;i<N;i++)); do L+="[v$i]"; done
P=""; for ((i=0;i<N;i++)); do P+="$((i%C*300))_$((i/C*533))|"; done; ffmpeg -v error -y "${I[@]}" -filter_complex "${L}xstack=inputs=$N:layout=${P%|}:fill=black" "$1.jpg"
