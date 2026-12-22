"""Timestamped storyboard for choosing segments by eye. Usage: board.py <research_dir> <out.jpg> alias[:from-to] ... (N frames each, env N)"""
import json,sys,os,pathlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
D=pathlib.Path(sys.argv[1]);CH=json.load(open(pathlib.Path(__file__).with_name('sources.json')));N=int(os.environ.get('N',40));W,H=184,104;COL=10;J=[]
for a in sys.argv[3:]:
    a,_,r=a.partition(':');f=D/'yt'/f'{CH[a][0]}.mp4';T=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
    x,y=map(float,r.split('-')) if r else (T*.01,T*.98)
    J+=[(a,f,x+(y-x)*i/(N-1)) for i in range(N)]
def g(j):
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-skip_loop_filter','all','-ss',f'{j[2]:.2f}','-i',str(j[1]),'-frames:v','1','-vf',f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    return Image.frombytes('RGB',(W,H),b) if len(b)==W*H*3 else Image.new('RGB',(W,H))
with ThreadPoolExecutor(5) as e:I=list(e.map(g,J))
S=Image.new('RGB',(COL*W,-(-len(I)//COL)*(H+12)),'white');d=ImageDraw.Draw(S)
for i,(im,j) in enumerate(zip(I,J)):
    x,y=i%COL*W,i//COL*(H+12);S.paste(im,(x,y+12));d.text((x+2,y),f'{j[0]} {j[2]:.1f}',fill='black')
S.save(sys.argv[2],quality=80)
