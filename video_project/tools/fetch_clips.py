#!/usr/bin/env python3
"""Mixkit klip(lar)ni yuklab, har bir shot uchun 9:16 (1188x2112) formatga kesadi."""
import json, os, re, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cat=json.load(open(f"{ROOT}/data/mixkit_catalog.json"))
byid={k.rsplit('-',1)[-1]:v for k,v in cat.items()}
shots=[]
for ln in open(f"{ROOT}/data/shots.txt"):
    if not ln.strip() or ln.startswith('#'): continue
    p=ln.split(); shots.append((float(p[0]),p[1],p[2] if len(p)>2 else ''))
END=629.52
OUT=f"{ROOT}/public/clips"
W,H=2112,1188
def work(i):
    t0,src,fl=shots[i]
    if not src.startswith('mk:'): return
    t1=shots[i+1][0] if i+1<len(shots) else END
    need=t1-t0+0.8
    vid=src[3:]
    out=f"{OUT}/mk{vid}.mp4"
    if os.path.exists(out): return
    tmp=tempfile.mkdtemp(dir=os.environ.get('TMPDIR','/tmp'))
    f=f"{tmp}/in.mp4"
    try:
        urllib.request.urlretrieve(byid[vid]['url'],f)
        dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode())
        vf=[]
        pre=[]
        if dur<need:
            r=need/dur
            if r<=1.6: vf.append(f"setpts={r:.4f}*PTS")
            else: pre=['-stream_loop','-1']
        vf+= [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos",f"crop={W}:{H}:(iw-{W})*0.5:(ih-{H})/2","fps=30","unsharp=5:5:0.6:5:5:0.0","format=yuv420p"]
        cmd=['ffmpeg','-y','-loglevel','error']+pre+['-i',f,'-t',f"{need:.3f}",'-an','-vf',','.join(vf),'-c:v','libx264','-preset','veryfast','-crf','19','-g','15','-movflags','+faststart',out]
        subprocess.check_call(cmd)
        print('ok',vid,f"{need:.1f}s",flush=True)
    except Exception as e:
        print('FAIL',vid,e,flush=True)
    finally:
        subprocess.call(['rm','-rf',tmp])
with ThreadPoolExecutor(4) as ex: list(ex.map(work,range(len(shots))))
print('done')
