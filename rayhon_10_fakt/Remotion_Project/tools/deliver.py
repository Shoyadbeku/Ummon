import json,csv,glob,re,collections
B='WORKDIR/'; O='/home/user/Ummon/rayhon_10_fakt/'
import sys; sys.path.insert(0,B)
from edl import C
tl=json.load(open(B+'proj/src/data/tl.json')); S=tl['sent']; sh=tl['shots']
meta={}
for f in glob.glob(B+'yt/*.txt'):
    for l in open(f,errors='replace'):
        q=l.rstrip('\n').split('|',3)
        if len(q)==4 and len(q[0])==11: meta.setdefault(q[0],(q[2].strip(),q[3].strip()))
ts=lambda x:f"{int(x//3600):02d}:{int(x%3600//60):02d}:{x%60:05.2f}"
def srt(x): m=round(x*1000); return f"{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}"
# --- captions (same rule as src/Doc.tsx)
cues=[]
for s in S:
    cur=[]
    ws=s['w']
    def push():
        global cur
    for i,x in enumerate(ws):
        if x[0]=='—':
            if cur: cur[-1]=[cur[-1][0]+' —',cur[-1][1]]
            continue
        cur.append(x); ln=len(' '.join(c[0] for c in cur)); nx=ws[i+1] if i+1<len(ws) else None; left=len(' '.join(c[0] for c in ws[i+1:]))
        if (left>14 and (ln>40 or (nx and ln+len(nx[0])>46))) or (re.search(r'[,.!?:»]$',x[0]) and ln>22 and left>8): cues.append(cur); cur=[]
    if cur: cues.append(cur)
with open(O+'Subtitles.srt','w') as f:
    for i,c in enumerate(cues):
        b=min(cues[i+1][0][1] if i+1<len(cues) else 446.2,c[-1][1]+1.4); f.write(f"{i+1}\n{srt(c[0][1])} --> {srt(b-.02)}\n{' '.join(w[0] for w in c)}\n\n")
AUTH={ # why we trust it
'sNe':'«Oʻzbekkino» rasmiy kanali; filmning oʻz titri kadrda; IMDb va Vikipediya 2 yoshli Rayhonni Xadichaning qizi rolida koʻrsatadi','yTz':'RizaNovaUZ (rasmiy distribyutor) klipi','JJL':'xonandaning rasmiy kanali, 2005 konsert yozuvi','B_Z':'«Oʻzbekkino» rasmiy kanali; yakuniy titrlarda rol va mualliflik koʻrinadi','b8Z':'RizaNovaUZ rasmiy konsert yozuvi','5Sc':'xonandaning rasmiy kanali, 2012 konsert','O0V':'xonandaning rasmiy kanali, onasiga bagʻishlangan klip','mIJ':'xonandaning rasmiy kanali, klipning ruscha varianti','M0D':'kadrdagi titr: «Йигитали ва Райхон бахт тўйидан, 16 ноябрь 2012»','wlw':'fondagi yozuv: «ИСЛАМ ИМРАН 7 ЛЕТ» (2021)','FZy':'Uzbek TV «Millat fidoyilari» koʻrsatuvi; diktor matnida N. Gʻaniyev nomi aytilgan lahzadagi suratlar, yuz solishtirish bilan mos kelgan ikki surat ishlatildi','KAM':'Rayhon kanali (RayhonVevo) tayyorlagan xotira videosi','pTV':'film titrlari; ommaviy manbalarda rejissyor N. Gʻaniyev','Zy9':'«Oʻzbekkino» rasmiy kanali, bosh rolda O. Gʻaniyev','fp8':'universitetning oʻz rasmiy videosi; binodagi yozuv koʻrinadi','X-i':'xonandaning rasmiy kanali','kPc':'yil titrlari yozilgan «Tarona» marosimlari yozuvi (muxlis kanali)','sIG':'xonandaning rasmiy kanali','fHp':'Navoiy teatri tashqi koʻrinishi','aja':'Uzbek TV «Alisher Navoiy teatri tarixi» koʻrsatuvi','Exr':'xonandaning rasmiy kanali, 2007 konsert','TWR':'xonandaning rasmiy kanali','WCZ':'RizaNovaUZ rasmiy klipi','dHP':'SHOKUZ intervyusi, Nasiba bilan','QXh':'Nasiba haqidagi material, oilaviy suratlar (tezyordam va xalatdagi suratlar)','vYo':'SHOKUZ, er-xotin bilan 2013-yilgi intervyu','J-X':'«Ikkalamiz» koʻrsatuvi, er-xotin birga','8v1':'SBuzOfficial, tugʻilgan kun syurprizi','Y0A':'kadrdagi titr: «Фарход Алимов ва Райхон Ганиева никох оши», 05.11.2016','Gxy':'xonandaning rasmiy kanali, oilaviy safar','doB':'xonandaning Umra safaridan oʻz videolari, kadrda @rayhonganieva belgisi'}
LIC='Ochiq litsenziya koʻrsatilmagan: standart YouTube litsenziyasi, huquq egasidan ruxsat olinmagan. Fair Use bahosi: Fair_Use_Assessment.md'
rows=[]
for s in sh:
    if s['spec']=='0.darhol': continue
    for c in s['c']:
        rate={'47.2005':.77}.get(s['spec'],1); a=s['t']
        if s['spec']=='37.«Izlama»' and c['s']=='WCZ': rate=.52/1.35
        if c['s']=='5Sc': rate=1/1.35
        ch,ti=meta.get(c['id'],('',''));
        rows.append([f"https://www.youtube.com/watch?v={c['id']}",ch or c['l'].split(' / ')[0],ti,f"{ts(c['in'])} - {ts(c['in']+s['d']*rate)}",f"{ts(a)} - {ts(a+s['d'])}",f"{s['d']:.2f}",AUTH[c['s']],LIC,'loader.to (720p/1080p/480p MP4), keyin ffmpeg bilan kesilgan, ovozi oʻchirilgan','Manba: '+c['l']])
with open(O+'YouTube_Footage_Sources.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['YouTube URL','Kanal','Video nomi','Manba vaqti','Yakuniy videodagi vaqt','Davomiyligi (s)','Haqiqiyligi asosi','Litsenziya / Fair Use','Yuklab olish usuli','Ekrandagi manba yozuvi']); w.writerows(rows)
# --- authentic media (videos + stills)
use=collections.defaultdict(list)
for s in sh:
    if s['spec']!='0.darhol':
        for c in s['c']: use[c['s']].append((s['t'],s['t']+s['d']))
WHO={'sNe':'Tamara Shokirova va 2 yoshli Rayhon, 1980','B_Z':'Rayhon, «Kechir» filmi','M0D':'Rayhon va Yigitali toʻyi','wlw':'Islom va Imron onasi bilan','FZy':'Nabi Gʻaniyev va davr kinosi','KAM':'Tamara Shokirova','pTV':'«Tohir va Zuhra» filmi','Zy9':'Otabek Gʻaniyev','fp8':'OʻzDJTU','kPc':'«Tarona» marosimi, Rayhon','fHp':'Navoiy teatri','aja':'Navoiy teatri','dHP':'Nasiba (singlisi)','QXh':'Nasiba va oilasi','vYo':'Rayhon va Yigitali','J-X':'Farhod Alimov va Rayhon','8v1':'Rayhon va Farhod','Y0A':'Nikoh oshi, Farhod Alimov','Gxy':'Rayhon va Farhod','doB':'Rayhon, Umra safari','O0V':'Rayhon va Tamara Shokirova (film kadrlari)'}
A=[[WHO.get(k,'Rayhon Gʻaniyeva'),f"https://www.youtube.com/watch?v={C[k][0]}",'YouTube video',AUTH[k],LIC,'; '.join(f"{ts(a)[3:]}-{ts(b)[3:]}" for a,b in v)] for k,v in use.items()]
def r(i,w=None,j=None,w2=None):
    g=lambda i,w: next((b for a,b in S[i]['w'] if w is None or w in a))
    return f"{ts(g(i,w))[3:]}-{ts(g(j,w2) if j is not None else 446.3)[3:]}"
yt='https://www.youtube.com/watch?v='
A+=[['Rayhon, sahna (2.5D kesma)',yt+'b8Z0PnaA0Hk','Video kadr',AUTH['b8Z'],LIC,r(0,'darhol',1)],['Nabi Gʻaniyev, ikki surat',yt+'FZyEmSl1yXk','Foto (video kadr)',AUTH['FZy'],LIC,r(11,'afsonaviy',12)],
['Otabek Gʻaniyev surati (shajara)',yt+'5xwlJYXpxRA','Foto (video kadr)','oilaviy suratlardan tuzilgan xotira videosi (Zohirshox Ganiev kanali)',LIC,r(13,None,14)],['«Sensiz» albomi muqovasi, 2001',yt+'fP72TMf9Uz4','Albom muqovasi (video muqovasi)','muqovada © 2001 Tarona Records yozuvi bor',LIC,r(26,None,26,'2002')],
['Albomlar devori: Baxtli boʻlaman, Sevgilim, Faqat muhabbat, Sogʻindim, Doimo, Izlama, Javob ber, Tomchi, Mayli manda',' ; '.join(yt+x for x in ['_SO9OTXkxnE','lsi-oUMz5G8','JJLZ2vviozw','uBOB4ob_y90','CzIfBfgXIZ4','X-ijSYY7dYc','TWRXFi7uQhY','opE5I5iRmVU','OzOUnUyFRQU']),'Rasmiy videolar muqovasi','rasmiy kanallar (Rayhon Ganieva, RizaNovaUZ)',LIC,r(35,None,36)],
['daryo.uz sarlavhalari (3 ta)','https://daryo.uz/k/2015/01/09/xonanda-rayhon-turmush-ortogi-bilan-ajrashayotganini-tasdiqladi/ ; https://daryo.uz/2015/04/30/rayhon-va-yigitali-munosabatlari-tiklangani-xabar-qilindi/ ; https://daryo.uz/2016/05/10/yigitali-rayhonga-uylanib-yoshlik-qilgandirman/','Matbuot sarlavhasi (matn, grafika)','nashrning oʻz sarlavhasi va sanasi','Sarlavhadan qisqa iqtibos',r(54,None,55)],
['Oʻzbekiston va yoʻnalish xaritasi','https://www.naturalearthdata.com/','Xarita maʼlumoti','Natural Earth','Public domain',r(10,None,11)+'; '+r(59,'muxlis',60)]]
with open(O+'Authentic_Media_Sources.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['Shaxs/voqea','URL','Media turi','Haqiqiylik dalili','Litsenziya','Videodagi vaqti']); w.writerows(A)
# --- storyboard
G={'0.darhol':'2.5D: ism sahna foni va kesilgan Rayhon orasida turadi','6':'Kino start-lentasi (film leader), 10 raqami','10':'Kalendar 1978, 16-sentabr va xaritada Toshkentga yaqinlashish','11.afsonaviy':'Nabi Gʻaniyevning ikki asl surati 2.5D','13':'Oila shajarasi: Nabi, Otabek, Tamara, Rayhon','26':'2001 «Sensiz» kassetasi muqovasi 3D aylanadi, yil 2002 ga oʻtadi','34':'15+ plastinka yelpigʻichi, sanagich','35':'Albomlar galereyasi: har muqova aytilgan soʻzda markazga keladi','36':'Klip muqovalaridan devor','54':'daryo.uz sarlavhalari xronologiyasi','58':'2 qiz + 1 oʻgʻil + 2 egizak = 5 infografika','61':'Oʻn fakt panjarasi, savol'}
V={'15':'«20» qulab tushadi, «2» qoladi','17.aynan':'Kichkina Rayhon atrofida halqa va ism','12':'Yosh chizgʻichi 14 dan 28 ga','20':'Pianino klavishlari jonlanadi','20.bo‘lsa-da':'«konservatoriya» soʻzi ustidan chiziladi','21.ingliz':'«English Philology» yozuv mashinkasi','22':'Ikki til: chap oʻzbekcha, oʻng ruscha klip','22.ikki':'Soʻzlar juftligi: sevgi / любовь','24':'«Xayol»: ikki doira birlashadi (duetning arxivi topilmadi)','26.2002':'Zarb toʻlqini halqalari','27.ilk':'Konsert chiptasi (grafika)','30':'Filmning oʻz titrlarida ismi belgilanadi','31':'Ovoz toʻlqini','32.kutil':'kino / musiqa tugmasi','37':'34 000 000 sanagichi','37.«Izlama»':'Ikki klip, 14 000 000 sanagichi','40.har+1.1':'Oy, kecha, suhbat pufagi','41':'Sana, xotira','41.xastalik':'Xotira kartasi 1955-2012','44':'Yurak ritmi chizigʻi, «pediatr»','47':'Mukofot tamgʻasi 2003','47.2005':'Mukofot tamgʻasi 2005','49.xizmat':'Medal (grafika)','51':'Toʻy taklifnomasi 16.11.2012','52':'Islom va Imron, 2014 may','53':'Kadr yoriladi','56':'Soat','58.«Endi':'Iqtibos','59.muxlis':'Toshkentdan Madinaga yoʻnalish xaritasi','60':'Hayot chizigʻi, 5 bekat','63':'Izoh pufagi, manbalar titri','65':'Obuna va layk'}
with open(O+'Storyboard.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['Sahna','Boshlanishi','Tugashi','Ovoz matni','Vizual gʻoya','Footage (YouTube ID @ soniya)','Ekrandagi manba'])
    for n,s in enumerate(sh):
        i=int(re.match(r'\d+',s['spec'])[0]); sp=s['spec']; clip=sp not in G
        txt=' '.join(a for x in S for a,b in x['w'] if s['t']<=b+.05<s['t']+s['d'])
        w.writerow([n+1,ts(s['t'])[3:],ts(s['t']+s['d'])[3:],txt,G.get(sp) or V.get(sp) or 'Asl footage, sekin kamera harakati','; '.join(f"{c['id']}@{c['in']}" for c in s['c']) if clip else 'grafika',' | '.join('Manba: '+c['l'] for c in s['c']) if clip else 'grafika / foto manbasi kadrda'])
# --- YouTube description
used=list(use)
D='''Rayhon G‘aniyeva haqida ko‘pchilik bilmaydigan 10 ta fakt.

BOBLAR
'''
CH=[(0,'Kirish'),(7,'1. Sulola'),(14,'2. Ikki yoshida kinoda'),(19,'3. Ta’lim siri'),(23,'4. Bir kechada yulduz'),(28,'5. «Kechir» filmi'),(33,'6. Albomlar va ko‘rishlar'),(38,'7. Onasi va singlisi'),(45,'8. Unvonlar'),(50,'9. Sevgi va ajralish'),(55,'10. Ikkinchi baxt va Umra'),(60,'Xulosa')]
for i,n in CH: t=0 if i==0 else S[i]['t']; D+=f"{int(t//60):02d}:{int(t%60):02d} {n}\n"
D+='\nVIDEO MANBALARI / FOOTAGE SOURCES\n'
for k in used:
    ch,ti=meta.get(C[k][0],('','')); D+=f"- {ch or C[k][1].split(' / ')[0]}: {ti} https://youtu.be/{C[k][0]}\n"
D+='- Zohirshox Ganiev: https://youtu.be/5xwlJYXpxRA\n- Jasurbek Ruziyev Retro Urgut: https://youtu.be/fP72TMf9Uz4\n- daryo.uz (sarlavhalar), Natural Earth (xarita)\n\nVideo parchalari qisqa, ovozsiz va sharh hamda ta’lim maqsadida ishlatilgan. Barcha huquqlar o‘z egalariga tegishli. Musiqa va ovoz effektlari shu video uchun noldan sintez qilingan.\n'
open(O+'YouTube_Description_Sources.txt','w').write(D)
tot=collections.Counter(); 
for s in sh:
    if s['spec']!='0.darhol':
        for c in s['c']: tot[c['s']]+=s['d']
json.dump(dict(tot),open(B+'tot.json','w')); print(len(rows),'clips;',len(cues),'cues;',sum(1 for s in sh if s['spec'] in G),'graphic scenes'); print({k:round(v) for k,v in tot.most_common()}); print([k for k in used if C[k][0] not in meta])
