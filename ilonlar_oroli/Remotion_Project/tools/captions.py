"""Subtitles.srt + animated, word-highlighted ASS from the corrected transcript."""
C=[l.rstrip('\n').split('|') for l in open('tools/transcript_uz.txt') if l.strip()]
def ts(t,srt):
    n=round(t*(1000 if srt else 100)); b=1000 if srt else 100; h,r=divmod(n,3600*b); m,r=divmod(r,60*b); s,f=divmod(r,b)
    return f"{h:02}:{m:02}:{s:02},{f:03}" if srt else f"{h}:{m:02}:{s:02}.{f:02}"
def two(ws):
    n=sum(map(len,ws))+len(ws)-1
    if n<=46: return None
    k=min(range(1,len(ws)),key=lambda i:abs(len(' '.join(ws[:i]))-len(' '.join(ws[i:])))); return k
with open('Subtitles.srt','w') as f:
    for i,(a,b,t) in enumerate(C,1):
        ws=t.split();k=two(ws);f.write(f"{i}\n{ts(float(a),1)} --> {ts(float(b),1)}\n{t if not k else ' '.join(ws[:k])+chr(10)+' '.join(ws[k:])}\n\n")
o=open('captions.ass','w')
o.write("""[Script Info]
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Inter,54,&H00FFFFFF,&H00FFFFFF,&H00100A04,&H90000000,-1,0,0,0,100,100,0,0,1,4,2,2,120,120,84,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
for a,b,t in C:
    a,b=float(a),float(b);ws=t.split();k=two(ws);w=[len(x)+(3 if x[-1] in ',.;?' else 1.2) for x in ws];S=sum(w);c=a
    for i in range(len(ws)):
        e=b if i==len(ws)-1 else c+(b-a)*w[i]/S; L=[]
        for j,x in enumerate(ws): L.append(('\\N' if j==k else '')+(('{\\c&H4AC4FF&}'+x+'{\\c&HFFFFFF&}') if j==i else x))
        L=' '.join(L).replace(' \\N','\\N'); an='{\\fad(90,0)\\fscx94\\fscy94\\t(0,110,\\fscx100\\fscy100)}' if i==0 else ''
        o.write(f"Dialogue: 0,{ts(c,0)},{ts(e,0)},C,,0,0,0,,{an}{L}\n"); c=e
