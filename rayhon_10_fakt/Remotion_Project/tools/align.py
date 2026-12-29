import json,glob,re,difflib
W=[]
for f in sorted(glob.glob('a/c*.json')): W+=json.load(open(f))
k2=json.load(open('a/k2.json'))
W+=[(a,b,w.strip()) for a,b,w in k2 if 399.5<=a<411.06]
W.sort(key=lambda x:x[0])
n1='nol bir ikki uch tort besh olti yetti sakkiz toqqiz'.split();n10='_ on yigirma ottiz qirq ellik'.split()
def num(n):
    o=[]
    if n>=1000: o+=([n1[n//1000]] if n//1000>1 else ['bir'])+['ming']; n%=1000
    if n>=100: o+=[n1[n//100],'yuz']; n%=100
    if n>=10: o+=[n10[n//10] if n//10<6 else {7:'yetmish',8:'sakson'}[n//10]]; n%=10
    if n: o+=[n1[n]]
    return ''.join(o)
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower().replace('ʻ',''))
rec='';ri=[]
for a,b,w in W:
    q=norm(w)
    for k,c in enumerate(q): rec+=c; ri.append(a+(b-a)*k/len(q))
L=[l.strip() for l in open('a/script.txt') if l.strip()]
ref='';rp=[];toks=[]
for li,l in enumerate(L):
    for t in l.split():
        q=norm(re.sub(r'\d+',lambda m:num(int(m.group())),t)) 
        toks.append([li,t,len(ref),len(q)]); ref+=q
sm=difflib.SequenceMatcher(None,ref,rec,autojunk=False)
m={}
for a,b,n in sm.get_matching_blocks():
    for k in range(n): m[a+k]=ri[b+k]
print('matched',len(m)/len(ref))
out=[]
for li,t,p,n in toks:
    c=[m[i] for i in range(p,p+n) if i in m]
    out.append([li,t,c[0] if c and (p in m or p+1 in m) else (c[0] if c else None),len(c)/max(n,1)])
# interpolate, monotone
last=0
for i,o in enumerate(out):
    if o[2] is None:
        j=next((k for k in range(i+1,len(out)) if out[k][2] is not None),None); o[2]=(last+out[j][2])/2 if j else last+.2
        if o[1] not in '—': print('interp',o)
    if o[2]<last: o[2]=last+.02
    last=o[2]
S=[]
for li,l in enumerate(L):
    w=[[o[1],round(o[2],2)] for o in out if o[0]==li]; S.append({'i':li,'t':w[0][1],'text':l,'w':w})
json.dump(S,open('a/sent.json','w'),ensure_ascii=False,indent=0)
for s in S: print(s['i'],s['t'],s['text'][:70])
