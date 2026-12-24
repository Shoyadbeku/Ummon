#!/bin/bash
# out/seg_*.mp4 + public/mix.m4a -> ../Final_YouTube_Video_16x9.mp4 (qayta siqmasdan, H.264 High 4.0, yuv420p, faststart)
set -e; cd "$(dirname "$0")/.."
n=$(ls out/seg_??.mp4 | wc -l); [ "$n" = 26 ] || { echo "segment $n/26"; exit 1; }
ls out/seg_??.mp4 | sed "s#.*#file '$PWD/&'#" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i public/mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart -metadata title="Xitoy va neft shoki" ../Final_YouTube_Video_16x9.mp4
ffprobe -v error -show_entries stream=codec_name,profile,level,pix_fmt,color_range,width,height,avg_frame_rate,nb_frames,duration,bit_rate -of default=nw=1 ../Final_YouTube_Video_16x9.mp4
