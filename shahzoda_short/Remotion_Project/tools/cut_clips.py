"""Manba videolarni 1080x1920 ga kesadi, rang beradi. python3 cut_clips.py <dl papka> [id...]"""
import sys,subprocess,json,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import S,X,END
DL=sys.argv[1];only=set(sys.argv[2:]);OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/clips')
PRE={'HlcL-I9LfE8':(160,0,1600,1080),'DENd1qHSpx8':(85,50,830,455),'Bx-1a2vSNwI':(300,90,1320,860),'Gu9mO-s5jns':(255,0,1400,1080),'1B1hpKQMo3o':(0,165,1440,660),'Z_VDCqMiMGc':(148,0,984,720),'xNMS9v0J11Q':(6,6,372,270),
'm7InMebxxyc':(186,0,268,480),'EsYnQdmRa5A':(0,64,1280,594),'ieBNwAbrVSM':(0,140,1920,802),'DG3hbCXVsJ8':(0,74,1920,932)}
# bitta kadr uchun alohida kesim
PID={'V_static':(0,0,960,720),'V_shock':(60,90,515,268),'V_phone':(60,52,515,250),'eye2':(60,44,520,386)}
G={'dark':'curves=all=0/0 0.25/0.36 0.6/0.74 1/1,eq=saturation=1.1,colorbalance=rm=.04:bm=-.03','lift':'curves=all=0/0 0.25/0.31 0.6/0.68 1/1,eq=saturation=1.08','stage':'eq=contrast=1.08:saturation=1.08,colorbalance=rs=-.03:bs=.05:rh=.04:bh=-.02',
'retro':'eq=contrast=1.05:brightness=.01:saturation=1.05,colorbalance=rm=.05:bm=-.05:rh=.03:bh=-.05',
'warm':'eq=contrast=1.07:saturation=1.08,colorbalance=rm=.05:bm=-.04','cine':'eq=contrast=1.09:saturation=1.05,colorbalance=rs=-.05:bs=.06:rh=.05:bh=-.04',
'vhs':'colorchannelmixer=.45:.45:.10:0:.38:.45:.10:0:.30:.40:.15,eq=contrast=1.12:brightness=-.02',
'cold':'eq=contrast=1.12:saturation=.62:brightness=-.02,colorbalance=rs=-.06:bs=.08:bm=.04','fresh':'eq=contrast=1.08:saturation=1.12,colorbalance=rh=.04:bh=-.03','':'null'}
SLOW={'V_phone':.5,'c1':.5,'V_shock':.25,'eye2':.15,'w_duo':.7,'kl1':.9,'V_train':.7}
RAMP={'y1','y2'}
J=[(s[1],s[2],s[3],(S[i+1][0] if i+1<len(S) else END)-s[0],s[4],s[5],s[6],s[9]) for i,s in enumerate(S) if s[2]]+list(X)
def go(j):
    id,src,t,d,fx,fy,z,g=j
    if only and id not in only:return
    f=f'{DL}/{src}.mp4'
    if not os.path.exists(f):print('YOQ',id,src);return
    W,H=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],text=True).strip().strip(',').split(',')[:2])
    px,py,W,H=PID.get(id,PRE.get(src,(0,0,W,H)))
    h=H/z;w=h*9/16
    if w>W:w=W/z;h=w*16/9
    x=min(max(fx*W-w/2,0),W-w);y=min(max(fy*H-h/2,0),H-h)
    n=int((d+.5)*30)+2  # 24/25fps manbalar kadrma-kadr 30fps ga o'tadi: titrash yo'q
    OH=1920
    if id.startswith('w_') or id in('V_2005','V_curtain','V_phone'):  # keng kadr: grafika panelida ishlatiladi
        OH=1216;h=H/z;w=min(W,h*1080/1216);h=w*1216/1080;x=min(max(fx*W-w/2,0),W-w);y=min(max(fy*H-h/2,0),H-h)
    if id=='w_air':OH=916;w=min(W,h*1080/916);x=min(max(fx*W-w/2,0),W-w)  # radio oynasi nisbati
    up=1080/w
    sharp=',unsharp=5:5:0.7' if up>1.4 else ''
    fps=eval(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],text=True).strip().strip(','))
    pre='fps=30,' if fps>40 else ''
    vf=f'{pre}crop={W}:{H}:{px}:{py},crop={int(w)//2*2}:{int(h)//2*2}:{int(x)}:{int(y)},{"hqdn3d=2:2:4:4," if up>1.7 else ""}scale=1080:{OH}:flags=lanczos{sharp},{G.get(g,"null") or "null"},setpts=N/30/TB,setsar=1,format=yuv420p'
    # speed ramp: kadr 2.4x tez kiradi, keyin normal tezlikka tushadi
    if id in RAMP:vf=vf.replace('setpts=N/30/TB',"setpts='if(lt(N,19),N/2.4,8+(N-19)*0.92)/30/TB'")+',fps=30'
    if id in SLOW:vf=vf.replace('setpts=N/30/TB',f'setpts=N/30/{SLOW[id]}/TB')+',fps=30'
    if not os.path.exists(f):print('YOQ',id,f);return
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-an','-vf',vf,'-r','30','-frames:v',str(n),'-c:v','libx264','-crf','12','-preset','ultrafast','-g','15',f'{OUT}/{id}.mp4'],check=True)
    return id
with ThreadPoolExecutor(3) as p:print(len([r for r in p.map(go,J) if r]),'klip')
