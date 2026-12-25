#!/bin/bash
# strip.sh papka chiqish.jpg : har lavhaning boshi/o'rtasi/oxiri
T=$(mktemp -d); i=0; for f in $1/*.mp4; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); for q in 0.02 0.5 0.95; do t=$(python3 -c "print(max(0,min($d-0.08,$d*$q)))"); ffmpeg -v error -ss $t -i $f -frames:v 1 -vf "scale=150:266:force_original_aspect_ratio=decrease,pad=152:268:1:1,drawtext=text='$(basename $f .mp4)':fontcolor=yellow:fontsize=17:box=1:boxcolor=black@0.6" $T/$(printf %04d $i).jpg; i=$((i+1)); done; done
ffmpeg -v error -y -framerate 1 -i $T/%04d.jpg -vf tile=12x$(((i+11)/12)) -frames:v 1 $2; rm -r $T
