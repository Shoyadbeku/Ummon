"""Manba videolardan (raw/<YouTube id>.mp4) kliplarni kesib, 9:16 qiladi, tezlik va rang beradi.
python3 scripts/prepare_media.py <raw_dir> [id ...]"""
import json,os,subprocess as sp,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW=sys.argv[1]; only=set(sys.argv[2:]); os.makedirs(R+'/public/yt',exist_ok=True)
G={'now':"eq=contrast=1.08:saturation=1.12",'night':"eq=contrast=1.12:saturation=.7:brightness=-.04,colorbalance=bs=.1:bm=.06:rm=-.05",
'cold':"eq=contrast=1.1:saturation=.6:brightness=-.02,colorbalance=rs=-.04:bs=.07:bm=.04",'bw':"hue=s=0,eq=contrast=1.3:brightness=-.04",
'dark':"eq=contrast=1.1:gamma=1.35:saturation=.6,colorbalance=bs=.06",
'past':"eq=contrast=1.05:saturation=.55:brightness=-.02,colorbalance=rs=.06:bs=-.05:rm=.07:gm=.02:bm=-.08:rh=.04:bh=-.08",
'old':"eq=contrast=1.06:saturation=.9,colorbalance=rm=.06:bm=-.06:rh=.03:bh=-.06",'oldcold':"eq=contrast=1.1:saturation=.4:brightness=-.06,colorbalance=bs=.05:bm=.04"}
def one(s):
    raw=f"{RAW}/{s['v']}.mp4"; m=s.get('mode','full')
    w,h=map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0:s=x',raw],text=True).strip().split('x')[:2])
    W,H={'full':(1080,1920),'half':(1080,960),'wide':(1440,810)}[m]; k=s.get('speed',1); d=s['t1']-s['t0']+.1
    ch=int(h/s.get('z',1))//2*2; cw=min(w,int(ch*W/H))//2*2
    x=max(0,min(w-cw,int(w*s.get('fx',.5)-cw/2))); y=max(0,min(h-ch,int(h*s.get('fy',.5)-ch/2)))
    if 'pan' in s:  # yuzni kuzatish: [soniya, markaz] nuqtalari orasida silliq siljish
        q=s['pan']; e=str(q[-1][1])
        for (a,u),(b,v) in reversed(list(zip(q,q[1:]))): e=f"if(lt(t,{b}),{u}+({v-u:.4f})*(0.5-0.5*cos(PI*(t-{a})/{b-a:.4f})),{e})"
        x=f"'max(0,min(iw-ow,iw*({e})-ow/2))'"
    vf=f"setpts=PTS-STARTPTS,crop={cw}:{ch}:{x}:{y},setpts=(PTS-STARTPTS)/{k},framerate=30,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5:5:5:0,{G[s['g']]}{',reverse' if s.get('rev') else ''},tpad=stop_mode=clone:stop_duration=1,format=yuv420p"
    sp.run(['ffmpeg','-nostdin','-v','fatal','-y','-threads','2','-ss',str(s['in']),'-t',str(d*k),'-i',raw,'-an','-vf',vf,'-t',str(d+.1),'-c:v','libx264','-preset','veryfast','-crf','16','-g','8',f"{R}/public/yt/{s['id']}.mp4"],check=True,timeout=100)
S=[s for s in json.load(open(R+'/src/shots.json')) if not only or s['id'] in only]
with ThreadPoolExecutor(3) as ex: list(ex.map(one,S))
print(len(S),'klip tayyor')
