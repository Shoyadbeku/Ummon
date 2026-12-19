import sys,json,subprocess,os,concurrent.futures as cf
from PIL import Image,ImageDraw
id=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 40
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','media')
j=json.load(open(f'{B}/formats/{id}.json'))
labs=[o['label'] for o in j['opts'] if o.get('kind')=='video-only' and o.get('ext')=='mp4' and 'AV1' not in o['label']]
lab=[l for l in labs if l.startswith('360p')] or [l for l in labs if l.startswith('480p')] or labs[-1:]
url=f"http://127.0.0.1:8765/{id}/{lab[0]}"
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',url],capture_output=True,text=True).stdout.strip())
os.makedirs(f'{B}/cs/{id}',exist_ok=True)
ts=[dur*(i+0.5)/n for i in range(n)]
def grab(t):
    out=f'{B}/cs/{id}/{int(t):05d}.jpg'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',url,'-frames:v','1','-vf','scale=240:-2',out],timeout=120)
    return t,out
with cf.ThreadPoolExecutor(6) as ex: res=list(ex.map(grab,ts))
ims=[(t,Image.open(o)) for t,o in res if os.path.exists(o)]
w,h=ims[0][1].size; cols=8; rows=(len(ims)+cols-1)//cols
sheet=Image.new('RGB',(cols*w,rows*(h+16)),'black'); d=ImageDraw.Draw(sheet)
for i,(t,im) in enumerate(ims):
    x,y=(i%cols)*w,(i//cols)*(h+16); sheet.paste(im,(x,y+16)); d.text((x+3,y+2),f'{int(t)//60}:{int(t)%60:02d} ({int(t)})',fill='yellow')
sheet.save(f'{B}/cs/{id}.jpg',quality=80); print(id,lab[0],dur,len(ims))
