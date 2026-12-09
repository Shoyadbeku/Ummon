#!/usr/bin/env bash
# Full pipeline: grade -> depth -> timeline -> score/sfx -> mix -> Remotion render -> delivery encode (<100 MB)
# Usage: ./render.sh <narration.mp3> <images_dir>      (python needs numpy scipy pillow torch transformers)
set -euo pipefail
cd "$(dirname "$0")"
NARR=${1:-public/audio/narration.mp3}
IMGS=${2:-}
PY=${PY:-python3}
WORK=${WORK:-/tmp/ummon-audio}; mkdir -p "$WORK" public/audio out

if [ -n "$IMGS" ]; then
  $PY tools/grade_images.py "$IMGS" public/img            # per-image colour grade
  $PY tools/depth_maps.py public/img public/depth          # 2.5D parallax mattes
fi
[ "$NARR" != public/audio/narration.mp3 ] && cp "$NARR" public/audio/narration.mp3
$PY tools/build_timeline.py                                # edit decisions -> src/data/timeline.json
$PY audio/synth_score.py src/data/timeline.json "$WORK"   # original score + sfx
$PY audio/mix.py src/data/timeline.json public/audio/narration.mp3 "$WORK" public/audio/mix.wav

npx remotion render src/index.ts Documentary out/master.mp4 --concurrency=4

# Delivery: H.264 High, 2-pass, sized for < 100 MB, AAC 48 kHz
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/master.mp4)
VB=$(python3 -c "print(int((94*8*1024*1024/$DUR - 192000)/1000))")   # kbit/s
ffmpeg -y -i out/master.mp4 -c:v libx264 -preset slow -tune film -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*4))k -g 120 -pass 1 -passlogfile out/x264 \
  -profile:v high -pix_fmt yuv420p -an -f mp4 /dev/null
ffmpeg -y -i out/master.mp4 -c:v libx264 -preset slow -tune film -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*4))k \
  -pass 2 -passlogfile out/x264 -profile:v high -pix_fmt yuv420p -g 120 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/surgun-va-mehr-1080p.mp4
ls -la out/surgun-va-mehr-1080p.mp4
