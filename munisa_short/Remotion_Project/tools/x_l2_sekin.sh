#!/bin/bash
# x_l2 kadri manbada atigi 1 s — 1.7x sekinlashtiriladi (cut_clips.py dan keyin bir marta): bash tools/x_l2_sekin.sh
set -e; cd "$(dirname "$0")/../public/clips"
ffmpeg -v error -y -ss 0.13 -t 1.03 -i x_l2.mp4 -vf "setpts=1.7*PTS,minterpolate=fps=30:mi_mode=blend" -r 30 -an -c:v libx264 -crf 16 -pix_fmt yuv420p -g 10 _t.mp4 && mv _t.mp4 x_l2.mp4
