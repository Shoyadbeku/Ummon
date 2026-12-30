"""Manba videolarni 1080x1920 ga kesadi, rang beradi. python3 cut_clips.py <dl papka> [id...]"""
import sys,subprocess,json,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import S,X,END
DL=sys.argv[1];only=set(sys.argv[2:]);OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/clips')
PRE={'YFcPmuSKANI':(182,14,918,686),'nGTTRBZtCVU':(190,4,860,688),'BofEzGBM0FU':(130,4,600,470),'CftvzHXzIq8':(250,6,1416,1066),'29CbMjglzMA':(4,24,504,226),'b-EDwHKOohc':(4,3,312,232),'uf8HO5iD60w':(6,4,464,344),'fzPS-suftDM':(6,6,1420,1068),'iSjF3GTBKEA':(30,8,1240,690)}
G={'sepia':'colorchannelmixer=.45:.45:.10:0:.38:.45:.10:0:.30:.40:.15,eq=contrast=1.35:brightness=.04','dark':'curves=all=0/0 0.25/0.36 0.6/0.74 1/1,eq=saturation=1.1,colorbalance=rm=.04:bm=-.03','lift':'curves=all=0/0 0.25/0.31 0.6/0.68 1/1,eq=saturation=1.08','stage':'eq=contrast=1.08:saturation=1.08,colorbalance=rs=-.03:bs=.05:rh=.04:bh=-.02',
'retro':'eq=contrast=1.05:brightness=.01:saturation=1.05,colorbalance=rm=.05:bm=-.05:rh=.03:bh=-.05',
'warm':'eq=contrast=1.07:saturation=1.08,colorbalance=rm=.05:bm=-.04','cine':'eq=contrast=1.09:saturation=1.05,colorbalance=rs=-.05:bs=.06:rh=.05:bh=-.04',
'vhs':'colorchannelmixer=.45:.45:.10:0:.38:.45:.10:0:.30:.40:.15,eq=contrast=1.12:brightness=-.02',
'cold':'eq=contrast=1.12:saturation=.62:brightness=-.02,colorbalance=rs=-.06:bs=.08:bm=.04','fresh':'eq=contrast=1.08:saturation=1.12,colorbalance=rh=.04:bh=-.03','':'null'}
RAMP={'r1','m1','q1'}
J=[(s[1],s[2],s[3],(S[i+1][0] if i+1<len(S) else END)-s[0],s[4],s[5],s[6],s[9]) for i,s in enumerate(S) if s[2]]+list(X)
def go(j):
    id,src,t,d,fx,fy,z,g=j
    if only and id not in only:return
    f=f'{DL}/{src}.mp4'
    W0,H0=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],text=True).strip().strip(',').split(',')[:2])
    px,py,W,H=PRE.get(src,(0,0,W0,H0))
    h=H/z;w=h*9/16
    if w>W:w=W/z;h=w*16/9
    x=min(max(fx*W-w/2,0),W-w);y=min(max(fy*H-h/2,0),H-h)
    n=int((d+.5)*30)+2  # 24/25fps manbalar kadrma-kadr 30fps ga o'tadi: titrash yo'q
    up=1080/w
    sharp=',unsharp=5:5:0.7' if up>1.4 else ''
    vf=f'crop={W}:{H}:{px}:{py},crop={int(w)//2*2}:{int(h)//2*2}:{int(x)}:{int(y)},{"hqdn3d=2:2:4:4," if up>1.7 else ""}scale=1080:1920:flags=lanczos{sharp},{G.get(g,"null") or "null"},setpts=N/30/TB,setsar=1,format=yuv420p'
    # speed ramp: kadr 2.4x tez kiradi, keyin normal tezlikka tushadi
    if id in RAMP:vf=vf.replace('setpts=N/30/TB',"setpts='if(lt(N,19),N/2.4,8+(N-19)*0.92)/30/TB'")+',fps=30'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-an','-vf',vf,'-r','30','-frames:v',str(n),'-c:v','libx264','-crf','12','-preset','ultrafast','-g','15',f'{OUT}/{id}.mp4'],check=True)
    return id
with ThreadPoolExecutor(3) as p:print(len([r for r in p.map(go,J) if r]),'klip')
