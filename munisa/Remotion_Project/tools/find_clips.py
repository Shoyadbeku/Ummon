"""Pick a moving segment for every YouTube shot. Pool: whole video, or +-35 s around the 25/50/75 % points for long ones.
A window scores by likeness to the already verified reference frame, by size of the detected face (close-ups), and by having no internal cut.
Face *detection* only decides framing; who is shown is checked by eye on clip_sheet.py. Manual picks: tools/clip_overrides.json {shotId: {alias?,in,dur?,crop?,skip?}}.
Run plan.py without tools/clips.json first (tokens must name the reference frames).
Usage: python3 tools/find_clips.py <research_dir>   (ONLY=<videoId> just warms the cache; needs research_dir/yunet.onnx)"""
import json,os,sys,pathlib,subprocess,numpy as np,cv2
from PIL import Image
cv2.setNumThreads(1)
D=pathlib.Path(sys.argv[1]);R=pathlib.Path(__file__).resolve().parents[1];FPS=3;W,H=320,180
tl=json.load(open(R/'src/data/timeline.json'));CH=json.load(open(R/'tools/sources.json'));OV=R/'tools/clip_overrides.json';OV=json.load(open(OV)) if OV.exists() else {}
PAD=f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2'
def norm(x):
    x=x.reshape(len(x),-1).astype(np.float32);x=x-x.mean(1,keepdims=True);return x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-3)
small=lambda f:np.stack([cv2.resize(x,(48,27),interpolation=cv2.INTER_AREA) for x in f])
def pool(v):
    c=D/'an'/f'{v}.npz';f=D/'yt'/f'{v}.mp4'
    if c.exists():
        z=np.load(c);return [z[k] for k in('t','w','sm','face','d')]
    T=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
    wins=[(0,T)] if T<420 else [(T*q-35,70) for q in(.25,.5,.75)];ts=[];ws=[];sm=[];fa=[];dd=[]
    det=cv2.FaceDetectorYN.create(str(D/'yunet.onnx'),'',(W,H),.75)
    for wi,(a,l) in enumerate(wins):
        r=subprocess.run(['ffmpeg','-v','error','-threads','2','-skip_loop_filter','all','-skip_frame','noref','-ss',f'{a:.2f}','-t',f'{l:.2f}','-i',str(f),'-an','-vf',f'fps={FPS},{PAD}','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
        x=np.frombuffer(r,np.uint8);x=x[:len(x)//(W*H*3)*W*H*3].reshape(-1,H,W,3)
        for i,im in enumerate(x):
            _,q=det.detect(im);fa.append(max([float(b[3])/H for b in q],default=0) if q is not None else 0);ts.append(a+i/FPS);ws.append(wi)
        s=small(x);n=norm(s);sm.append(s);dd.append(np.r_[0,(n[1:]*n[:-1]).sum(1)])
    out=[np.array(ts),np.array(ws),np.concatenate(sm),np.array(fa),np.concatenate(dd)];c.parent.mkdir(exist_ok=True);np.savez(c,**dict(zip(('t','w','sm','face','d'),out)));return out
if os.environ.get('ONLY'):pool(os.environ['ONLY']);sys.exit()
C={}
for a in sorted({s['tok'].split(':')[0] for s in tl['shots'] if s.get('tok') and not s['tok'].startswith('ph:')}):
    v=CH[a][0]
    if not (D/'an'/f'{v}.npz').exists():continue
    t,w,sm,face,d=pool(v);nv=norm(sm);taken=[]
    for s in [s for s in tl['shots'] if s.get('tok','').split(':')[0]==a]:
        n=s['tok'].split(':')[1];need=s['end']-s['start']+.45;k=int(np.ceil(need*FPS))+1
        im=cv2.cvtColor(np.asarray(Image.open(D/'fr'/f'{v}_{n}.jpg').convert('RGB').resize((W,H))),cv2.COLOR_RGB2BGR);sim=nv@norm(small([im]))[0];best=(-9,0,0)
        for i in range(0,len(t)-k):
            if w[i]!=w[i+k] or any(t[i]<q+.5 and t[i]+need>p-.5 for p,q in taken):continue
            fc=np.clip(face[i:i+k],0,.6);cuts=int((d[i+1:i+k+1]<.72).sum())
            sc=1.6*float(np.median(fc))+.8*float(fc.min())+.5*float(np.sort(sim[i:i+k])[-3:].mean())-.35*cuts
            if sc>best[0]:best=(sc,t[i],float(np.median(fc)))
        if best[0]>-9:
            o={'alias':a,'in':round(float(best[1])+.1,2),'dur':round(need,2),'need':round(need,2),'score':round(best[0],2),'face':round(best[2],2)};taken.append((o['in'],o['in']+need));C[s['id']]=o
L={s['id']:s['end']-s['start']+.45 for s in tl['shots']}
if any(s.get('tok','').endswith(':clip') for s in tl['shots']):sys.exit('run plan.py with tools/clips.json moved away first')
A={s['id']:s.get('tok','').split(':')[0] for s in tl['shots']}
def near(a):
    """longest cut-free stretch around the hand-picked moment; short stretches are slowed at most 2x, else run over the cut"""
    k,v=a;T=v['near'];x0=max(0,T-9);cf=D/'an'/f'near_{v.get("alias",A[k])}_{T}.npy';f=D/'yt'/f'{CH[v.get("alias",A[k])][0]}.mp4';F=6
    r=None if cf.exists() else subprocess.run(['ffmpeg','-v','error','-threads','1','-skip_loop_filter','all','-ss',f'{x0:.2f}','-t','18','-i',str(f),'-an','-vf',f'fps={F},scale=48:27','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
    x=np.load(cf) if r is None else np.frombuffer(r,np.uint8);x=x[:x.size//3888*3888].reshape(-1,27,48,3) if r is not None else x;np.save(cf,x);n=norm(x);cut=np.flatnonzero(np.r_[False,((n[1:]*n[:-1]).sum(1)<.72)|(np.abs(np.diff(x.astype(int),axis=0)).mean((1,2,3))>24)])
    i=(T-x0)*F;lo=max([c for c in cut if c<=i],default=0)/F+x0+.12;hi=min([c for c in cut if c>i],default=len(x))/F+x0-.2;need=L[k]
    if hi-lo<need/2.05:hi=min(lo+need/1.0,x0+len(x)/F);
    d=min(need,hi-lo);s=float(np.clip(T-d/2,lo,hi-d));return k,{'alias':v.get('alias',A[k]),'in':round(max(0,s),2),'dur':round(d,2),'need':round(need,2),'pick':'manual',**{q:v[q] for q in('crop','fx','fy','dx') if q in v}}
from concurrent.futures import ThreadPoolExecutor
have=lambda k:(D/'yt'/f"{CH[OV[k].get('alias',A[k])][0]}.mp4").exists()
for k,v in OV.items():
    if v.get('skip'):C.pop(k,None)
for k,v in OV.items():
    if 'in' in v:C[k]={'alias':A[k],'dur':round(L[k],2),'need':round(L[k],2),'pick':'manual',**v}
with ThreadPoolExecutor(4) as e:C.update(dict(e.map(near,[(k,v) for k,v in OV.items() if 'near' in v and have(k)])))
json.dump(dict(sorted(C.items())),open(R/'tools/clips.json','w'),indent=0);print(len(C),'clips; small faces:',[k for k,v in C.items() if v.get('face',1)<.18])
