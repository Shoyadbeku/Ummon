"""Kliplardan nazorat varagi: python3 edit/sheet.py chiqish_papka"""
import json,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=sys.argv[1]; os.makedirs(O,exist_ok=True)
sc=[s for s in json.load(open(R+'/src/scenes.json')) if s.get('file')]
def g(s):
    im=[]
    for p in(.04,.94):
        r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f"{(s['e']-s['t'])*p:.2f}",'-i',f"{R}/public/clips/{s['file']}",'-frames:v','1','-vf','scale=240:135','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        im.append(Image.frombytes('RGB',(240,135),r) if len(r)==97200 else Image.new('RGB',(240,135),'red'))
    return im
if len(sys.argv)>2: sc=[s for s in sc if os.path.getmtime(R+'/public/clips/'+s['file'])>os.path.getmtime(sys.argv[2])]
with ThreadPoolExecutor(4) as p: A=list(p.map(g,sc))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for k in range(0,len(sc),52):
    S=Image.new('RGB',(1920,13*157)); d=ImageDraw.Draw(S)
    for j,(s,im) in enumerate(zip(sc[k:k+52],A[k:k+52])):
        x,y=j%4*480,j//4*157; S.paste(im[0],(x,y+20)); S.paste(im[1],(x+240,y+20)); d.text((x+4,y+2),f"{s['t']} {s['file'].split('_')[0]} | {s.get('big') or s.get('txt') or ''}",fill='yellow',font=f)
    S.save(f'{O}/k{k//52}.jpg',quality=80)
