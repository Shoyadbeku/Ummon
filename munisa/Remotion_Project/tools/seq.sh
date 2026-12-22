#!/usr/bin/env bash
# public/clips/*.mp4 -> public/seq/<shotId>/<n>.jpg : lets Remotion load plain images, about 2x faster than seeking in video
cd "$(dirname "$0")/.."; one(){ i=$(basename "$1" .mp4); d=public/seq/$i; [ -f $d/.ok ] && [ $d/.ok -nt "$1" ] && return; rm -rf $d; mkdir -p $d; ffmpeg -v error -threads 1 -i "$1" -q:v 3 -start_number 0 $d/%d.jpg && touch $d/.ok; }; export -f one
ls public/clips/*.mp4 | xargs -P4 -I{} bash -c 'one {}'
