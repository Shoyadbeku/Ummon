import json,subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
C=json.load(open('clips.json')); names=sys.argv[2].split(',')
def f(n):
    c=C[n]; a=max(0,c['ss']-3)
    e=subprocess.run(['ffmpeg','-hide_banner','-ss',str(a),'-t',str(c['d']+7),'-i','file:'+sys.argv[1]+'/'+c['id']+'.mp4','-an','-vf',"scale=320:-2,select='gt(scene,0.18)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
    return n,c['ss'],c['d'],[round(a+float(x),2) for x in re.findall(r'pts_time:([\d.]+)',e)]
with ThreadPoolExecutor(4) as p:
    for r in p.map(f,names): print(*r)
