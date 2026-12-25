#!/bin/bash
# yakunla.sh <render.mp4> <mix.wav> <chiqish.mp4> : telefon galereyasida ko'rinadigan yakuniy fayl (H.264 High 4.1, 1080x1920)
set -e
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -profile:v high -level:v 4.1 -refs 3 -crf 21 -maxrate 7M -bufsize 14M -r 30 -g 60 \
 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -ac 2 -t 81.3 -movflags +faststart -tag:v avc1 "$3"
P=$(ffprobe -v error -select_streams v:0 -show_entries stream=profile,level,width,height,refs,pix_fmt -of csv=p=0 "$3"); echo "$P"
L=$(ffprobe -v error -select_streams v:0 -show_entries stream=level -of csv=p=0 "$3"); [ "$L" -le 41 ] || { echo "XATO: level $L"; exit 1; }
