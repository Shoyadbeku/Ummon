#!/usr/bin/env bash
# chunks -> H.264 1080p30 + AAC. Resumable per chunk. Usage: ./finish.sh <chunkDir> <out.mp4> ; ENC_ONLY=1 just encodes what is ready
set -euo pipefail; cd "$(dirname "$0")"; E="$1/enc"; mkdir -p "$E"
one(){ o="$2/$(basename "$1")"; [ -f "$o" ] && [ "$o" -nt "$1" ] && return 0; ffmpeg -v error -y -i "$1" -an -c:v libx264 -preset fast -crf 25 -maxrate 2500k -bufsize 5M -profile:v high -pix_fmt yuv420p -g 60 -video_track_timescale 15360 "$o.tmp.mp4" && mv "$o.tmp.mp4" "$o"; }; export -f one
ls "$1"/c??.mp4 | xargs -P "${P:-2}" -I{} bash -c 'one "$1" "$2"' _ {} "$E"
[ -n "${ENC_ONLY:-}" ] && exit 0
ls "$E"/c??.mp4 | sed "s/.*/file '&'/" > "$E/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$E/list.txt" -i public/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "$2"
