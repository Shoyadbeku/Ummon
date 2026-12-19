import json, re
words=[]
for s in json.load(open('tr_v3.json')):
    words += s['words']
rows=[l.rstrip('\n').split('\t') for l in open('script.tsv',encoding='utf-8') if l.strip()]
def chunks(text, maxc=78):
    toks=text.split(' '); out=[]; cur=''
    for t in toks:
        if cur and len(cur)+1+len(t)>maxc: out.append(cur); cur=t
        else: cur=(cur+' '+t).strip()
        # prefer break after punctuation if long enough
        if len(cur)>40 and re.search(r'[,.?!:—]$', cur): out.append(cur); cur=''
    if cur: out.append(cur)
    return out
cues=[]
for t0,t1,text in rows:
    t0=float(t0); t1=float(t1)
    ws=[w for w in words if w['s']>=t0-0.25 and w['e']<=t1+0.35]
    ch=chunks(text)
    total=sum(len(c) for c in ch); acc=0; start=t0
    tl=sum(len(w['w'].strip()) for w in ws) or 1
    for i,c in enumerate(ch):
        acc+=len(c)
        if i==len(ch)-1: end=t1
        else:
            target=acc/total*tl; run=0; end=None
            for w in ws:
                run+=len(w['w'].strip())
                if run>=target: end=w['e']; break
            if end is None or end<=start+0.6: end=start+(t1-t0)*len(c)/total
            end=min(end,t1)
        cues.append({"s":round(start,2),"e":round(end,2),"text":c})
        start=end
def lines(c):
    if len(c)<=42: return c
    toks=c.split(' '); best=None
    for k in range(1,len(toks)):
        a=' '.join(toks[:k]); b=' '.join(toks[k:]); d=abs(len(a)-len(b))
        if best is None or d<best[0]: best=(d,a+'\n'+b)
    return best[1]
def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"
with open('Subtitles.srt','w',encoding='utf-8') as f:
    for i,c in enumerate(cues,1):
        f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{lines(c['text'])}\n\n")
json.dump([dict(c, text=lines(c['text'])) for c in cues], open('../remotion/src/subs.json','w'), ensure_ascii=False, indent=0)
print(len(cues),'cues')
