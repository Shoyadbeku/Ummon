#!/bin/bash
# bash tools/yakunla.sh <master.mp4> <mix.wav> <chiqish.mp4> [subs.ass shriftlar_papkasi] — YouTube + telefon galereyasiga mos
set -e
V="scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p"; [ -n "$4" ] && V="ass=$4:fontsdir=$5,$V"
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -vf "$V" -r 30 -c:v libx264 -preset ${PRESET:-medium} -crf ${CRF:-20} -maxrate 9M -bufsize 18M \
 -profile:v high -level:v 4.1 -refs 4 -bf 2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 \
 -c:a aac -b:a 192k -ar 48000 -ac 2 -metadata creation_time="$(date -u +%Y-%m-%dT%H:%M:%SZ)" -movflags +faststart -shortest "$3"
