#!/bin/bash
# yakunla.sh <raw.mp4> <mix.wav> <chiqish.mp4>: telefon galereyasi/Reels/Shorts uchun yakuniy fayl (H.264 High 4.1, AAC)
set -euo pipefail
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -profile:v high -level 4.1 -refs 3 -bf 0 -g 60 -flags +cgop \
 -crf 18 -maxrate 12M -bufsize 18M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -use_editlist 0 -avoid_negative_ts disabled -brand mp42 -movflags +faststart "$3"
L=$(ffprobe -v error -select_streams v:0 -show_entries stream=level -of csv=p=0 "$3" | tr -dc 0-9); [ "$L" -le 51 ] || { echo "XATO: level $L"; exit 1; }
