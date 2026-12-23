#!/bin/bash
# Bo'laklarga bo'lib render qiladi, telefon galereyasiga mos H.264 (High, level 4.1) + AAC qilib yig'adi.
# Ishlatish: CHROME=/yo'l/chrome bash render.sh
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p out/seg
[ "${1:-}" = yig ] || node tools/render.mjs out/seg
ls out/seg/*.mp4 | sort | sed "s/.*\//file '/;s/$/'/" > out/seg/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/seg/list.txt -i public/mix.wav -map 0:v -map 1:a \
 -c:v libx264 -preset medium -profile:v high -level:v 4.1 -refs 3 -bf 2 -g 60 -crf 19 -maxrate 12M -bufsize 18M -pix_fmt yuv420p -tag:v avc1 \
 -vf "scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -video_track_timescale 30000 \
 -c:a aac -b:a 192k -ar 48000 -ac 2 -t 74.6333 -metadata creation_time="$(date -u +%FT%TZ)" -brand mp42 -movflags +faststart out/Final_Video.mp4
ffprobe -v error -show_entries stream=codec_name,profile,level,width,height,r_frame_rate,duration:format=size,duration -of default=nw=1 out/Final_Video.mp4
