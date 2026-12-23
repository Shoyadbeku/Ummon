#!/bin/bash
# Renders the video, then encodes it so that phones list it in the gallery (H.264 High, level 4.1, 30 fps, AAC stereo).
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p out
npx remotion render src/index.ts Main out/master.mp4 --codec=h264 --crf=14 --x264-preset=veryfast --color-space=bt709 --concurrency=4 --log=warn
ffmpeg -v error -y -i out/master.mp4 -i public/audio/mix.wav -map 0:v -map 1:a -vf "scale=in_range=auto:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -profile:v high -level 4.1 -refs 3 -bf 0 -g 60 -flags +cgop -crf 21 -maxrate 6M -bufsize 12M \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -tag:v avc1 -c:a aac -b:a 192k -ar 48000 -ac 2 -t 66.067 -use_editlist 0 -avoid_negative_ts disabled -video_track_timescale 30000 -brand mp42 -movflags +faststart -metadata creation_time="$(date -u +%FT%TZ)" out/Final_Video.mp4
ffprobe -v error -show_entries stream=codec_name,profile,level,width,height,pix_fmt,r_frame_rate,duration -of compact=nk=0 out/Final_Video.mp4; ls -lh out/Final_Video.mp4
