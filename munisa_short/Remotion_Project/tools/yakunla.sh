#!/bin/bash
# bash tools/yakunla.sh out/master.mp4 public/audio/mix.wav ../Final_Video.mp4 — telefon galereyasi va Reels/Shorts uchun
set -euo pipefail
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -vf "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" -r 30 -c:v libx264 -preset medium -crf 19 -maxrate 8M -bufsize 12M \
 -profile:v high -level:v 4.1 -refs 3 -bf 0 -flags +cgop -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 -video_track_timescale 30000 \
 -c:a aac -b:a 192k -ar 48000 -ac 2 -use_editlist 0 -brand mp42 -movflags +faststart -t 102.4 "$3"
L=$(ffprobe -v error -select_streams v:0 -show_entries stream=level -of csv=p=0 "$3" | tr -dc 0-9); Z=$(stat -c %s "$3")
[ "$L" -le 51 ] && [ "$Z" -lt 100000000 ] && echo "OK level=$L hajm=$Z" || { echo "XATO level=$L hajm=$Z"; exit 1; }
