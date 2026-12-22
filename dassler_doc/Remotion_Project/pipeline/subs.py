import json,re
sil=json.load(open('../../sil.json'));R=[l.rstrip('\n').split('\t') for l in open('script.tsv')]
R=[[float(a),float(b),x] for a,b,x in R]
for r in R:                       # snap cue starts to the end of the real pause
    c=min(sil,key=lambda s:abs(s[1]-r[0]))
    if abs(c[1]-r[0])<.65: r[0]=round(max(0,c[1]-.05),2)
def chunks(t):
    if len(t)<=76:return [t]
    k=round(len(t)/60) or 1;k=max(2,k);out=[];ws=t.split(' ');goal=len(t)/k;cur=''
    for i,w in enumerate(ws):
        cur=(cur+' '+w).strip();rest=len(' '.join(ws[i+1:]))
        if len(out)<k-1 and rest>14 and ((re.search(r'[,:;—?]$',cur) and len(cur)>goal*.6) or len(cur)>=goal*1.05): out.append(cur);cur=''
    if cur:out.append(cur)
    return out
C=[]
for i,(a,b,x) in enumerate(R):
    if i+1<len(R): b=min(b+.15,R[i+1][0]-.02)
    ch=chunks(x);T=sum(map(len,ch));t=a
    for j,c in enumerate(ch):
        e=t+(b-a)*len(c)/T
        if j<len(ch)-1:
            cand=[s for s in sil if abs(s[1]-e)<.8]      # prefer a real pause
            if cand: e=min(cand,key=lambda s:abs(s[1]-e))[1]-.03
        C.append((round(t,2),round(min(e,b),2),c));t=e
def wrap(c):
    if len(c)<=44:return c
    w=c.split(' ');k=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:]))));return ' '.join(w[:k])+'\n'+' '.join(w[k:])
f=lambda x,s=',':f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d}{s}{int(round(x%1*1000))%1000:03d}"
open('Subtitles.srt','w').write(''.join(f"{i}\n{f(a)} --> {f(b)}\n{wrap(c)}\n\n" for i,(a,b,c) in enumerate(C,1)))
g=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Inter,50,&H00FFFFFF,&H00FFFFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,3.4,1.5,2,200,200,72,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
# lift cues that would cover a caption burned into the source clip
CAP=[(37.4,39.4),(47.1,50.7),(90.1,92.4)]
up=lambda a,b:230 if any(min(b,y)-max(a,x)>.8 for x,y in CAP) else 0
open('subs.ass','w').write(H+''.join("Dialogue: 0,%s,%s,D,,0,0,%d,,{\\fad(110,70)\\fscx94\\fscy94\\t(0,130,\\fscx100\\fscy100)}%s\n"%(g(a),g(b),up(a,b),wrap(c).replace('\n','\\N')) for a,b,c in C))
print(len(C),"cues; min",min((round(b-a,2),c) for a,b,c in C)[:2],"cps max",max((round(len(c)/(b-a),1),c) for a,b,c in C)); assert all(x[1]<=y[0]+.01 for x,y in zip(C,C[1:]))
