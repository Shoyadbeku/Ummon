# contact sheet of cut clips: first / middle / last frame of each shot, to verify who is on screen
import json,subprocess,sys;from io import BytesIO;from concurrent.futures import ThreadPoolExecutor;from PIL import Image,ImageDraw
S=[s for s in json.load(open('src/storyboard.json'))['shots'] if s['kind']=='video'];a,b=int(sys.argv[1]),int(sys.argv[2]);S=S[a:b];ids=sys.argv[4:]
if ids:S=[s for s in S if s['id'] in ids]
def g(s):
    d=s['t1']-s['t0'];r=[]
    for t in(.05,d/2,d-.08):
        o=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.2f}','-i',f"public/clips/{s['id']}.mp4",'-frames:v','1','-vf','scale=208:117','-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout
        r.append(Image.open(BytesIO(o)) if o else Image.new('RGB',(208,117),(255,0,0)))
    return r
with ThreadPoolExecutor(4) as e:R=list(e.map(g,S))
C=3;im=Image.new('RGB',(C*632,(len(S)+C-1)//C*131));d=ImageDraw.Draw(im)
for i,(s,r) in enumerate(zip(S,R)):
    x,y=i%C*632,i//C*131
    for j,q in enumerate(r):im.paste(q,(x+j*208,y+13))
    d.text((x,y),f"{s['id']} {s['t0']:.1f} {s['src']} {s['ss']} | {s['why'][:70]}".encode('ascii','replace').decode(),fill=(255,255,0))
im.save(sys.argv[3],quality=82)
