"""Tuzatilgan matnni asl ovozdagi so'z vaqtlariga bog'laydi -> captions.json + Subtitles.srt. python3 captions.py uz.json"""
import json,re,sys,os,difflib
H=os.path.dirname(os.path.abspath(__file__));T=open(H+'/../src/data/matn.txt').read()
asr=[w for x in json.load(open(sys.argv[1])) for w in x['w']]
n=lambda s:re.sub(r"[^a-z0-9]","",s.lower().replace('ş','sh').replace('ç','ch').replace('ı','i').replace('ü','u').replace('ö','o').replace('ə','a').replace('ğ','g').replace('‘',"").replace('’',""))
A='';At=[]
for a,b,w,_ in asr:
    k=n(w)
    for i,c in enumerate(k):A+=c;At.append((a+(b-a)*i/len(k),a+(b-a)*(i+1)/len(k)))
# token: ko'rinadigan matn + aytilgan matn ({...} oldidagi birikma)
tok=[]
for line in T.strip().split('\n'):
    p=0
    for m in re.finditer(r"((?:\d[\d,]*)[^{}\n]{0,24}?|«[^«»{}]*»)\{([^}]*)\}|(\S+)",line):
        tok.append((m[1],m[2]) if m[1] else (m[3],m[3]))
    tok[-1]=tok[-1]+('E',)
B='';own=[]
for i,t in enumerate(tok):
    k=n(t[1]);B+=k;own+=[i]*len(k)
mp={}
for a,b,s in difflib.SequenceMatcher(None,B,A,autojunk=False).get_matching_blocks():
    for j in range(s):mp.setdefault(own[a+j],[]).append(b+j)
W=[];pv=0
for i,t in enumerate(tok):
    q=mp.get(i)
    if q:a,b=At[q[0]][0],At[q[-1]][1]
    else:a=b=None
    W.append([a,b,t[0],len(t)>2])
for i,w in enumerate(W):
    if w[0] is None:w[0]=W[i-1][1];w[1]=next((x[0] for x in W[i+1:] if x[0] is not None),w[0]+.3)
C=[];cur=[]
def flush():
    global cur
    if not cur:return
    L=len(' '.join(x[2] for x in cur));k=-(-L//46);parts=[[]]
    for x in cur:  # uzun gapni teng bo'laklarga bo'lish
        now=len(' '.join(y[2] for y in parts[-1]))
        if parts[-1] and len(parts)<k and now+len(x[2])/2>L/k:parts.append([])
        parts[-1].append(x)
    for q in parts:C.append([q[0][0],q[-1][1],' '.join(x[2] for x in q),[[round(x[0],2),x[2]] for x in q]])
    cur=[]
for i,w in enumerate(W):
    L=len(' '.join(x[2] for x in cur+[w]))
    gap=cur and w[0]-cur[-1][1]>.55
    if gap:flush()
    cur.append(w);L=len(' '.join(x[2] for x in cur))
    if re.search(r'[.?!:]["»]?$',w[2]) and not re.match(r'^\d',w[2]) or w[3] or(re.search(r'[,»]$',w[2]) and L>24):flush()
flush()
# juda qisqa bo'laklarni oldingisiga qo'shish
D=[]
for c in C:
    if D and len(c[2])<12 and c[2]!='Shahzoda.' and c[0]-D[-1][1]<.5 and len(D[-1][2])+len(c[2])<52:D[-1][1]=c[1];D[-1][2]+=' '+c[2];D[-1][3]+=c[3]
    else:D.append(c)
for i,c in enumerate(D):
    nx=D[i+1][0] if i+1<len(D) else 462.85
    c[1]=min(nx-.02,max(c[1]+.25,c[0]+.9))
json.dump([dict(s=round(c[0]*30),e=round(c[1]*30),t=c[2],w=c[3]) for c in D],open(H+'/../src/data/captions.json','w'),ensure_ascii=False)
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,t*1000%1000)
open(H+'/../../Subtitles.srt','w').write('\n'.join(f"{i+1}\n{f(c[0])} --> {f(c[1])}\n{c[2]}\n" for i,c in enumerate(D)))
cps=[len(c[2])/(c[1]-c[0]) for c in D];print(len(D),'subtitr; maks belgi/s',round(max(cps),1),'; eng qisqa',round(min(c[1]-c[0] for c in D),2),'; eng uzun matn',max(len(c[2]) for c in D),'; bog‘lanmagan so‘z',sum(i not in mp for i in range(len(tok))))

# ASS (so'zma-so'z yonadigan subtitr) -> out/subs.ass
t=lambda x:'%d:%02d:%05.2f'%(x//3600,x%3600//60,x%60);os.makedirs(H+'/../out',exist_ok=True)
A="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: L,Montserrat,46,&H00FFFFFF,&H00C9B6BE,&H00120A13,&H8C120A13,-1,0,0,0,100,100,0,0,1,4.5,1.5,2,%d,%d,88,1
Style: R,Montserrat,40,&H00FFFFFF,&H00C9B6BE,&H00120A13,&H8C120A13,-1,0,0,0,100,100,0,0,1,4.5,1.5,2,30,660,88,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""%(60,60)
for c in D:
    x='';p=c[0]
    for i,(a,w) in enumerate(c[3]):
        nx=c[3][i+1][0] if i+1<len(c[3]) else c[1];k=round((nx-p)*100);p+=k/100;x+='{\\k%d}%s '%(max(k,1),w)
    A+=f"Dialogue: 0,{t(c[0])},{t(c[1])},{'R' if c[0]>446 else 'L'},,0,0,0,,{{\\fad(70,50)}}{x.strip()}\n"
open(H+'/../out/subs.ass','w').write(A)
