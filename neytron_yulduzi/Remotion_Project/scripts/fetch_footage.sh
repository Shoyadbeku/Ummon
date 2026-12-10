#!/usr/bin/env bash
# Re-creates public/footage/*.mp4 from the original Internet Archive films.
# (Raw excerpts are not stored in the repository; only the finished documentary uses them.)
set -euo pipefail
cd "$(dirname "$0")/.."
RAW=.raw_footage; OUT=public/footage
mkdir -p "$RAW" "$OUT"
dl() { [ -s "$RAW/$1.mp4" ] || curl -L --fail -o "$RAW/$1.mp4" "$2"; }
dl orcon        "https://archive.org/download/bf-skinner-project-orcon/BF%20Skinner%20Project%20Orcon.mp4"
dl learning1959 "https://archive.org/download/bf-skinner-learning-and-behavior-1959/BF%20Skinner%20Learning%20and%20Behavior%20-%201959.mp4"
dl btip2        "https://archive.org/download/behaviortheoryinpractice2/behaviortheoryinpractice2.mp4"
# clips.tsv: name, source, start(s), duration(s), crop
while IFS=$'\t' read -r name src ss dur crop; do
  ffmpeg -v error -y -ss "$ss" -t "$dur" -i "$RAW/$src.mp4" -an \
    -vf "$crop,scale=-2:1080:flags=lanczos,hqdn3d=1.5:1.5:3:3,fps=30" \
    -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart "$OUT/$name.mp4" < /dev/null
  echo "cut $name"
done < scripts/clips.tsv
