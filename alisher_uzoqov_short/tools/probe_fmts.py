import json,sys,os,subprocess,concurrent.futures as cf
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','media','formats')
def chk(u,a,b):
    r=subprocess.run(['curl','-s','-o','/dev/null','-r',f'{a}-{b}','--max-time','30',u,'-w','%{http_code}'],capture_output=True,text=True); return r.stdout=='206'
def probe(id):
    j=json.load(open(f'{B}/{id}.json')); res=[]
    for o in j['opts']:
        if o.get('kind')!='video-only' or not o.get('force'): continue
        n=int(o['bytes']); offs=[int(n*f) for f in (0.3,0.6,0.97)]
        ok=all(chk(o['force'],x,x+99) for x in offs)
        res.append((o['label'],n,ok))
    j['probe']=res; json.dump(j,open(f'{B}/{id}.json','w'),indent=1)
    return id,[f"{l}:{'OK' if ok else '-'}" for l,n,ok in res]
ids=sys.argv[1:]
with cf.ThreadPoolExecutor(4) as ex:
    for id,r in ex.map(probe,ids): print(id,' '.join(r))
