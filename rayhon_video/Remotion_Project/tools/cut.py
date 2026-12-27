import subprocess,numpy as np,sys,os
from concurrent.futures import ThreadPoolExecutor
F=(1080,1920);P=(1080,1350);H=(1080,960);S=(540,700);W=(1080,720)
Y='yt/%s.mp4'
C=[ # name,src,start,dur,size,fx,fy,zoom,speed
('hook','JJLZ2vviozw',2432.9,1.6,F,.52,.5,1,1),
('hor','pTVQkmkeyhU',2526.5,2,P,.5,.5,1,1),('zuh','pTVQkmkeyhU',2887.5,1.6,P,.62,.3,1.1,1),('toh','pTVQkmkeyhU',1209.2,1.5,P,.5,.4,1,1),
('tam_a','sNeHM2Uv6n4',3337.5,2.4,H,.0,.25,1.35,1),('ota_a','icP8Hil2uBM',2.2,2.4,H,.45,.5,1.05,1),
('ray_a','sNeHM2Uv6n4',1450.3,4,F,.42,1,1,1),
('tash_a','Y2Wg6OVe86E',97.6,3.4,F,.55,.5,1,1),('tash_b','Y2Wg6OVe86E',106.6,2.8,F,.42,.5,1,1),
('tam_b','sNeHM2Uv6n4',3698.2,2.6,F,.55,.5,1,1),('tam_c','sNeHM2Uv6n4',4042,2.6,F,.88,.5,1,1),
('ota_b','Zy9VQW5x_j8',2769.3,2.6,F,.42,.5,1,1),('ota_c','Zy9VQW5x_j8',2575.6,1.9,F,.36,.5,1,1),
('proj','stock/old-movie-projector-working-38817.mp4',2,2.6,F,.6,.5,1,1),('hor2','pTVQkmkeyhU',1448.2,2.3,P,.6,.4,1,1),('zuh2','pTVQkmkeyhU',3368,1.9,P,.45,.4,1,1),
('light','stock/lightning-strike-and-thunders-47948.mp4',0.0,3,F,.5,.5,1,1),
('ota_d','icP8Hil2uBM',17.6,2,F,.5,.4,1,1),('ota_e','Zy9VQW5x_j8',4838.4,1.5,F,.33,.5,1,1),('ota_f','Zy9VQW5x_j8',2841.4,1.6,F,.72,.5,1,1),
('rain','stock/drops-of-rain-falling-on-the-street-48004.mp4',3,2.2,F,.4,.5,1,1),('cand','stock/candle-flame-on-black-background-closeup-48919.mp4',1,2.6,F,.7,.5,1,1),
('ray_c','sNeHM2Uv6n4',1463.2,3.7,F,.78,1,1.1,1),
('doimo','CzIfBfgXIZ4',207.05,1.4,F,.32,.5,1,1),
('uni_a','fp8Ew4UWGJE',2.2,1.7,F,.62,.5,1,1),('uni_b','fp8Ew4UWGJE',6.3,1.3,(1080,590),.5,.5,1,1),('uni_c','fp8Ew4UWGJE',51.64,1.2,F,.35,.5,1,.6),('uni_d','fp8Ew4UWGJE',23.1,1.6,F,.6,.5,1,1),
('s99','JJLZ2vviozw',556,2.6,F,.42,.5,1,1),('s02','JJLZ2vviozw',1931.2,4.2,F,.5,.5,1,1),
('g1','QNb0MBQLwwM',4930.6,1.6,F,.6,.5,1,1),('g2','QNb0MBQLwwM',1190.2,1.4,F,.5,.5,1,1),('g3','stock/crowd-clapping-at-a-concert-17447.mp4',1,1.4,F,.5,.5,1,1),
('y07','Exr0811vDc4',1060.2,1.2,F,.5,.5,1,1),('y05','JJLZ2vviozw',809,1.2,F,.45,.5,1,1),('y08','QNb0MBQLwwM',683.2,1.2,F,.5,.5,1,1),('y09','vQxIcaN3T6w',1817,1.2,F,.5,.5,1,1),('y10','DgsUO9y_9hc',980.4,1.2,F,.45,.5,1,1),('y11','rIKtHLYriJY',2195.45,2.2,F,.5,.5,1,1),
('intv','BxfXgOZTkak',906,2.6,F,.36,.5,1,1),('surg','stock/surgeon-reviewing-ct-scans-22930.mp4',3,2.2,F,.56,.5,1,1),('smile','rIKtHLYriJY',2184.0,1.9,F,.5,.5,1,.6),('intv2','BxfXgOZTkak',1000,2.6,F,.42,.5,1,1),
('m1','FIuh1bV4-NI',71.5,3.8,S,.42,.5,1,.45),('m2','3vG8rXgXT7s',137.4,3.8,S,.5,.5,1,.55),('m3','oBCoPAfXbJo',150.65,3.8,S,.55,.5,1,.3),('m4','CzIfBfgXIZ4',194.85,3.8,S,.18,.5,1,.3),
('y06','u-tuP6PAVmw',3548.75,.6,F,.36,.5,1,1),
('endc','JJLZ2vviozw',2436.1,1.9,F,.52,.5,1,1),
]
def active(f,t,d):
    w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(',').split(',')[:2])
    m=np.zeros((h//2,w//2))
    for k in(.1,.5,.85):
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(t+d*k),'-i',f,'-frames:v','1','-vf',f'scale={w//2}:{h//2}','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
        if len(r)==m.size: m=np.maximum(m,np.frombuffer(r,np.uint8).reshape(m.shape))
    if f.startswith('stock'): return w,h,0,0,w,h
    cs=np.where(np.percentile(m,85,axis=0)>26)[0];rs=np.where(np.percentile(m,85,axis=1)>26)[0]
    x0,x1,y0,y1=cs[0]*2,cs[-1]*2+2,rs[0]*2,rs[-1]*2+2
    mx=int((x1-x0)*.012)+2;my=int((y1-y0)*.015)+2
    return w,h,x0+mx,y0+my,x1-x0-2*mx,y1-y0-2*my
def go(c):
    n,s,t,d,(W_,H_),fx,fy,z,sp=c;f=s if '/' in s else Y%s
    if len(sys.argv)>1 and n not in sys.argv[1:]: return ''
    w,h,ax,ay,aw,ah=active(f,t,d*sp)
    ar=W_/H_; ch=min(ah,aw/ar)/z; cw=ch*ar
    x=ax+(aw-cw)*fx;y=ay+(ah-ch)*fy
    vf=f"setpts=(PTS-STARTPTS)/{sp},fps=30,crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)}"
    if H_/ch>1.6: vf+=",hqdn3d=2:1.5:4:4"
    vf+=f",scale={W_}:{H_}:flags=lanczos"
    if H_/ch>1.3: vf+=",unsharp=7:7:0.9:5:5:0"
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-t',str(d),'-an','-vf',vf+',format=yuv420p','-threads','2','-c:v','libx264','-preset','veryfast','-crf','16','-g','15','-t',str(d),f'rem/public/c/{n}.mp4'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
    return f"{n} act={aw}x{ah}+{ax}+{ay} crop={int(cw)}x{int(ch)} up={H_/ch:.2f} {r.stderr[-120:] if r.returncode else ''}"
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,C): 
        if r: print(r,flush=True)
