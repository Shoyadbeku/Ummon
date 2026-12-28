#!/bin/bash
# cut.sh ROOT n id ss t0 t1 speed cx  -> 1080x1920 30fps shot
R=$1;n=$2;id=$3;ss=$4
read D IN <<<$(python3 -c "d=$6-$5+.3;print(round(d,3),round(d*$7+.3,3))")
C="crop=w='floor(ih*9/16/2)*2':h=ih:x='max(0,min(iw-ow,iw*$8-ow/2))':y=0"
[ $id = xCbhvdhUFdc ] && C="crop=iw:844:0:118,$C"
FI=""; [ "$7" != 1 ] && FI="minterpolate=fps=30:mi_mode=blend,"
ffmpeg -nostdin -v error -y -threads 1 -ss $ss -t $IN -i $R/dl/$id.mp4 -an -vf "$C,setpts=PTS/$7,${FI}fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5:5:5:0,setsar=1,format=yuv420p" -t $D -c:v libx264 -preset veryfast -crf 15 -g 10 -bf 0 -movflags +faststart $R/remo/public/s/$n.mp4 || echo FAIL $n
for k in 0.1 0.85; do t=$(python3 -c "print(round(($D-.3)*$k,2))"); ffmpeg -nostdin -v error -y -ss $t -i $R/remo/public/s/$n.mp4 -frames:v 1 -vf "scale=180:320,drawtext=text='$n':fontsize=30:fontcolor=yellow:box=1:boxcolor=black" $R/cs/f_${n}_$k.jpg; done
