"""So'z vaqtlaridan (data/words.json) -> deliverables/Subtitles.srt va data/subs.ass"""
import json,re
W=json.load(open('data/words.json'));cues=[];sent=[]
bad=lambda a,b: bool(re.match(r'^[\d.,]+$',a) or a.endswith('-yil') or a in('minus','eng','juda','bir','va','har','ming','milliard') and True)
def split(s):
    """gapni <=43 belgili, muvozanatli bo'laklarga bo'lish"""
    n=len(s);best={0:(0,None)};L=lambda i,j:len(' '.join(w[0] for w in s[i:j]))
    for j in range(1,n+1):
        for i in range(j-1,-1,-1):
            l=L(i,j)
            if l>43 and j-i>1: break
            if i not in best: continue
            c=best[i][0]+25+((l-34)/6)**2
            if j<n:
                a=s[j-1][0]
                if a[-1]==',': c-=22
                elif bad(a,s[j][0]): c+=60
                if s[j][1]-s[j-1][2]>.35: c-=12
            if j not in best or c<best[j][0]: best[j]=(c,i)
    out=[];j=n
    while j: i=best[j][1];out.append(s[i:j]);j=i
    return out[::-1]
for w in W:
    sent.append(w)
    if w[0][-1] in '.?!:':
        cues+=[[c[0][1],c[-1][2],' '.join(x[0] for x in c)] for c in split(sent)];sent=[]
assert not sent
for i,c in enumerate(cues):
    n=cues[i+1][0] if i+1<len(cues) else 521.6
    c[0]=max(0,c[0]-.05);c[1]=min(max(c[1]+.25,c[0]+1.0),n-.05)
f=lambda t:'%02d:%02d:%02d,%03d'%((ms:=round(t*1000))//3600000,ms//60000%60,ms//1000%60,ms%1000)
open('deliverables/Subtitles.srt','w').write('\n'.join(f"{i+1}\n{f(a)} --> {f(b)}\n{t}\n" for i,(a,b,t) in enumerate(cues)))
h=lambda t:'%d:%02d:%02d.%02d'%((cs:=round(t*100))//360000,cs//6000%60,cs//100%60,cs%100)
head=open('data/subs.ass').read().split('Dialogue:')[0].replace('Condensed,56,','Condensed,70,').replace('60,60,46,1','60,60,40,1')
# Oq hujjat ustidagi satrlar to'q fonli uslubda (B)
if 'Style: B,' not in head: head=head.replace('[Events]','Style: B,Barlow Condensed,70,&H00F2FAFF,&H00FFFFFF,&H14100810,&H14100810,-1,0,0,0,100,100,0.6,0,3,12,0,2,60,60,40,1\n[Events]')
st=lambda a,b:'B' if any(a<y and b>x for x,y in((347.8,351.9),(393.4,398.7))) else 'D'
open('data/subs.ass','w').write(head+''.join(f"Dialogue: 0,{h(a)},{h(b)},{st(a,b)},,0,0,0,,{{\\fad(60,40)}}{t}\n" for a,b,t in cues))
assert ' '.join(c[2] for c in cues).split()==open('data/canon.txt').read().split(), 'matn mos emas'
assert all(cues[i][1]<=cues[i+1][0]+.001 for i in range(len(cues)-1))
print(len(cues),'cue; eng uzun',max(len(c[2]) for c in cues),'eng qisqa s',round(min(b-a for a,b,_ in cues),2),'; max belgi/s',round(max(len(t)/(b-a) for a,b,t in cues),1))
