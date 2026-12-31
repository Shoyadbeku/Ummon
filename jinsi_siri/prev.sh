#!/bin/bash
# Tez ko'rik: bash prev.sh <natija.jpg> <kadrlar: 0,30,60,...> [masshtab] [ustunlar]  - kadrlarni 3 jarayonga bo'lib chizadi va bitta rasmga yig'adi
OUT=$1; IFS=, read -ra F <<< "$2"; SC=${3:-0.2}; COL=${4:-6}; D=$(mktemp -d)
for w in 0 1 2; do L=$(for i in "${!F[@]}"; do [ $((i % 3)) = $w ] && echo -n "${F[$i]},"; done); [ -n "$L" ] && HASH="#s$SC" node render.mjs $D "${L%,}" 1 0.9 2>&1 | grep -E "ERR|error" & done; wait
I=(); for x in "${F[@]}"; do I+=("$D/f$(printf %04d $x).jpg"); done
python3 - "$OUT" $COL "${I[@]}" <<'P'
import sys
from PIL import Image, ImageDraw
o,c,fs=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; im=[Image.open(f) for f in fs]; w,h=im[0].size; W=330; H=W*h//w; r=-(-len(im)//c); s=Image.new('RGB',(c*W,r*H))
for i,(m,f) in enumerate(zip(im,fs)): m=m.resize((W,H)); ImageDraw.Draw(m).text((6,6),f[-8:-4],fill='white',stroke_width=2,stroke_fill='black'); s.paste(m,(i%c*W,i//c*H))
s.save(o,quality=88)
P
rm -r "$D"
