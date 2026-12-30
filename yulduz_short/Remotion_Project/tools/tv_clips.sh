#!/bin/bash
# TV devori uchun 4:3 lavhalar: bash tv_clips.sh <dl>
O=$(dirname "$0")/../public/clips
for a in "x_tv1 37.6" "x_tv2 22"; do set -- $a "$1"; ffmpeg -v error -y -ss $2 -t 3.4 -i "$DL/b-EDwHKOohc.mp4" -an -vf "crop=300:226:4:4,hqdn3d=2:2:4:4,scale=652:492:flags=lanczos,unsharp=5:5:.6,eq=contrast=1.08:saturation=1.12,format=yuv420p" -r 30 -c:v libx264 -crf 14 -preset fast -g 15 $O/$1.mp4; done
