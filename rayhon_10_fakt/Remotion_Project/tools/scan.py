import sys,json,subprocess,numpy as np,cv2
sys.path.insert(0,'WORKDIR')
from edl import C
B='WORKDIR/'
cv2.setNumThreads(1)
det=cv2.FaceDetectorYN.create(B+'mdl/yunet.onnx','',(320,320),0.75); rec=cv2.FaceRecognizerSF.create(B+'mdl/sface.onnx','')
def feats(x):
    det.setInputSize((x.shape[1],x.shape[0])); _,r=det.detect(x)
    return [(q[2]*q[3]/x.shape[0]/x.shape[1],rec.feature(rec.alignCrop(x,q)).copy()) for q in (r if r is not None else [])]
def frame(f,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf','scale=960:-2','-f','image2pipe','-c:v','bmp','-'],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r,np.uint8),1) if r else None
refs=[]
for c,t in [('B_Z',1125.5),('B_Z',1244),('b8Z',600.5),('b8Z',1105.5),('JJL',3151),('JJL',1710),('TWR',23),('X-i',91),('J-X',1707),('yTz',91.5),('O0V',204.5)]:
    x=frame(B+'dl/'+C[c][0]+'.mp4',t); fs=feats(x) if x is not None else []
    if fs: refs.append(max(fs,key=lambda a:a[0])[1])
def sim(f): return sorted([rec.match(f,r,0) for r in refs])[-2:]
if __name__=='__main__':
    c,a,b,n=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])
    f=B+'dl/'+C[c][0]+'.mp4'; hits=[]
    for t in np.linspace(a,b,n):
        x=frame(f,t)
        if x is None: continue
        for ar,ft in feats(x):
            s=np.mean(sim(ft))
            if ar>.012 and s>.42: hits.append((round(float(t),1),float(ar),float(s))); break
    out=[]
    for t,ar,s in sorted(hits,key=lambda h:-h[1])[:34]:
        t0=max(0,t-4)
        r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t0:.2f}','-t','9','-i',f,'-vf','fps=15,scale=96:54,format=gray','-f','rawvideo','-'],capture_output=True).stdout
        z=np.frombuffer(r,np.uint8).reshape(-1,54,96).astype(float); d=np.abs(np.diff(z,axis=0)).mean((1,2))
        cuts=[t0+(i+1)/15 for i in np.where((d>16)&(d>3*np.median(d)))[0]]
        lo=max([q for q in cuts if q<=t]+[t0]); hi=min([q for q in cuts if q>t]+[t0+9])
        if hi-lo>1.2: out.append((round(lo,2),round(hi,2),round(hi-lo,1),round(ar,3),round(s,2)))
    print(c,sorted(set(out)))
