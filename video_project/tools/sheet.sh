#!/usr/bin/env bash
# sheet.sh <dir> <out.jpg> : kadrlarni 6 ustunli kontakt varaqqa joylaydi (kichik)
cd "$1" && ls s_*.jpg | head -${3:-24} > /tmp/list.txt
n=$(wc -l < /tmp/list.txt)
inputs=""; for f in $(cat /tmp/list.txt); do inputs="$inputs -i $f"; done
ffmpeg -y -loglevel error $inputs -filter_complex "$(i=0; for f in $(cat /tmp/list.txt); do echo -n "[$i:v]scale=480:270,drawtext=text='${f:2:5}':x=6:y=6:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6[v$i];"; i=$((i+1)); done)$(for i in $(seq 0 $((n-1))); do echo -n "[v$i]"; done)xstack=inputs=$n:layout=$(for i in $(seq 0 $((n-1))); do echo -n "$(( (i%4)*480 ))_$(( (i/4)*270 ))|"; done | sed 's/|$//')" -frames:v 1 "$2"
