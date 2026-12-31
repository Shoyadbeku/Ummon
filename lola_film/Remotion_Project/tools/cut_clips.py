"""Manbadan kerakli parchani kesadi (kesim chegarasidan chiqmaydi), 1920x1080/30 ga keltiradi, rang beradi.
<venv>/python tools/cut_clips.py <dl1,dl2> [id...]"""
import sys,subprocess,json,os,numpy as np
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import timeline as T
DL=sys.argv[1].split(',');only=set(sys.argv[2:]);OUT=H+'/../public/clips';os.makedirs(OUT,exist_ok=True)
PRE={T.SQ:(20,150,1880,780),T.PJ:(0,136,1920,808),T.IM:(0,134,1920,820),T.JL:(208,0,1504,1080),T.KN:(0,0,1920,808),T.LM:(0,54,1920,972),T.SN:(0,258,1350,562),T.QT:(0,64,1280,590),T.EY:(0,102,600,276),T.QC:(0,66,638,350),T.MY:(80,0,470,480),T.SE:(4,0,1268,720),T.YK:(0,18,1280,684),T.KK:(46,46,1186,560),T.K11:(8,0,622,360),T.SH:(0,4,626,352)}
G={'stage':'eq=contrast=1.08:saturation=1.08,colorbalance=rs=-.03:bs=.05:rh=.04:bh=-.02','retro':'eq=contrast=1.05:saturation=1.05,colorbalance=rm=.05:bm=-.05:rh=.03:bh=-.05','warm':'eq=contrast=1.06:saturation=1.07,colorbalance=rm=.04:bm=-.03','cine':'eq=contrast=1.08:saturation=1.05,colorbalance=rs=-.04:bs=.05:rh=.04:bh=-.03','cold':'eq=contrast=1.1:saturation=.65,colorbalance=rs=-.05:bs=.07:bm=.03','fresh':'eq=contrast=1.06:saturation=1.1,colorbalance=rh=.03:bh=-.02','':'null'}
def path(s):return next(f'{d}/{s}.mp4' for d in DL if os.path.exists(f'{d}/{s}.mp4'))
def cuts(f,a,b,pre):
    """[a,b] oralig'idagi montaj kesimlari vaqti"""
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-vf',(f'crop={pre[2]}:{pre[3]}:{pre[0]}:{pre[1]},' if pre else '')+'fps=25,scale=64:36','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.uint8).reshape(-1,36,64,3).astype(np.float32)
    d=np.abs(np.diff(x,axis=0)).mean((1,2,3))
    r=[]
    for i,v in enumerate(d):
        nb=np.r_[d[max(0,i-6):i],d[i+1:i+7]]
        if v>9 and v>2.6*np.median(nb)+3:r.append(a+(i+1)/25)
    return r
def go(j):
    id,k,d,g=j;src,t,fx,fy,z=k;f=path(src)
    W,H_,fr=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate','-of','csv=p=0',f],text=True).strip().strip(',').split(',')[:3];W,H_=int(W),int(H_)
    pre=PRE.get(src,(0,0,W,H_));need=d+.45
    need=d+.45;hint=t if isinstance(t,list) else [t];seg=[];left=need
    rooms=[]
    for q in hint:
        if isinstance(q,list):rooms.append((q[0]+.3,q[0],q[0]+q[1]));continue  # qo'lda berilgan aniq bo'lak
        a=max(0,q-6);c=[a]+cuts(f,a,q+7,pre)+[q+7];lo=max(x for x in c if x<=q+.02);hi=min(x for x in c if x>q+.02);rooms.append((q,lo+.08,hi-.08))
    tot=sum(b-a for _,a,b in rooms);sp=min(1.,max(.6,tot/need))
    for i,(q,lo,hi) in enumerate(rooms):
        rest=len(rooms)-i-1;can=(hi-lo)/sp
        k=min(can,left if rest==0 else max(left/(rest+1),left-sum((b-a)/sp for _,a,b in rooms[i+1:])))
        if k<.3:continue
        st=min(max(lo,q-.3),hi-k*sp);seg.append((st,k*sp));left-=k
    short=left>.05;st=seg[0][0];room=tot
    px,py,W,H_=pre;h=H_/z;ww=h*16/9
    if ww>W/z:ww=W/z;h=ww*9/16
    x=min(max(fx*W-ww/2,0),W-ww);y=min(max(fy*H_-h/2,0),H_-h);up=1920/ww
    ow,oh=(1920,1080) if up<2.6 else (1280,720)
    n=int(need*30)+3
    vf=f'crop={W}:{H_}:{px}:{py},crop={int(ww)//2*2}:{int(h)//2*2}:{int(x)}:{int(y)},{"hqdn3d=2:2:4:4," if up>1.7 else ""}scale={ow}:{oh}:flags=lanczos{",unsharp=5:5:0.6" if up>1.3 else ""},{G[g]},setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=2'
    inp=[];[inp.extend(['-ss',f'{x:.3f}','-t',f'{l:.3f}','-i',f]) for x,l in seg]
    head=vf.split(',setpts=')[0]
    fc=';'.join(f'[{i}:v]{head},setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,setsar=1,format=yuv420p[v{i}]' for i in range(len(seg)))+';'+''.join(f'[v{i}]' for i in range(len(seg)))+f'concat=n={len(seg)}:v=1,tpad=stop_mode=clone:stop_duration=3[v]'
    subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',fc,'-map','[v]','-an','-frames:v',str(n),'-c:v','libx264','-crf','14','-preset','ultrafast','-g','15',f'{OUT}/{id}.mp4'],check=True)
    return dict(id=id,src=src,st=round(st,2),segs=[[round(x,2),round(l,2)] for x,l in seg],dur=round(sum(l for _,l in seg),2),speed=round(sp,2),short=bool(short),room=round(room,2),need=round(need,2))
if __name__=='__main__':
    J=[]
    for a in T.S:
        for i,k in enumerate(a['c']):
            id=f"{a['id']}_{i}";d=min(a['e']-a['t'],7.2)
            if a['kind'] in('wall','ytgone'):d=min(d,3.2)
            if a['kind'] in('quiz','relation','family'):d=min(d,4)
            if not only or a['id'] in only or id in only:J.append((id,k,d,a['g']))
    p=H+'/../src/data/cuts.json';old={x['id']:x for x in json.load(open(p))} if os.path.exists(p) and only else {}
    with ProcessPoolExecutor(4) as e:
        for r in e.map(go,J):
            old[r['id']]=r;json.dump(list(old.values()),open(p,'w'))
            if r['speed']<.95 or r['short']:print(r,flush=True)
    json.dump(list(old.values()),open(p,'w'));print(len(J),'klip')
