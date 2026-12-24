"""So'z vaqtlaridan toza SRT: python3 edit/srt.py tok.json chiqish.srt"""
import json,re,sys
T=json.load(open(sys.argv[1]))
FIX=[('neft shokka kelayotganini','neft shoki kelayotganini'),('avia reyslar','aviareyslar'),('ogohlantirar.','ogohlantirardi.'),(r"o'n uch minglab","o'n minglab"),('zulmat kechuvmishi',"zulmatga cho'kishi"),("yetib keladi. keladi.","yetib keladi."),('futyorslari','fyucherslari'),('boshidayga','boshidagiga'),(r'si jinpin|si zinpin|sidzinpin|singpin',"Si Szinpin"),("neft cho'kidan","neft shokidan"),('hisob kitob','hisob-kitob'),("n qilganini bo'lak bo'lak",'nima qilganini bo‘lak-bo‘lak'),("bo'lak bo'lak","bo'lak-bo'lak"),('aql bovar qilmas','aql bovar qilmas'),('butun gullay qulashdan',"butunlay qulashdan"),('eron urishi','eron urushi'),("yopib qo'yganda","yopib qo'yganda"),("bor yog'i","bor-yo'g'i"),("bor yo'g'i","bor-yo'g'i"),('kun kuniga','kuniga'),("bog'ozi","bo'g'ozi"),("xurmuz|xo'rmuz|xormuz","Hurmuz"),('petraline',"Petroline"),('sharq g.arb quvur',"Sharq-G'arb quvur"),('abu dabi','Abu-Dabi'),('chuqurlik likdagi','chuqurlikdagi'),('sekin asta','sekin-asta'),('favqulodda','favqulodda'),('keplar',"Kpler"),('hayratdan yoqqa ushlashga','hayratdan yoqa ushlashga'),('tarix dagi','tarixdagi'),(r'biri\.{3,}','biri.'),("qo'ygan \\.i shundaki","qo'ygan. Gap shundaki"),('tort manba',"to'rt manba"),('shiaomi su yetti',"Xiaomi SU7"),('qatnay boshlashdi','qatnay boshlashdi'),('foiz ga','foizga'),("yillar davomida dagi","yillar davomidagi"),('ellik dan','ellikdan'),("g'oyib","g'oyib"),("ko'cha o'tarilib tushadi","ko'tarilib tushadi"),("bir butun o'ndan to'rt",'1,4'),("bir butun to'rt",'1,4'),('zaxiralarni qo.shganidan',"zaxiralarini qo'shganidan"),('manhiyat tini','Manhetten'),('barrel dan','barreldan'),('baril','barrel'),("yasha oladi","yashay oladi"),("o'n yigirma kun","o'n-yigirma kun"),('yon berishga','yon berishga'),('manhetdan','Manhettendan'),('nekt ummonini','neft ummonini'),('atlantik council',"Atlantic Council"),('kunlun','Kunlun'),('maxfiy qiroli','maxfiy quroli'),('renminbi','renminbi'),('savdo sotiq','savdo-sotiq'),('aqsh dollarni','AQSH dollarini'),('valyuta tasdi','valyutasida'),('puchga ega','kuchga ega'),("qo'llab quvvatlaydi","qo'llab-quvvatlaydi"),("cho'kidan qanday","shokidan qanday"),('ehtimoli oxirgi','ehtimol oxirgi'),('zaxiralarni qayta',"zaxiralarini qayta"),("yumshoq kuch o'yina","yumshoq kuch o'yini"),('taqiqa aynan','taqiq aynan'),('eng bittasi tayvan','eng kattasi: Tayvan'),('malaka(?=\\W)','Malakka'),('malakani','Malakkani'),("musiqa ming mil yaqinlashmasdan","Xitoyga ming mil yaqinlashmasdan"),('turib xitoyni','turib uni'),("to'zatdan","to'satdan"),("importizda",'importsiz'),('importsizda','importsiz'),('imkoniyati bo.lgani uchun, ham aqsh va tayvanga malakka',"imkoniyati bo'lgani uchun, ham AQSH va Tayvanga Malakka"),('yuzma yuz','yuzma-yuz'),('singning unga','Sining unga'),('istal aytalgan','istalgan'),("iqtisodiyoti qo'llaydigan","iqtisodiyoti qulaydigan"),('xavier blas','Xavier Blas'),('bloomberg','Bloomberg'),('ostidan ulkan','ustidan ulkan'),("yoqib o'chir","yoqib-o'chir"),('bir birini','bir-birini'),('cdmpning','KKPning'),('juda juda','juda-juda'),('opeq','OPEK'),('kafolatlari va','kafolatlar va'),('ekspertcha','eksportchi'),("bor yo'g'i yettinchi","bor-yo'g'i yettinchi"),("ta'minotini ning","ta'minotining"),('bir tomonlama','bir tomonlama'),('saqlab qolib','saqlab qolib'),("tuyulmadi\\. moqda\\.","tuyulmoqda."),("ularni o'rnini","ularning o'rnini"),('the wall street journal',"The Wall Street Journal"),("donald tramp(?!i)|donald trump",'Donald Tramp'),('bill clinton','Bill Klinton'),('trump','Tramp'),('malakka dilem','Malakka dilem'),('yaqin sharq','Yaqin Sharq'),('janubiy sharqiy','Janubi-Sharqiy'),('donald(?= men|, men)','Donald')]
NAMES='eron xitoy amerika saudiya rossiya yaponiya hindiston yevropa fransiya ukraina tayvan malayziya osiyo tramp donald aqsh aqshn hurmuz britaniya buyuk'.split()
def names(s):
    s=re.sub(r"\baqsh",'AQSH',s,flags=re.I); s=re.sub(r'\bkkp','KKP',s,flags=re.I)
    for n in NAMES:
        if n in('aqsh','aqshn'): continue
        s=re.sub(r'\b'+n,lambda m:m[0].capitalize(),s)
    return s.replace('Buyuk britan','Buyuk Britan').replace("birlashgan arab amirlik","Birlashgan Arab Amirlik").replace("qo'shma shtatlar","Qo'shma Shtatlar").replace('yapon ien','yapon iyen').replace('yevro,','yevro,').replace('Yevropa ittifoq','Yevropa Ittifoq').replace("Saudiya arab","Saudiya Arab")
# gaplar -> tuzatish -> so'z vaqtini saqlagan holda bo'laklash
sent=[];c=[]
for t in T:
    c.append(t)
    if re.search(r'[.?!]$',t[2]): sent.append(c);c=[]
if c: sent.append(c)
i=0
while i<len(sent):                                # qoldiq parchalarni oldingi gapga ulash
    x=' '.join(t[2] for t in sent[i])
    if i and x in('keladi.','moqda.') or (i and re.match(r'\.i shundaki',x)): sent[i-1]+=sent.pop(i)
    elif x.startswith('teshikni') : sent[i-1]+=sent.pop(i)
    else: i+=1
cues=[]
for s in sent:
    raw=' '.join(t[2] for t in s); n=raw
    for a,b in FIX: n=re.sub(a,b.replace('‘',"'"),n)
    n=n.replace('bu zaxiralar nafaqat. teshikni','bu zaxiralar nafaqat teshikni'); n=names(n); n=re.sub(r'(^|[.?!] )(\w)',lambda m:m[1]+m[2].upper(),n)
    # har bir belgi ulushiga ko'ra vaqt
    P=[0];tm=[s[0][0]]
    for t in s: P.append(P[-1]+len(t[2])+1); tm.append(t[1])
    st=[t[0] for t in s]
    def at(fr,start):
        p=fr*P[-1]
        for k in range(len(s)):
            if P[k+1]>p+.5: return st[k] if start else tm[k+1]
        return tm[-1]
    w=n.split(' '); parts=[];cur=[]
    for k,x in enumerate(w):
        cur.append(x); L=len(' '.join(cur)); rest=len(' '.join(w[k+1:]))
        if rest and ((L>=62) or (L>=34 and x[-1] in ',.:;?') ) and rest>12: parts.append(cur);cur=[]
    if cur: parts.append(cur)
    tot=len(n)+1;pos=0
    for p in parts:
        x=' '.join(p); a=at(pos/tot,True); pos+=len(x)+1; b=at(max(0,pos-2)/tot,False); cues.append([a,b,x])
def wrap(x):
    if len(x)<=42: return x
    w=x.split(' '); k=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:])))); return ' '.join(w[:k])+'\n'+' '.join(w[k:])
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
o=[]
for i,(a,b,x) in enumerate(cues):
    nx=cues[i+1][0] if i+1<len(cues) else 1496.1; a=max(a,cues[i-1][1] if i and cues[i-1][1]<=a+.8 else a); b=min(max(b+.15,a+.9),nx-.02) if nx>a+.3 else a+.3; cues[i][1]=b
    x=re.sub(r"([og])'",r'\1‘',x,flags=re.I).replace("'","’")
    o.append(f"{i+1}\n{f(a)} --> {f(b)}\n{wrap(x)}\n")
open(sys.argv[2],'w').write('\n'.join(o)); print(len(cues),'cue; eng uzun',max(len(c[2]) for c in cues),'kesishma',sum(cues[i][1]>cues[i+1][0] for i in range(len(cues)-1)))
