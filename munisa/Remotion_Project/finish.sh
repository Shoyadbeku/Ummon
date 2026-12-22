#!/usr/bin/env bash
# chunks -> film grain -> H.264 1080p30 + AAC. Usage: ./finish.sh <chunkDir> <out.mp4>
set -euo pipefail; cd "$(dirname "$0")"
ls "$1"/c??.mp4 | sed "s/.*/file '&'/" > "$1/list.txt"
ffmpeg -v error -stats -y -f concat -safe 0 -i "$1/list.txt" -i public/audio/mix.wav -map 0:v -map 1:a -vf "noise=c0s=5:c0f=t+u" \
 -c:v libx264 -preset medium -crf 23 -maxrate 6M -bufsize 12M -profile:v high -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -movflags +faststart -shortest "$2"
