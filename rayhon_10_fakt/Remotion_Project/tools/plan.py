from edl import *
import json
sh=[]
st=[T(e[0]) for e in E]
for k,e in enumerate(E):
    t0=st[k]; t1=st[k+1] if k+1<len(E) else END
    d=round(t1-t0,2); src=e[1]
    if isinstance(src,list): cl=[{'s':a,'in':b} for a,b in src]
    elif src in 'GI': cl=[]
    else: cl=[{'s':src,'in':e[2]}]
    sh.append({'k':k,'spec':e[0],'t':t0,'d':d,'c':cl})
for s in sh:
    f='!' if s['d']<1.1 or (s['d']>6.6 and s['c']) else ' '
    print(f,s['k'],s['spec'],s['t'],s['d'],[c['s'] for c in s['c']])
json.dump(sh,open('shots.json','w'),ensure_ascii=False)
