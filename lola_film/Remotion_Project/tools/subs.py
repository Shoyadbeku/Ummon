"""sent.json -> Subtitles.srt va subs.ass (so'zma-so'z yoritiladigan). python3 tools/subs.py <srt> <ass>"""
import json,sys,os
S=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../src/data/sent.json'));C=[]
for i,s in enumerate(S):
    end=min(s['e']+.12,S[i+1]['s']-.02 if i+1<len(S) else 1e9);cur=[];L=0
    W=[[a,float(b),float(c)] for a,b,c in s['w']];T=sum(len(a[0])+1 for a in W);n=max(1,-(-T//46));goal=T/n;ch=[]
    for a in W:
        cur.append(a);L+=len(a[0])+1
        if L>=goal*.9 or (L>goal*.62 and a[0][-1] in ',;:—'):ch.append(cur);cur=[];L=0
    if cur:
        if ch and (L<9 or cur[-1][2]-cur[0][1]<.75):ch[-1]+=cur
        else:ch.append(cur)
    for k,c in enumerate(ch):
        e=ch[k+1][0][1] if k+1<len(ch) else max(end,c[-1][1]+.2) if i+1==len(S) else end
        C.append([c[0][1],e,c])
for a,b in zip(C,C[1:]):a[1]=min(a[1],b[0]-.001)
def ts(t,ass=0):
    if ass:t=int(round(t*100));return f'{t//360000}:{t//6000%60:02d}:{t//100%60:02d}.{t%100:02d}'
    t=int(round(t*1000));return f'{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d},{t%1000:03d}'
j=lambda c:' '.join(a[0] for a in c)
open(sys.argv[1],'w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{j(c)}\n' for i,(a,b,c) in enumerate(C)))
o=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080','WrapStyle: 2','ScaledBorderAndShadow: yes','','[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding','Style: S,MontserratX,62,&H00FFFFFF,&H00FFFFFF,&H00120A08,&H90000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,86,1','','[Events]','Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
for a,b,c in C:
    for k,x in enumerate(c):
        s=a if k==0 else x[1];e=c[k+1][1] if k+1<len(c) else b
        if e-s<.01:continue
        o.append(f'Dialogue: 0,{ts(s,1)},{ts(e,1)},S,,0,0,0,,'+' '.join((r'{\c&H3DC8FF&}'+y[0]+r'{\c&HFFFFFF&}') if m==k else y[0] for m,y in enumerate(c)))
open(sys.argv[2],'w').write('\n'.join(o)+'\n');print(len(C),'titr, eng uzuni',max(len(j(c[2])) for c in C),'belgi; eng qisqa',round(min(b-a for a,b,_ in C),2),'s')
