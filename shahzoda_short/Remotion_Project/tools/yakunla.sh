#!/bin/bash
# bash tools/yakunla.sh out/master.mp4 public/audio/mix.wav Final_Video.mp4 — telefon galereyasiga mos yakuniy fayl
set -e
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -vf "scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p" -r 30 -c:v libx264 -preset medium -crf 21 -maxrate 6M -bufsize 12M \
 -profile:v high -level:v 4.1 -refs 4 -bf 2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 \
 -c:a aac -b:a 192k -ar 48000 -ac 2 -metadata creation_time="$(date -u +%Y-%m-%dT%H:%M:%SZ)" -movflags +faststart -frames:v 2776 -t 92.533 "$3"
