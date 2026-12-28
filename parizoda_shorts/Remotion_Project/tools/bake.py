import cv2,numpy as np,subprocess,sys,json
from multiprocessing import Pool
import os;S=os.environ.get('ROOT','..')
# id: src,t0,outdur,cx,zoom,[(t,speed)...]
B={
'h1':('ROB6HlBkpfs',261.9,1.5,.515,1.0,[(0,1.3),(.25,.8),(.34,0),(1.5,0)]),
'd1':('OqK7yJgkWOU',522.4,1.1,.58,1.0,[(0,.5),(.25,2.6),(.6,2.2),(.8,.5),(1.1,.4)]),
'd2':('ROB6HlBkpfs',196.1,1.1,.5,1.0,[(0,1.6),(.35,1),(.55,.4),(1.1,.3)]),
'd3':('OqK7yJgkWOU',507.0,1.1,.45,1.0,[(0,3),(.35,1.8),(.6,.4),(1.1,.35)]),
'd4':('OqK7yJgkWOU',609.7,1.1,.42,1.0,[(0,2.5),(.35,2),(.6,.5),(1.1,.4)]),
'n1':('OqK7yJgkWOU',571.72,3.2,.42,1.0,[(0,.45),(3.2,.35)]),
's1':('ROB6HlBkpfs',10.5,2.3,.685,1.0,[(0,.6),(2.3,.6)]),
's2':('ROB6HlBkpfs',219.7,2.1,.38,1.0,[(0,1),(2.1,.9)]),
'r1':('OqK7yJgkWOU',518.5,1.5,.36,1.35,[(0,3),(.5,1.6),(1.5,1)]),
'r2':('OqK7yJgkWOU',545.0,1.3,.52,1.0,[(0,.7),(.3,2.4),(.6,1.2),(1.3,.6)]),
'b1':('OqK7yJgkWOU',491.0,1.2,.6,1.0,[(0,3),(.35,2),(.6,.5),(1.2,.5)]),
'b2':('ROB6HlBkpfs',107.72,1.2,.5,1.0,[(0,2.6),(.4,2),(.7,.5),(1.2,.4)]),
'b3':('xCbhvdhUFdc',162.7,1.2,.62,1.0,[(0,2),(.4,1.8),(.7,.5),(1.2,.4)]),
'b4':('OqK7yJgkWOU',576.6,2.8,.68,1.0,[(0,2),(.4,1.5),(.9,.6),(2.8,.6)]),
'u1':('ROB6HlBkpfs',276.7,3.0,.5,1.0,[(0,.5),(3,.42)]),
'q1':('ROB6HlBkpfs',160.25,1.6,.42,1.0,[(0,2.4),(.4,1),(1.6,.6)]),
'q2':('OqK7yJgkWOU',571.8,1.6,.42,1.0,[(0,1.6),(.4,1),(1.6,.6)]),
'q3':('xCbhvdhUFdc',366.6,1.6,.5,1.0,[(0,1.1),(.4,.9),(1.6,.5)]),
'c1':('nbNUoQSU-Ik',122.4,2.9,.5,1.0,[(0,.36),(2.9,.3)]),
'o1':('ROB6HlBkpfs',105.08,2.4,.5,1.0,[(0,1),(2.4,1)]),
'c37':('llrj5rmbFz0',355.2,3.5,.70,1.0,[(0,.4),(3.5,.4)]),
'c38':('llrj5rmbFz0',245.5,2.4,.50,1.0,[(0,.19),(2.4,.19)]),
'c39':('llrj5rmbFz0',253.45,1.8,.55,1.0,[(0,.8),(1.8,.8)]),
'q4':('xZwYrpbpXSY',131.0,1.6,.5,1.0,[(0,1.5),(.4,1),(1.6,.6)]),
}
def go(k):
    src,t0,d,cx,z,cv=B[k];fps={'ROB6HlBkpfs':50,'llrj5rmbFz0':60}.get(src,25)
    n=round(d*30);ts=np.linspace(0,d,n*20+1);sp=np.interp(ts,[c[0] for c in cv],[c[1] for c in cv]);pos=np.concatenate([[0],np.cumsum((sp[1:]+sp[:-1])/2*np.diff(ts))])*fps
    F=[];need=int(pos[-1])+3
    r=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(t0),'-t',str(need/fps+.2),'-i',f'{S}/dl/{src}.mp4','-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for _ in range(need):
        f=r.stdout.read(1920*1080*3)
        if len(f)<1920*1080*3:break
        f=np.frombuffer(f,np.uint8).reshape(1080,1920,3)
        if src=='xCbhvdhUFdc':f=f[118:962]
        h,w=f.shape[:2];ch=h/z;cw=ch*9/16;x=min(max(w*cx-cw/2,0),w-cw);y=(h-ch)*.45
        F.append(cv2.resize(f[int(y):int(y+ch),int(x):int(x+cw)],(1080,1920),interpolation=cv2.INTER_CUBIC))
    r.kill();r.wait()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','unsharp=5:5:0.5:5:5:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','14','-g','10','-bf','0',f'{S}/remo/public/s/{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(n):
        a=pos[i*20];b=pos[i*20+12] if (pos[(i+1)*20]-a)>1.6 else a   # 60% shutter -> true motion blur on fast parts
        if b-a>.8:
            q=np.linspace(a,b,5);im=np.mean([F[min(int(x),len(F)-1)].astype(np.float32) for x in q],0).astype(np.uint8)
        else:
            j=int(a);w=a-j;im=F[min(j,len(F)-1)] if fps<40 or w<.05 else cv2.addWeighted(F[min(j,len(F)-1)],1-w,F[min(j+1,len(F)-1)],w,0)
        p.stdin.write(im.tobytes())
        if i in(0,n//4,n//2,3*n//4,n-1):cv2.imwrite(f'{S}/cs/b_{k}_{i:03d}.jpg',cv2.resize(im,(150,266)))
    p.stdin.close();p.wait();print(k,n,len(F),need,flush=True)
if __name__=='__main__':
    cv2.setNumThreads(1)
    with Pool(4) as p:p.map(go,sys.argv[1:] or list(B),chunksize=1)
