"""QC: har klipning boshi va oxiridan kadr -> varaqlar. python3 clip_sheet.py <chiqish papkasi> [idx...]"""
import json,os,subprocess,sys,concurrent.futures as F
H=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1];os.makedirs(O,exist_ok=True);only=set(map(int,sys.argv[2:]))
S=[s for s in json.load(open(H+'/../src/data/shots.json')) if s['k']=='clip' and(not only or s['i'] in only)]
def g(s):
    f=f"{H}/../public/clips/{s['src']}_{int(s['at']*10+1e-6)}.mp4";d=s['d']/30;r=[]
    for j,t in enumerate((.05,d*.5,max(.06,d-.1))):
        o=f"{O}/c{s['i']:03d}_{j}.jpg";subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(t),'-i',f,'-frames:v','1','-vf',f"scale=240:136:force_original_aspect_ratio=decrease,pad=240:136:(ow-iw)/2:0,drawtext=text='{s['i']}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black",o]);r.append(o)
    return r
with F.ThreadPoolExecutor(4) as e:L=[x for r in e.map(g,S) for x in r]
for p in range(0,len(L),156):
    q=L[p:p+156];open(O+'/l.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in q))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-i',O+'/l.txt','-vf',f'tile=12x{(len(q)+11)//12}','-frames:v','1','-update','1',f'{O}/S{p//156}.jpg'])
