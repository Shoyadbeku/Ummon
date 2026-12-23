"""Word-timed captions from words.json -> Subtitles.srt + subs.ass"""
import json,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open('words.json'));W=D['w'];C=[];cur=[]
def flush():
    global cur
    if cur:C.append([cur[0]['a'],cur[-1]['b'],re.sub(r'(\d)- ',r'\1-',' '.join(w['d'] for w in cur if w['d']))]);cur=[]
for i,w in enumerate(W):
    if cur and w['s']!=cur[-1]['s']:flush()
    cur.append(w);n=len(' '.join(x['d'] for x in cur));rest=' '.join(x['d'] for x in W[i+1:i+30] if x['s']==w['s'])
    if len(rest)<14:continue
    if (re.search(r'[,:;?]$',w['d']) and n>30 and n+len(rest)>62) or n>=50:flush()
flush()
for a,b in zip(C,C[1:]):a[1]=round(min(max(a[1]+.25,a[0]+.9),b[0]-.02),2)
wrap=lambda c:c if len(c)<=44 else (lambda w:(lambda k:' '.join(w[:k])+'\n'+' '.join(w[k:]))(min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:]))))))(c.split(' '))
def f(x):x=round(x*1000);return f"{x//3600000:02d}:{x//60000%60:02d}:{x//1000%60:02d},{x%1000:03d}"
g=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
open('Subtitles.srt','w').write(''.join(f"{i}\n{f(a)} --> {f(b)}\n{wrap(c)}\n\n" for i,(a,b,c) in enumerate(C,1)))
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Inter,48,&H00FFFFFF,&H00FFFFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,3.4,1.5,2,200,200,84,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
# captions move away from text that is already burned into the source clip
HI=[(144.2,146.2,900),(164.9,166.9,310),(396.1,400.5,335),(135,137.4,240)]
def mv(a,b):return next((m for x,y,m in HI if min(b,y)-max(a,x)>.5),0)
open('subs.ass','w').write(H+''.join("Dialogue: 0,%s,%s,D,,0,0,%d,,{\\fad(100,60)}%s\n"%(g(a),g(b),mv(a,b),wrap(c).replace('\n','\\N')) for a,b,c in C))
print(len(C),'cues; shortest',min((round(b-a,2),c) for a,b,c in C),'max cps',max((round(len(c)/(b-a),1),c) for a,b,c in C));assert all(x[1]<=y[0] for x,y in zip(C,C[1:]))
