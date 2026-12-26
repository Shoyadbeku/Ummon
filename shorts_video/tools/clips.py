"""Manba videolardan 9:16 lavhalarni kesadi. python3 tools/clips.py <manba papkasi> [nom ...]
shots.json: {id: {src, in, dur, cx (0..1 kadr markazi), z (kattalashtirish), speed, wide}}"""
import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
here=os.path.dirname(os.path.abspath(__file__)); S=json.load(open(here+'/shots.json')); src=sys.argv[1]; only=sys.argv[2:]
out=here+'/../public/clips'; os.makedirs(out,exist_ok=True)
def cut(kv):
    k,c=kv; f=f"{src}/{c['src']}.mp4"
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f]).decode().strip().split(',')[:2])
    sp=c.get('speed',1); z=c.get('z',1); ar=16/9 if c.get('wide') else c.get('ar',9/16)
    ch=h*c.get('hfrac',1)/z; cw=min(w,ch*ar); ch=cw/ar; x=min(max(0,w*c.get('cx',.5)-cw/2),w-cw); y=min(max(0,h*c.get('cy',.5)-ch/2),h-ch)
    W=1440 if c.get('wide') else 1080; H=round(W/ar/2)*2
    # umumiy grading: bir xil ohang, yumshoq kontrast, o'tkirlash
    vf=f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)},setpts=(PTS-STARTPTS)/{sp},fps=30,scale={W}:{H}:flags=lanczos,hqdn3d=1.2:1.2:3:3,unsharp=5:5:0.7,{c.get('eq','eq=contrast=1.06:saturation=1.08')},setsar=1"
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(c['in']),'-t',str(c['dur']*sp+.2),'-i',f,'-an','-vf',vf,'-t',str(c['dur']),'-c:v','libx264','-preset','veryfast','-crf','16','-g','15','-pix_fmt','yuv420p','-threads','2',f"{out}/{k}.mp4"],capture_output=True,text=True)
    return k,r.stderr[-200:]
with ThreadPoolExecutor(4) as e:
    for k,err in e.map(cut,[(k,v) for k,v in S.items() if not only or k in only]):
        if err: print(k,err)
