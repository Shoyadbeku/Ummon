"""Kesilgan kliplar varag'i: boshi/o'rtasi/oxiri + ichki kesimlar. python3 clip_sheet.py <chiqish prefiksi>"""
import json,os,subprocess,sys,re,concurrent.futures as F
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__));S=[s for s in json.load(open(H+'/../src/data/shots.json')) if s['k']=='clip'];n=lambda s:f"{H}/../public/clips/{s['src']}_{int(s['at']*10+1e-6)}.mp4"
def g(s):
    d=s['d']/30;r=[]
    for t in(.05,d/2,d+.15):
        b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',n(s),'-frames:v','1','-vf','scale=212:120:force_original_aspect_ratio=decrease,pad=212:120:-1:-1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        r.append(Image.frombytes('RGB',(212,120),b) if len(b)==76320 else Image.new('RGB',(212,120),'red'))
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',n(s),'-vf',"scale=160:-2,select='gt(scene,.3)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
    return s,r,[round(float(x),1) for x in re.findall(r'pts_time:([\d.]+)',e) if .1<float(x)<d+.2]
with F.ThreadPoolExecutor(4) as e:R=list(e.map(g,S))
c=Image.new('RGB',(3*650,-(-len(R)//3)*140))
for i,(s,r,k) in enumerate(R):
    x,y=i%3*650,i//3*140
    for j,q in enumerate(r):c.paste(q,(x+j*213,y+18))
    ImageDraw.Draw(c).text((x+2,y+3),f"#{s['i']} t{s['t']} {s['src']}@{s['at']} d{s['d']/30:.1f} {s.get('txt','')[:22]} KESIM:{k}".encode('latin-1','replace').decode('latin-1'),fill='yellow' if not k else 'orange')
h=c.height//2//140*140;c.crop((0,0,c.width,h)).save(sys.argv[1]+'1.jpg');c.crop((0,h,c.width,c.height)).save(sys.argv[1]+'2.jpg')
