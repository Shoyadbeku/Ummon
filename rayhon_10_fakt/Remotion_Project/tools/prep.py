import sys,json,subprocess,re,os
import numpy as np, cv2
sys.path.insert(0,'WORKDIR')
from edl import C
B='WORKDIR/'
sh=json.load(open(B+'shots.json'))
FILM={'sNe','Zy9','pTV','M0D','vYo','KAM','JJL','Exr','kPc'}   # shown framed at native ratio
det=cv2.FaceDetectorYN.create(B+'mdl/yunet.onnx','',(320,320),0.7)
part=int(sys.argv[1]);N=int(sys.argv[2]); only=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
def grab(f,t,vf=''):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f,'-frames:v','1',*(['-vf',vf] if vf else []),'-f','image2pipe','-c:v','bmp','-'],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r,np.uint8),1) if r else None
info={}
for s in sh:
    for j,c in enumerate(s['c']):
        key=f"{s['k']}_{j}"
        if only is not None and key not in only: continue
        if only is None and s['k']%N!=part: continue
        f=B+'dl/'+C[c['s']][0]+'.mp4'; t0=c['in']; d=s['d']+0.7
        fr=[x for x in (grab(f,t0+d*q) for q in (.05,.3,.55,.8)) if x is not None]
        H,W=fr[0].shape[:2]
        m=np.max([x.max(2) for x in fr],0).astype(float)
        rows=np.where(np.percentile(m,90,axis=1)>26)[0]; cols=np.where(np.percentile(m,90,axis=0)>26)[0]
        x0,x1,y0,y1=0,W,0,H
        if c['s'] in ('b8Z','J-X','doB','8v1','QXh','wlw','FZy','aja'): rows=cols=[]
        if len(rows) and len(cols):
            if rows[0]>H*.02 or rows[-1]<H*.98: 
                b=max(0,min(rows[0],H-1-rows[-1])); y0,y1=b+2 if b else 0,H-b-2 if b else H
            if cols[0]>W*.02 or cols[-1]<W*.98:
                b=max(0,min(cols[0],W-1-cols[-1])); x0,x1=(b+3,W-b-3) if b else (0,W)
        w,h=x1-x0,y1-y0; ar=w/h
        faces=[]
        for x in fr:
            y=x[y0:y1,x0:x1].copy(); det.setInputSize((y.shape[1],y.shape[0])); _,r=det.detect(y)
            for q in (r if r is not None else []): faces.append((q[2]*q[3],q[0]+q[2]/2,q[1]+q[3]/2,q[1],q[1]+q[3]))
        faces.sort(reverse=True)
        cx=np.median([q[1] for q in faces[:4]]) if faces else w/2
        top=np.median([q[3] for q in faces[:4]]) if faces else h*.25
        mode='film' if (c['s'] in FILM or ar<1.45) else 'full'
        if mode=='full':
            if ar>16/9: cw,ch=h*16/9,h
            else: cw,ch=w,w*9/16
            X=min(max(cx-cw/2,0),w-cw); Y=min(max(top-ch*.18,0),h-ch) if ar<16/9 else 0
            ow,oh=1920,1080
        else:
            cw,ch,X,Y=w,h,0,0; oh=864; ow=int(round(oh*ar/2)*2)
            if ow>1536: ow=1536; oh=int(round(ow/ar/2)*2)
        cw,ch=int(cw)//2*2,int(ch)//2*2
        den='hqdn3d=2:1.5:3:3,' if H<=480 else 'hqdn3d=1:1:2:2,'
        vf=f"crop={cw}:{ch}:{int(x0+X)}:{int(y0+Y)},{den}scale={ow}:{oh}:flags=lanczos,unsharp=5:5:{0.55 if H<=480 else 0.3}:5:5:0,setsar=1,fps=30,format=yuv420p"
        out=B+f'proj/public/c/{key}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t0:.3f}','-i',f,'-t',f'{d:.3f}','-an','-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','15','-g','15','-threads','2',out],check=True)
        log=subprocess.run(['ffmpeg','-i',out,'-vf',"select='gt(scene,0.28)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
        cuts=[float(x) for x in re.findall(r'pts_time:([\d.]+)',log)]
        info[key]=dict(mode=mode,w=ow,h=oh,cuts=cuts,nf=len(faces),fx=round(float((cx-X)/cw),2),fy=round(float((top-Y)/ch),2),src=c['s'])
json.dump(info,open(B+f'cut/info_{part if only is None else "x"}.json','w'))
