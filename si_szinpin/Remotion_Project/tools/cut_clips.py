"""Manba videolardan qisqa parchalarni kesadi: python3 cut_clips.py <dl papkasi> [indekslar]"""
import json,os,subprocess,sys,concurrent.futures as F
H=os.path.dirname(os.path.abspath(__file__));O=H+'/../public/clips/';DL=sys.argv[1]
S=[s for s in json.load(open(H+'/../src/data/shots.json')) if s['k']=='clip'];only=set(map(int,sys.argv[2:]))
GR0='eq=contrast=1.07:saturation=.86:brightness=-.015'
def size(f):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split('\n')[0].split(',');return int(r[0]),int(r[1])
G2={'c5Zm4P2xu-A':'eq=contrast=1.05:gamma=.62:saturation=0','nKc0-QoJhNs':'eq=gamma=1.12:contrast=1.05:saturation=.9'}
def run(s):
    GR=G2.get(s['src'],GR0)
    f=f"{DL}/{s['src']}.mp4";w,h=size(f);x,y,cw,ch=s.get('crop',[0,0,1,1]);d=s['d']/30+.6
    X,Y,W,Hh=[int(v)//2*2 for v in(x*w,y*h,cw*w,ch*h)]
    c=f'crop={W}:{Hh}:{X}:{Y},setsar=1'
    o=f"{O}{s['src']}_{int(s['at']*10+1e-6)}"
    inp=['-ss',str(s['at']),'-t',str(d),'-i',f]
    if s.get('still'):
        j=o+'_st.png';subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s['at']),'-i',f,'-frames:v','1',j],check=True);inp=['-loop','1','-framerate','30','-t',str(d),'-i',j]
    if s.get('card'):
        k=min(900/Hh,1200/W);a,b=int(W*k)//2*2,int(Hh*k)//2*2
        vf=f'{c},scale={a}:{b}:flags=lanczos,{GR},fps=30';s2=(a,b)
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s['at']),'-i',f,'-frames:v','1','-vf',f'{c},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=46,eq=brightness=-.16:saturation=.6',o+'_bg.jpg'],check=True)
    else:
        vf=f'{c},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{"unsharp=5:5:.5," if Hh<700 else ""}{GR},fps=30';s2=(1920,1080)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2',*inp,'-an','-sn','-vf',vf+',format=yuv420p','-c:v','libx264','-preset','superfast','-crf','18','-g','10','-movflags','+faststart',o+'.mp4'],check=True)
    if s.get('still'):os.remove(o+'_st.png')
    n=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o+'.mp4'],capture_output=True,text=True).stdout)
    return s['i'],s['src'],round(n-s['d']/30,2),s2
J=[s for s in S if not only or s['i'] in only]
dims={}
with F.ThreadPoolExecutor(3) as e:
    for i,src,ex,d in e.map(run,J):
        dims[i]=d
        if ex<.1:print('QISQA',i,src,ex)
print(len(J),'klip tayyor')
