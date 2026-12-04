# usage: python3 snapdl.py <youtube_id> <outfile.mp4>   — downloads best available via snapyt.app
import sys,re,html,subprocess,json,os
vid,out=sys.argv[1],sys.argv[2]
url=f"https://www.youtube.com/watch?v={vid}"
r=subprocess.run(["bash",os.path.join(os.path.dirname(os.path.abspath(__file__)),"snap.sh"),url],capture_output=True,text=True).stdout
red=json.loads(r)["data"]["redirect"]
J=os.path.join(os.path.dirname(os.path.abspath(__file__)),"cj.txt")
p=subprocess.run(["curl","-s","-b",J,"-c",J,"-A","Mozilla/5.0","-m","90",red],capture_output=True,text=True).stdout
opts=[]
for m in re.finditer(r'<option ([^>]*data-kind="[^"]+"[^>]*)>',p):
    a=dict((k,html.unescape(v)) for k,v in re.findall(r'data-([a-z]+)="([^"]*)"',m.group(1)))
    opts.append(a)
def h(a):
    m=re.search(r'(\d+)p',a.get('label',''));return int(m.group(1)) if m else 0
va=[o for o in opts if o['kind']=='video+audio']
vo=[o for o in opts if o['kind']=='video-only' and o.get('ext')=='mp4' and h(o)<=1080]
au=[o for o in opts if o['kind']=='audio-only' and o.get('ext')=='m4a']
def get(o,fn):
    subprocess.run(["curl","-sL","-b",J,"-c",J,"-A","Mozilla/5.0","-m","1200","-H","Referer: "+red,"-o",fn,o['force']],check=True)
    return os.path.getsize(fn)
best_vo=max(vo,key=h) if vo else None
best_va=max(va,key=h) if va else None
if best_vo and (not best_va or h(best_vo)>h(best_va)) and au:
    print("video-only",best_vo['label'],"+",au[0]['label'],flush=True)
    s1=get(best_vo,out+".v.mp4"); s2=get(max(au,key=lambda o:int(o.get('bytes') or 0)),out+".a.m4a")
    print("sizes",s1,s2)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out+".v.mp4","-i",out+".a.m4a","-c","copy",out],check=True)
    os.remove(out+".v.mp4");os.remove(out+".a.m4a")
else:
    print("muxed",best_va['label'],flush=True); get(best_va,out)
print(subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height:format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout)
