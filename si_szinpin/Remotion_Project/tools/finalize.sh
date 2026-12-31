#!/bin/bash
# Video + miks -> yakuniy MP4 (H.264 High 4.1, telefon galereyasida ham ochiladi)
set -e; cd "$(dirname "$0")/.."
ffmpeg -nostdin -v error -y -i "${M:-out/master.mp4}" -i public/audio/mix.wav -map 0:v -map 1:a -vf "scale=in_range=tv:out_range=tv,format=yuv420p" -r 30 -c:v libx264 -preset ${P:-medium} ${RC:--crf 18} -maxrate 9M -bufsize 18M -profile:v high -level:v 4.1 -refs 4 -bf 2 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -tag:v avc1 -c:a aac -b:a 192k -ar 48000 -ac 2 -t 545 -metadata creation_time="$(date -u +%Y-%m-%dT%H:%M:%SZ)" -movflags +faststart "${1:-../Final_YouTube_Video_16x9.mp4}"
