#!/bin/bash
# xom videolar (RAW) -> aniq uzunlikdagi 1920x1080 30fps ovozsiz kliplar
RAW=${1:?raw papka}; CM=${2:?commons papka}; cd "$(dirname "$0")/.."
python3 - "$RAW" "$CM" <<'P' | xargs -P4 -d'\n' -I{} bash -c '{}'
import json,sys,os
R,CM=sys.argv[1:]
for s in json.load(open('src/shots.json'))['shots']:
    if s['kind']!='clip': continue
    p=s['p'];d=(s['e']-s['s'])/30+.6;x,y,w,h=p.get('crop',[0,0,1,1]);src=f"{CM}/strike.webm" if s['name'][0]=='@' else f"{R}/{s['name']}.mp4"
    o=f"public/clips/{s['file']}.mp4"
    key=json.dumps([s['name'],p.get('in'),p.get('crop'),round(d,2)]);m=o+'.key'
    if os.path.exists(o) and os.path.exists(m) and open(m).read()==key: continue
    open(m+'2','w').write(key)
    print(f"ffmpeg -v error -nostdin -y -ss {p['in']} -i '{src}' -t {d:.3f} -an -vf 'crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5,fps=30,setsar=1,format=yuv420p' -c:v libx264 -preset veryfast -crf 15 -g 15 -threads 1 '{o}' && mv '{m}2' '{m}' || echo FAIL {o}")
P
