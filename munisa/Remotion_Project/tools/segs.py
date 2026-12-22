"""One thumbnail per cut-free stretch (label: start+length). Usage: segs.py <research_dir> <out.jpg> <minLen> alias ..."""
import json,sys,pathlib,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
D=pathlib.Path(sys.argv[1]);CH=json.load(open(pathlib.Path(__file__).with_name('sources.json')));W,H,COL=184,104,10;J=[]
for a in sys.argv[4:]:
    z=np.load(D/'an'/f'{CH[a][0]}.npz');t,d,w,f=z['t'],z['d'],z['w'],z['face'];s=0
    for i in range(1,len(t)+1):
        if i==len(t) or d[i]<.8 or w[i]!=w[i-1]:
            L=t[i-1]-t[s]
            if L>=float(sys.argv[3]) and np.median(f[s:i])>.14:J.append((a,t[s],L))
            s=i
def g(j):
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-skip_loop_filter','all','-ss',f'{j[1]+j[2]/2:.2f}','-i',str(D/'yt'/f'{CH[j[0]][0]}.mp4'),'-frames:v','1','-vf',f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    return Image.frombytes('RGB',(W,H),b) if len(b)==W*H*3 else Image.new('RGB',(W,H))
with ThreadPoolExecutor(5) as e:I=list(e.map(g,J))
S=Image.new('RGB',(COL*W,-(-len(I)//COL)*(H+12)),'white');d=ImageDraw.Draw(S)
for i,(im,j) in enumerate(zip(I,J)):
    x,y=i%COL*W,i//COL*(H+12);S.paste(im,(x,y+12));d.text((x+2,y),f'{j[0]} {j[1]:.1f}+{j[2]:.1f}',fill='black')
S.save(sys.argv[2],quality=80);print(len(I))
