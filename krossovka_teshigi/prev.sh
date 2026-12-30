#!/bin/bash
# tez ko'rik: bash prev.sh <chiqish papkasi> <kadrlar 0,30,60> [ustunlar]  -> 1/4 o'lcham, bitta jadval rasm (sheet.jpg)
set -e; O=$1; mkdir -p "$O"; HASH="#s${SC:-0.25}" node render.mjs "$O" "$2" 1 0.9
python3 - "$O" "$2" "${3:-6}" <<'PY'
import sys
from PIL import Image
o,s,c=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],int(sys.argv[3]); w,h=333,592
im=Image.new('RGB',(w*min(c,len(s)),h*((len(s)+c-1)//c)))
for i,f in enumerate(s): im.paste(Image.open(f'{o}/f{f:04d}.jpg').resize((w,h)),(i%c*w,i//c*h))
im.save(o+'/sheet.jpg',quality=90)
PY
