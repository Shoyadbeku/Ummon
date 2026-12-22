import sys,glob,json,subprocess
from PIL import Image,ImageDraw
pre,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
S=json.load(open('../rp/src/storyboard.json'))['shots'];F=sorted(glob.glob(f'{pre}_s*.jpeg'))[a:b];n=5
im=Image.new('RGB',(n*384,((len(F)+n-1)//n)*232))
for i,f in enumerate(F):
    k=int(f[-8:-5]);s=S[k];p=Image.open(f).resize((384,216));x,y=(i%n)*384,(i//n)*232;im.paste(p,(x,y+16));ImageDraw.Draw(im).text((x+3,y+2),f"{k} {s['t0']} {s['src']} {s['why'][:42]}",fill=(255,255,0))
im.save(out,quality=88)
