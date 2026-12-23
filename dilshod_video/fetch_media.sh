#!/bin/bash
# Lavha, musiqa va SFX'larni Mixkit'dan yuklab, 9:16 ga tayyorlaydi (litsenziya fayllarni repoda qayta tarqatishga yo'l qo'ymaydi).
set -e; cd "$(dirname "$0")"; mkdir -p public/v public/sfx raw
g(){ [ -f public/v/$1.mp4 ] && return; curl -sf -o raw/$1.mp4 https://assets.mixkit.co/videos/$1/$1-1080.mp4
case $5 in warm) G="eq=contrast=1.1:saturation=1.05:brightness=-0.02,colorbalance=rs=.05:rm=.06:bm=-.05:bs=-.02";; *) G="eq=contrast=1.12:saturation=.75:brightness=-0.03,colorbalance=rs=-.05:bs=.07:rm=-.02:bm=.03:rh=.03:bh=-.03";; esac
ffmpeg -v error -y -ss $2 -t $(python3 -c "print($3*$6)") -i raw/$1.mp4 -an -vf "setpts=(PTS-STARTPTS)/$6,fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*$4:0,$G,unsharp=5:5:.5" -c:v libx264 -preset veryfast -crf 17 -g 15 -pix_fmt yuv420p public/v/$1.mp4 </dev/null; }
# id boshlanish davomiylik x-kesim rang tezlik
while read -r l; do g $l; done <<'C'
4307 0.5 1.5 0.5 cold 1
1512 2 3 0.35 warm 1.2
43400 1 4 0.5 cold 1
43397 1 3 0.5 cold 1
43407 3 3 0.40 cold 1
44049 1 3 0.40 warm 1
443 2 3 0.72 warm 1
41397 1 4 0.45 warm 1.5
41574 1 3 0.5 cold 1.6
41575 2 3 0.42 cold 1.8
43298 2 4 0.5 cold 1.3
40969 1.5 3 0.35 cold 1
40962 1 3 0.45 cold 1
5246 3 4 0.5 cold 1.2
32809 2 3 0.5 cold 1.2
4113 1 4 0.45 warm 3
50267 1 4 0.5 warm 1.5
44069 3 3 0.7 cold 1.2
4632 1 3 0.55 cold 1
4915 1 3 0.55 warm 1
C
for i in 1492 1490 1143 788 2902 772 790 194 196 2561 498 2358 2354 485 476 1457 784 1489 2182; do curl -sf -o public/sfx/$i.mp3 https://assets.mixkit.co/active_storage/sfx/$i/$i-preview.mp3; done
for i in 184 846; do curl -sf -o public/sfx/$i.mp3 https://assets.mixkit.co/music/$i/$i.mp3; done
