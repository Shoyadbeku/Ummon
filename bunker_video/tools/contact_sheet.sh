#!/bin/bash
# contact sheet: $1 id, $2 interval sec
f=dl/$1.mp4; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); iv=${2:-5}
n=$(python3 -c "import math;print(math.ceil($d/$iv))"); cols=6; rows=$(( (n+cols-1)/cols ))
ffmpeg -v error -y -i "$f" -vf "fps=1/$iv:round=down,scale=320:-2,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf,setpts=N/FRAME_RATE/TB" -vf "fps=1/$iv,scale=320:-2,drawtext=text='%{eif\:t\:d}s':x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${cols}x${rows}" -frames:v 1 sheets/$1.jpg
