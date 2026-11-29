#!/usr/bin/env python3
"""shots.txt + captions.tsv -> src/generated/*.json  (mavjud bo'lmagan media uchun zaxira bilan)"""
import json, os, re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END=629.52
shots=[]
for ln in open(f"{ROOT}/data/shots.txt"):
    if not ln.strip() or ln.startswith('#'): continue
    p=ln.split(); shots.append({"s":float(p[0]),"src":p[1],"f":p[2] if len(p)>2 else ""})
for i,s in enumerate(shots): s["e"]=shots[i+1]["s"] if i+1<len(shots) else END
FALL=[x for x in os.listdir(f"{ROOT}/public/clips")] if os.path.isdir(f"{ROOT}/public/clips") else []
used={s["src"] for s in shots}
spare=[f for f in FALL if f"mk:{f[2:-4]}" not in used]
out=[]; miss=[]
for s in shots:
    src=s["src"]
    if src.startswith("mk:"):
        fn=f"mk{src[3:]}.mp4"
        if not os.path.exists(f"{ROOT}/public/clips/{fn}"): miss.append(src); src=("fb:"+spare.pop(0)) if spare else "gfx:dark"
        else: src="clips/"+fn
    elif src.startswith("wm:"):
        fn=f"{src[3:]}.jpg"
        if not os.path.exists(f"{ROOT}/public/photos/{fn}"): miss.append(src); src=("fb:"+spare.pop(0)) if spare else "gfx:dark"
        else: src="photos/"+fn
    if src.startswith("fb:"): src="clips/"+src[3:]
    kind="photo" if src.startswith("photos/") else "video" if src.startswith("clips/") else "gfx"
    out.append({"s":s["s"],"e":round(s["e"],3),"src":src,"kind":kind,"warm":"w" in s["f"],"bw":"b" in s["f"],"cold":"c" in s["f"]})
TR=["zoom","whip","flash","glitch","dip","zoom","flash","whip"]
MV=["in","panR","out","tiltUp","panL","in","out","tiltDown","panR","panL"]
for i,o in enumerate(out):
    o["tr"]="flash" if i==0 else TR[(i*3+1)%len(TR)]
    o["mv"]=MV[(i*7+2)%len(MV)]
    o["i"]=i
json.dump(out,open(f"{ROOT}/src/generated/shots.json","w"))
print(len(out),"shots; fallbacks:",miss)
# captions -> chunks
KEY=set("qo'rg'oshin niqob niqoblar o'lik o'lgan jasad jasadlar sir sirli signal kapsula kapsulalar pul pullar radiatsiya zahar nazariya jinoyat jumboq dahshatli tepalik tepaligi o'zga sayyoraliklar politsiya".split())
def norm(w): return re.sub(r"[^\w']","",w.lower().replace("’","'"))
rows=json.load(open(f"{ROOT}/data/captions.json"))
chunks=[]
for a,b,t in rows:
    words=t.split()
    groups=[];cur=[]
    for w in words:
        cur.append(w)
        if len(" ".join(cur))>=15 or len(cur)>=3 or re.search(r"[.,:;?!—»]$",w):
            groups.append(cur);cur=[]
    if cur:
        if groups and len(cur)==1 and len(groups[-1])<3: groups[-1]+=cur
        else: groups.append(cur)
    weights=[len(" ".join(g))+ (4 if re.search(r"[.?!:]$",g[-1]) else 1) for g in groups]
    tot=sum(weights); t0=a
    for g,wt in zip(groups,weights):
        d=(b-a)*wt/tot
        chunks.append({"s":round(t0,3),"e":round(t0+d,3),"w":[{"t":w,"k":(norm(w) in KEY or bool(re.search(r"\d",w)))} for w in g]})
        t0+=d
json.dump(chunks,open(f"{ROOT}/src/generated/captions.json","w"),ensure_ascii=False)
print(len(chunks),"caption chunks")
