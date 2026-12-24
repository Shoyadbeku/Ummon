#!/bin/bash
# H.264 High 4.1, 1080x1920, 30fps, AAC 192k; ovoz to'g'ridan-to'g'ri mix.wav dan
set -euo pipefail; cd "$(dirname "$0")"
ffmpeg -v error -y -i out/master.mp4 -i public/audio/mix.wav -map 0:v -map 1:a -t 84.433 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -profile:v high -level 4.1 -refs 3 -bf 0 -g 60 -flags +cgop -crf 19 -maxrate 12M -bufsize 20M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 -video_track_timescale 30000 -c:a aac -b:a 192k -ar 48000 -ac 2 -use_editlist 0 -avoid_negative_ts disabled -brand mp42 -movflags +faststart Final_Video.mp4
ffprobe -v error -show_entries stream=codec_name,profile,level,width,height,r_frame_rate,nb_frames,pix_fmt:format=duration,size -of default=nw=1 Final_Video.mp4
