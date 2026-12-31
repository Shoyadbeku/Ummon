#!/bin/bash
# Manbada qisqa bo'lgan kadrlarni sekinlashtiradi (cut_clips.py dan keyin bir marta). bash tools/sekin.sh [id ...]
set -e; cd "$(dirname "$0")/../public/clips"
s(){ [ -z "$SEL" ] || [[ " $SEL " == *" $1 "* ]] || return 0; ffmpeg -v error -y -ss $2 -t $3 -i $1.mp4 -vf "setpts=$4*PTS,minterpolate=fps=30:mi_mode=blend" -r 30 -an -c:v libx264 -crf 16 -pix_fmt yuv420p -g 10 _$1.mp4; mv _$1.mp4 $1.mp4; }
SEL="$*"
s x_l2 0.13 1.03 1.7
s b2 0.07 1.45 1.35
s f1 0.07 1.45 1.6
