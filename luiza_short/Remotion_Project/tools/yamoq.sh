#!/bin/bash
# Qayta render qilingan bo'laklarni (out/p_BOSH-OXIR.mp4) masterga kadr aniqligida ulaydi -> out/master2.mp4
set -e; I="-i out/master.mp4"; F="";C="";k=0;pos=0;n=0;N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 out/master.mp4 | tr -d ,)
for p in $(ls out/p_*.mp4 | sed 's/.*p_//' | sort -n); do r=${p%.mp4}; a=${r%-*}; b=${r#*-}; k=$((k+1)); I="$I -i out/p_$p"
[ $a -gt $pos ] && { F="$F[0:v]trim=start_frame=$pos:end_frame=$a,setpts=PTS-STARTPTS[m$k];"; C="$C[m$k]"; n=$((n+1)); }
F="$F[$k:v]setpts=PTS-STARTPTS[q$k];"; C="$C[q$k]"; n=$((n+1)); pos=$((b+1)); done
[ $pos -lt $N ] && { F="$F[0:v]trim=start_frame=$pos,setpts=PTS-STARTPTS[mz];"; C="$C[mz]"; n=$((n+1)); }
ffmpeg -v error -y $I -filter_complex "$F${C}concat=n=$n:v=1[o]" -map "[o]" -r 30 -c:v libx264 -preset ultrafast -crf 10 out/master2.mp4
