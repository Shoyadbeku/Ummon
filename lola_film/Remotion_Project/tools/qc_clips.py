"""Har klipning boshi va oxiri: qc_clips.py out_prefix [id...]"""
import json,os,sys,subprocess as s,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))+'/..';C=json.load(open(H+'/src/data/cuts.json'));on=set(sys.argv[2:])
C=[c for c in C if not on or c['id'] in on];C=[c for c in C if not c['id'].startswith(('l9_','l10_'))];J=[(c,k) for c in C for k in(.12,.88)]
d=tempfile.mkdtemp()
def g(a):
    i,(c,k)=a;t=k*(c['need']-.45)
    if not os.path.exists(H+'/public/clips/'+c['id']+'.mp4') or os.path.getsize(H+'/public/clips/'+c['id']+'.mp4')<3000:return s.run(['ffmpeg','-v','error','-f','lavfi','-i','color=red:s=240x135','-frames:v','1',f'{d}/{i:03d}.png'])
    s.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f"{H}/public/clips/{c['id']}.mp4",'-frames:v','1','-vf',f"scale=240:135,drawtext=text='{c['id']}{'!' if c['short'] else ''}':x=3:y=3:fontsize=18:fontcolor=yellow:box=1:boxcolor=black",f'{d}/{i:03d}.png'])
with ThreadPoolExecutor(6) as p:list(p.map(g,enumerate(J)))
P=80
for q in range(0,len(J),P):s.run(['montage',*[f'{d}/{i:03d}.png' for i in range(q,min(q+P,len(J)))],'-tile','8x','-geometry','+0+0',f'{sys.argv[1]}{q//P}.jpg'])
