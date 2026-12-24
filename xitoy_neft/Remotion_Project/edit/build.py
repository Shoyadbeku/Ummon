"""edit.py -> src/scenes.json va public/clips/*.mp4  (python3 edit/build.py [DL_PAPKA])"""
import json,os,re,subprocess,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D); sys.path.insert(0,D)
from edit import E,END; from sources import S
DL=sys.argv[1] if len(sys.argv)>1 else R+'/../raw'
def uz(o):
    if isinstance(o,str): return re.sub(r"(?<=[OoGg])'(?=\w)","‘",o).replace("'","’").replace('"Ch','“Ch').replace('" z','” z').replace('"Mal','“Mal').replace('si"','si”')
    if isinstance(o,list): return [uz(x) for x in o]
    if isinstance(o,dict): return {k:(v if k in('from','to','d','file','k','hi','hi2','col') else uz(v)) for k,v in o.items()}
    return o
E.sort(key=lambda x:x['t']); out=[]; jobs=[]; os.makedirs(R+'/public/clips',exist_ok=True)
for n,s in enumerate(E):
    e=E[n+1]['t'] if n+1<len(E) else END; o={k:v for k,v in s.items() if k not in('src_','i','src') or (k=='src' and s['k'] not in('clip','title'))}; o['e']=e
    if o['k']=='big' and o.get('num') is None: o.pop('num',None)
    if s['k'] in('clip','title') and 'src' in s:
        vid,lab,date,crop=S[s['src']]; dur=e-s['t']+.25
        key=hashlib.md5(f"{vid}{s['i']}{dur:.2f}{crop}v2".encode()).hexdigest()[:8]
        o['file']=f"{s['src']}_{key}.mp4"; o['label']=lab
        if date and s['k']=='clip': o['date']=date
        o['yt']=dict(id=vid,at=s['i']); jobs.append((vid,s['i'],dur,crop,R+'/public/clips/'+o['file']))
    out.append(uz(o))
json.dump(out,open(R+'/src/scenes.json','w'),ensure_ascii=False,indent=0)
G='eq=contrast=1.06:saturation=0.92:gamma=0.98'
def mk(j):
    v,i,d,c,f=j
    if os.path.exists(f): return
    blur="split[a][b];[a]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=sigma=14,eq=brightness=-.16,scale=1920:1080[bg];[b]%s[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2"
    if c=='v': vf=blur%'scale=-2:1080'
    elif c=='43': vf="crop='min(iw,ih*4/3)':ih,"+blur%'scale=-2:1080:flags=lanczos'
    elif c: vf=f"crop=iw*{c[2]}:ih*{c[2]}:iw*{c[0]}:ih*{c[1]},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080"
    else: vf="scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080"
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(i),'-t',f'{d+.1:.2f}','-i',f'{DL}/{v}.mp4','-an','-vf',f'fps=30,{vf},setsar=1,{G},format=yuv420p','-c:v','libx264','-preset','superfast','-crf','18','-g','15','-bf','0','-threads','2',f+'.tmp.mp4'],capture_output=True,text=True)
    if r.returncode or not os.path.exists(f+'.tmp.mp4'): return f'XATO {f} {r.stderr[-200:]}'
    os.rename(f+'.tmp.mp4',f)
keep={os.path.basename(j[4]) for j in jobs}
for x in os.listdir(R+'/public/clips'):
    if x not in keep: os.remove(R+'/public/clips/'+x)
with ThreadPoolExecutor(4) as p:
    for r in p.map(mk,jobs):
        if r: print(r)
short=[(s['t'],round(s['e']-s['t'],1),s['k']) for s in out if s['e']-s['t']<1.1 or (s['e']-s['t']>7 and s['k']=='clip') or s['e']-s['t']>9]
print(len(out),'sahna',len(jobs),'klip',len({j[0] for j in jobs}),'manba; g\'alati:',short)
ch=sorted({re.sub(r'^(Manba|Arxiv): | / YouTube$','',o['label']) for o in out if o.get('label')},key=str.lower)
json.dump(uz(ch+['Sarlavhalar: IEA, Reuters / The Standard, Semafor, Fortune','The National, CFR, CREA / GEM, Atlantic Council, Columbia CGEP','Ma\'lumot: EIA / FRED. Xarita: Natural Earth','Musiqa: Kevin MacLeod (incompetech.com), CC BY 4.0']),open(R+'/src/credits.json','w'),ensure_ascii=False)
seen={}
for s in out:
    if 'yt' in s:
        y=s['yt']; k=y['id']
        for a,b,t in seen.get(k,[]):
            if y['at']<b-.3 and y['at']+s['e']-s['t']>a+.3: print('takror',k,y['at'],s['t'],'~',t)
        seen.setdefault(k,[]).append((y['at'],y['at']+s['e']-s['t'],s['t']))
