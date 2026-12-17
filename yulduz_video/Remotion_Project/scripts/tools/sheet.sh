#!/bin/bash
# contact sheet: sheet.sh <video> <out.jpg> [cols] [rows]
V=$1; O=$2; C=${3:-5}; R=${4:-4}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V"); N=$((C*R))
I=$(python3 -c "print(max(0.5,$D/$N))")
ffmpeg -y -loglevel error -i "$V" -vf "fps=1/$I,scale=384:-2,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${C}x${R}" -frames:v 1 "$O"
