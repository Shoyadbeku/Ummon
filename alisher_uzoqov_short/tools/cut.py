import json,os,subprocess,sys,concurrent.futures as cf
S=os.path.dirname(os.path.abspath(__file__)); F=f'{S}/../media/formats'
OUT='/home/user/Ummon/alisher_uzoqov_short/public/clips'
def best(id):
    j=json.load(open(f'{F}/{id}.json')); ok={l for l,n,o in j.get('probe',[]) if o}
    for pref in ['1080p MP4','1080p50 MP4','1080p60 MP4','720p MP4','720p50 MP4','720p60 MP4','1080p WEBM','1080p50 WEBM','1080p60 WEBM','720p WEBM','480p MP4']:
        if pref in ok: return pref
    return sorted(ok)[0]
def cut(c):
    name,id,ss,d=c; out=f'{OUT}/{name}.mp4'
    if os.path.exists(out) and os.path.getsize(out)>10000: return name,'exists'
    lab=best(id); url=f'http://127.0.0.1:8765/{id}/{lab}'
    for t in range(3):
        r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',url,'-t',str(d),'-an','-vf','scale=-2:1080,fps=30','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-g','15',out],capture_output=True,text=True,timeout=400)
        if r.returncode==0 and os.path.getsize(out)>10000: return name,lab
    return name,'FAIL '+r.stderr[-200:]
cl=json.load(open(f'{S}/clips.json'))
with cf.ThreadPoolExecutor(4) as ex:
    for n,s in ex.map(cut,cl): print(n,s,flush=True)
