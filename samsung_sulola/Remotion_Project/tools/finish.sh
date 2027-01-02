#!/bin/bash
# Yakuniy fayllar: bash tools/finish.sh ovoz.wav  (out/seg/*.mp4 tayyor bo'lgach)
set -e; cd "$(dirname "$0")/.."; W=$1; for f in out/seg/??.mp4; do echo "file '$PWD/$f'"; done > out/list.txt
E="-c:v libx264 -preset medium -profile:v high -level 4.1 -pix_fmt yuv420p -crf 25 -maxrate 3M -bufsize 6M -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709"
# Bo'laklar parallel kodlanadi, keyin qayta kodlamasdan ulanadi
mkdir -p out/enc; one(){ i=$(basename $1 .mp4); st=$((10#$i*30)); [ -s out/enc/$i.$2.mp4 ] && return 0; vf="setpts=PTS-STARTPTS"; [ $2 = sub ] && vf="setpts=PTS+$st/TB,ass=data/subs.ass:fontsdir=data/fonts,setpts=PTS-STARTPTS"; ffmpeg -v error -y -threads 2 -i $1 -an -vf "$vf" $E out/enc/$i.$2.tmp.mp4 && mv out/enc/$i.$2.tmp.mp4 out/enc/$i.$2.mp4; }; export -f one; export E
for k in ${K:-sub clean}; do ls out/seg/??.mp4 | xargs -P2 -I{} bash -c "one {} $k"; done
mux(){ for f in out/enc/??.$1.mp4; do echo "file '$PWD/$f'"; done > out/$1.txt; ffmpeg -v error -y -f concat -safe 0 -i out/$1.txt -i $W -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -t 522 -movflags +faststart "$2"; }
mux sub ../deliverables/Final_YouTube_Video_16x9.mp4; mux clean ../deliverables/Final_YouTube_Video_16x9_subtitrsiz.mp4; ls -la ../deliverables/*.mp4
