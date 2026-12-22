"""Contact sheet: start | middle | end of each clip, next to the verified reference frame. Usage: clip_sheet.py <research_dir> <out.jpg> shotIds..."""
import json,sys,pathlib,subprocess
from PIL import Image,ImageDraw
D=pathlib.Path(sys.argv[1]);R=pathlib.Path(__file__).resolve().parents[1];C=json.load(open(R/'tools/clips.json'));CH=json.load(open(R/'tools/sources.json'));tl={s['id']:s for s in json.load(open(R/'src/data/timeline.json'))['shots']}
ids=sys.argv[3:];cols=3;W,H=150,84;S=Image.new('RGB',(cols*(4*W+10),-(-len(ids)//cols)*(H+16)),'white');dr=ImageDraw.Draw(S)
def grab(a):
    k,q=a;c=C[k];cr=c.get('crop');v=(f"crop=iw*{cr[2]-cr[0]}:ih*{cr[3]-cr[1]}:iw*{cr[0]}:ih*{cr[1]}," if cr else '')+f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2'
    return subprocess.run(['ffmpeg','-v','error','-threads','1','-skip_loop_filter','all','-ss',f"{c['in']+c['dur']*q:.2f}",'-i',str(D/'yt'/f"{CH[c['alias']][0]}.mp4"),'-frames:v','1','-vf',v,'-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
from concurrent.futures import ThreadPoolExecutor
Q=(.04,.5,.96);J=[(k,q) for k in ids for q in Q]
with ThreadPoolExecutor(4) as e:G=dict(zip(J,e.map(grab,J)))
for i,k in enumerate(ids):
    x0=(i%cols)*(4*W+10);y=(i//cols)*(H+16);a,n=tl[k]['tok'].split(':');dr.text((x0+3,y+2),f"{k} {tl[k]['tok']} t={tl[k]['start']:.0f} in={C[k]['in']} s={C[k].get('score')}",fill='black')
    r=D/'fr'/f'{CH[a][0]}_{n}.jpg';S.paste(Image.open(r).convert('RGB').resize((W,H)),(x0,y+15))
    for j,q in enumerate(Q):
        b=G[k,q]
        if len(b)==W*H*3:S.paste(Image.frombytes('RGB',(W,H),b),(x0+(j+1)*W,y+15))
S.save(sys.argv[2],quality=80)
