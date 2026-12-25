"""Shot list -> src/storyboard.json. Each row: start | source | in-point | camera | options | why this picture."""
import json,re,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W='../..';H=os.path.dirname(os.path.abspath(__file__));os.chdir(H)
K=dict(JHL='JHLNziHTDnk',LUV='LuvGv8IMeTo',KEG='KeG9_yCRsbc',SMS='2Z5ugE12NgU',MOD='-USRi1AROrc',LOL='DolIUDGAHcc',IKK='n80sBYAf1L4',YUR='6vdk8Xzir3Q',KIN='7vELjltcWvc',PEL='PelJKmsVwfc',XAT='j4hTIRyRnnw',ONA='x76NINuad7g',OTA='jngZzMDRjhk',ZEB='JJO-ackep9I',OSH='2qYMuySgW9M',MUH='Xyx9MkWp6II',QOG='uJ2raEnG6GQ',BR1='VWNbZRyrqWg',QUV='kzTOyuHWEUM',BRK='RGrxRbRvBeQ',ROM='2mn9Am7L4sA',YAR='TyMxTDNcPQs',YGT='1M_zz0KBhiE',YIL='gWlP8woIUc0',YIG='LKsCk4St7Hw',SHO='6WAWXgngXmA',ZOR='H50sTceUgeg',ALL='coQBZHEa7VE',TXC='txCiUfyiqe4',FHV='F0Hfgsygdss',MOS='_AbDk-2fza8',NOV='Ys0xSOtxsW4',PAX='tQG0S7Nu0OU',MTV='gB81LLmg7gQ',UZB='n4E78TO0p-I',QOS='BKfZP4_1x-I')
A=dict(JHL="Shohruhxonning o'zi, rasmiy konsert treyleri",LUV="Shohruhxon konserti, rasmiy «Sen ketma» videosi",KEG="Shohruhxon konserti, «Popuri 2» rasmiy videosi",SMS="«SMS» klipining o'zi",MOD="«Moda» klipining o'zi",LOL="Shohruhxon, «Lola» klipi",IKK="Shohruhxon va Asal Shodiyeva «Ikkalamiz» ko'rsatuvida",YUR="Shohruhxon, «Yurak» klipi",KIN="Aynan Shohruhxon va Asal Shodiyeva to'yi kadrlari («Kino» rasmiy klipi)",PEL="Shohruhxonning 2026-yilgi konserti",XAT="Shohruhxon, «Xatlar» klipi",ONA="Shohruhxon ukalari va onasi bilan, «Onam» konsert videosi",OTA="Otasi Alisher Yo'ldoshevning o'zi",ZEB="Onasi Zebo Navro'zovaning o'zi",OSH="Ukalari Shuhrat va Muhammad Ali ko'rsatuvda",MUH="Muhammad Ali Navro'zovning o'zi",QOG="Shohruhxon, «Qo'g'irchoq» klipi; Toshkent manzarasi",BR1="«Bo'rilar» filmining o'zi",QUV="«Bo'rilar 2 — Quvg'in» filmining o'zi",BRK="Shohruhxon, «Bo'rilar» klipi",ROM="«Romeo va Julyetta» filmining o'zi",YAR="«Yarim baxt» filmining o'zi",YGT="«Yigitlar» filmining o'zi",YIL="«Yig'lama» — «Vahshiy» filmiga saundtrek klipi",YIG="«Yig'lar osmon» klipining o'zi (Lola bilan)",SHO="«Shoshma» klipining o'zi (Shahzoda bilan)",ZOR="«Zo'rsan» videosining o'zi (Asal bilan)",ALL="Shohruhxon va Shahzoda, «Allo»",TXC="To'y suratlari, 05.06.2016",FHV="Shohruhxonning 2026-yilgi intervyusi",MOS="Aynan Moskvadagi konsert (aniq sanasi tasdiqlanmagan)",NOV="Aynan Novosibirskda, 2019",PAX="Aynan paxta dalasidagi konsert, 2017",MTV="Aynan M&TVA 2011 marosimi",UZB="Shohruhxon, «O'zbekiston» klipi",QOS="Shohruhxon, «Mening qo'shig'im» klipi")
NOTE=dict(BR1=" («Bo'rilar», 2007)",QUV=" («Bo'rilar 2»)",ROM=" («Romeo va Julyetta»)",YAR=" («Yarim baxt»)",YGT=" («Yigitlar»)",MTV=' (M&TVA 2011)')
ARX=('SMS','MOD','ONA','KIN','TXC','MOS','NOV','PAX','MTV','OSH')
meta={}
for l in open(W+'/src.txt'):
    l=l.rstrip('\n').split('\t');meta[l[0]]=dict(ch=l[1],title=l[2],dur=l[3],age=l[4])
CROP=json.load(open('crop.json'))
T="""
0 LUV 19 in | zal to'la chiroqlar qarshisida: birinchi soniyadan ushlaydi
1.6 KEG 104 out | shovqinsiz, lekin katta sahna
3.0 LUV 104 in | yaqin plan
4.4 SMS 40.2 in flash force | '20 yildan ortiq': 2006-yildagi Shohruhxon
5.9 LOL 45 in flash | va bugungi Shohruhxon, 2026
7.4 JHL 14.5 in | eng yuqori pog'ona
8.82 G Title LUV 171
11.4 IKK 1581 in | 'kamgap, vazmin' — sokin suhbatda
14.0 LUV 167 right | 'sahnaga chiqishi bilan'
15.6 LUV 148 in | 'minglab odamlar'
17.5 G Doc ytch
21.8 YUR 102 in | 'mashhur kliplari'
23.7 KIN 93 in flash | Asal Shodiyeva bilan to'y kuni
25.5 KIN 169 out | go'zal oila
27.2 KEG 263 in | anshlag
28.8 PEL 208 in | yirik konsertlari
30.8 IKK 1213 in | 'Biroq Shohruhxonning'
33.0 XAT 110 in | hayoti va ijodi
35.2 KEG 224 in | qiziqarli faktlar
37.6 LOL 86 in | eshitganingizda
39.7 IKK 1397 in | tabassum: 'mehringiz ortishi'
41.9 YUR 34 in | sevimli yulduz
44.0 PEL 254 out | sahnada, 2026
46.1 G Ten LUV 142
50.96 G Chapter ONA 135 1
54.4 ONA 131 in | aka-ukalar bir sahnada: sulola
56.2 KEG 231.3 in | 'faqat Shohruxon nomi bilan'
58.5 G NameCard YUR 130
62.4 G Birth QOG 23
67.2 ONA 155 in | onasi zalda: ijodkorlar oilasi
69.2 OTA 540 in | otasi Alisher Yo'ldoshev
71.6 ZEB 40 in | onasi Zebo Navro'zova
74.6 ZEB 90 right | rejissyor va aktrisa
76.7 ONA 180 in | oila sahnada
78.6 ONA 224 in | onasini quchmoqda
80.4 OSH 1229.6 in | ikki ukasi: Shuhrat va Muhammad Ali
84.2 MUH 0 in blur force | Muhammad Ali Navro'zov
86.7 G Family ONA 45
91.66 G Chapter BR1 2081 2
94.9 YIL 17.7 in force | 'Shohruhxon aslida'
95.9 G Choice BR1 4894
100.4 LUV 121 in | mashhur xonanda sifatida
102.6 LOL 53 in | yoshlar biladigan
104.6 ROM 1870 in | aktyor sifatida
107.7 G Year BR1 731 y03
111.0 G Span QUV 2678
117.5 YIL 102 in | klipda rol
119.7 XAT 226 in | tabiiy rol
121.5 LUV 154 in | sahnada
123.4 KEG 175 in | tomoshabinni rom qilish
125.24 G Chapter ROM 4283 3
128.6 G Year BR1 5231 y06
131.6 BR1 5119 in | ilk kino roli
134.0 BR1 1631.1 in force | «Bo'rilar»
136.1 QUV 186.2 in full | «Bo'rilar 2 — Quvg'in» titri
138.3 QUV 5169.7 in | bosh rol
141.0 BRK 170 in | mashhur yosh aktyor
142.8 BRK 98 in | «Bo'rilar» klipi
145.0 ROM 2593.9 in | «Romeo va Julyetta»
146.5 YAR 5588.8 in | «Yarim baxt»
147.5 LUV 96 in | «Sen ketma» qo'shig'i ijrosi (film kadri emas)
149.0 ROM 5368.6 in | bosh rol
151.4 YAR 3849 in | tomoshabin xotirasida
153.8 YIL 140 in | saundtrek
156.4 YGT 2232 in | «Yigitlar» filmi
157.5 YIL 95 in | «Vahshiy» filmidan lavhalar
159.0 YIL 155 in | saundtrekni kuylamoqda
160.44 G Chapter SMS 121 4
164.0 YIG 266 in | duet: Lola bilan
165.9 G Year SMS 45 y04
169.6 SMS 84 in | yulduzga aylangan yillar
171.7 SMS 164 in | «SMS»
174.8 MOD 57 in | «Moda»
176.3 SMS 152 in | yoshlar telefonida
178.6 MOD 47 in | mashina ustida
180.8 SHO 119.5 in | duetlar
183.4 YIG 240 in | yorqin yulduzlar bilan
186.3 YIG 198 in | Lola bilan «Yig'lar osmon»
187.9 YIG 268 in | Shohruhxon va Lola
189.1 SHO 142.75 in force | Shahzoda bilan «Shoshma»
190.3 SHO 121.6 in force xtra | Shahzoda
192 SHO 184.95 in force | ikkalasi birga
193.5 ZOR 178 in | rafiqasi Asal bilan
196.0 ZOR 94 in | «Zo'rsan»
197.9 G Big ZOR 40 b44
201.0 ZOR 186.4 in | eng ommabop duet
203.6 G Chapter PEL 1180 5
207.0 JHL 12 in | internet yulduzi
208.7 G Doc yt2
212.4 LOL 110 in | rasmiy kanaldagi 2026-yilgi klip
214.4 G Big LOL 20 b300
217.1 QOG 32 in | RizaNova'dagi klip
219.0 ALL 160 in | boshqa kanaldagi klip
221.0 KEG 205 in | konsert yozuvi
223.0 MOD 82 in | klip
224.7 G Big KEG 143 b500
228.4 SMS 107 in | 20 yil avval
230.4 LOL 168 in | bugun
232.0 LUV 150 out | tinglovchilar mehri
233.64 G Chapter KIN 155 6
237.0 KIN 59.2 in | to'y bo'lgan restoran
239.2 TXC 5 in blur | taklifnoma: Shohruh va Asal
241.2 KIN 9 in lb | Asal Shodiyeva
243.2 KIN 43 in | kelin-kuyov
245.0 KIN 165 in | telefonlarda: internet larzaga keldi
247.3 KIN 64 in | ertakdagidek bezak
249.1 KIN 147 in | zal
250.8 KIN 53 in | oppoq gullar
252.9 KIN 19 in lb | oppoq kostyumda
254.7 KIN 26.4 in lb | qora kostyum o'rniga
256.9 KIN 73.5 in force | oppoq libosda
259.6 KIN 101 in | yulduz mehmonlar bilan
261.5 TXC 57 in blur | mehmonlar bilan surat
263.5 KIN 85 in | hamma suratga olmoqda
265.4 TXC 224 out blur | eng ko'p tarqalgan to'y suratlari
268.07 G Chapter KIN 41 7
271.6 IKK 199.6 in | Shohruhxon va Asal bugun
273.9 IKK 414.6 in | er-xotin ko'rsatuvda
276.4 IKK 875 in | baxtli oila
278.8 G Sons YUR 20 s1
284.25 G Sons YUR 89 s2
290.5 IKK 1028 in | o'sha kun haqida
293.0 IKK 721 in | samimiy
295.2 G Letter KIN 73 l1
302.9 IKK 1642 in | muxlislar ta'sirlandi
304.4 KIN 132.6 in | ko'z yoshi (to'y kadri)
306.1 LUV 84 in | O'zbekiston sahnasi
308.2 G Tour reg
313.93 G Chapter IKK 1550 7
317.2 ZOR 125 in | Shohruhxon va Asal sahnada
319.6 ZOR 149 in | birga kuylamoqda
321.6 KIN 153 in | oila boshlangan kun
323.5 XAT 247 in | to'ng'ich farzand haqida
325.7 G Sons QOS 34 s1b
328.9 G Sons QOS 79 s2b
334.9 YUR 281 in | o'sha kuni
337.6 FHV 299 in blur | samimiy suhbatda, 2026
340.9 G Letter IKK 1581 l2
347.4 FHV 350 in blur | muxlislar ta'sirlandi
349.0 KIN 157 in | his-hayajon (to'y kadri)
350.39 G Chapter LUV 63 8
353.8 KEG 253 in | butun mintaqada e'tirof
356.6 G Top10 KEG 193
361.0 G Doc ap1
365.4 G Doc ap2
370.0 MOS 53 in | Moskvadagi konsert
372.3 MOS 68 in | rossiyalik tomoshabinlar
374.4 NOV 20 in | Novosibirsk
376.8 G Tour tour
381.6 MOS 118 out | gastrol sahnasi
383.19 G Chapter PAX 2 9
386.6 PAX 11 in | xalq orasida
388.8 KEG 164 out | dabdabali zallar
391.7 LUV 77.5 in | qimmat sahnalar
394.0 PAX 0 in force | paxta dalasidagi konsert
397.2 PAX 3.2 in force | terimchilar qarshisida
400.2 PAX 6.2 in force | jonli konsert
403.2 PAX 9 right force | ochiq osmon ostida
405.7 PAX 11.6 in force | xalq bilan birga
408.4 PAX 1 left zoom force | internetda tarqalgan video
410.6 LUV 160 in | katta hurmat
412.77 G Chapter JHL 14 10
416.8 LUV 173 in | yuksak unvon
419.4 MOD 135.4 in | ijodining ilk yillari
422.0 BRK 77 in | munosib baholangan
424.0 BRK 211 in | «Nihol» davri
426.8 MTV 27 in | M&TVA 2011 marosimi
428.6 LUV 46 in | 2011-yil
430.3 KEG 37 in | 2017-yil «E'tirof»
433.9 PEL 2523 in | 2023-yil
436.07 G Medal UZB 180
441.8 G Doc afi
445.8 IKK 1765 in | kamtarligi
447.7 PEL 2569 in | barqaror ijodi
449.4 LUV 142 in | millionlab muxlislar
451.2 UZB 162.2 in force | o'zbek san'atida o'z o'rni
453.6 G Recap KEG 111
457.03 G Recap KEG 111 ask
461.1 QOG 14 in | qaysi qo'shig'i
463.0 QUV 3924 in | yoki filmi
465.0 G Comment YUR 267 song
467.1 LOL 94 in | keyingi videoda
469.2 G Comment KEG 285 next
474.6 G Subscribe LUV 131
477.3 PEL 2616 out | xayrlashuv
480.2 G Credits PEL 2480
490 END
"""
CH={1:["Asl ismi va","san'atkorlar sulolasi"],2:["Konservatoriya emas —","aktyorlik oliygohi"],3:["Katta ekrandagi","muvaffaqiyat"],4:["Ilk xitlar va","afsonaviy duetlar"],5:["Internetdagi","raqamlari"],6:["Shou-biznesning eng","yirik to'ylaridan biri"],7:["Ikki o'g'li va","samimiy maktub"],8:["Markaziy Osiyo va","Rossiyada e'tirof"],9:["Paxta dalasidagi","konsert"],10:["Davlat mukofotlari va","yuksak unvon"]}
AS='Manba: Asia-Plus, asiaplus.news'
V=dict(y03=dict(y='2003',sub='MAKTABNI BITIRDI'),y06=dict(y='2006',sub='KINOGA ILK QADAM'),y04=dict(y='2004',sub='XONANDALIK FAOLIYATI BOSHLANDI'),
 b44=dict(to=44000000,at=.1,dur=1.3,plus=True,kicker="«ZO'RSAN» · YOUTUBE",sub='MARTA TOMOSHA'),b300=dict(to=300000000,at=.1,dur=1.2,plus=True,kicker='RASMIY YOUTUBE KANALI',sub="MARTA KO'RISH"),b500=dict(to=500000000,at=.3,dur=1.6,kicker='BARCHA KANALLARDA · YAQIN',sub='YARIM MILLIARD TOMOSHA'),
 ytch=dict(img='ytch',w=2220,h=920,label='Manba: YouTube, @ShohruhxonYuldashev',at=9),yt2=dict(img='ytch',w=2220,h=920,label='Manba: YouTube, @ShohruhxonYuldashev',at=.8,hi=[[17.5,41.5,24,9]]),
 ap1=dict(img='ap_top',w=2560,h=665,label=AS,hi=[[4,66.5,92,13],[42,81.5,16,13]]),ap2=dict(img='ap_sh',w=1320,h=1460,label=AS,hi=[[4,6.8,21,4.5]]),afi=dict(img='afisha',w=2200,h=505,label='Manba: afisha.uz, 24-avgust',at=1.4,hi=[[2.5,72,86,16]]),
 s1=dict(a=.1,a2=2.4),s2=dict(a=-3,a2=-3,b=.1,b2=.6),s1b=dict(a=-.2,a2=.8),s2b=dict(a=-3,a2=-3,b=.1,b2=.4),
 l1=dict(lines=[dict(t=1.4,x='«Endi sen birinchi bor'),dict(t=2.8,x="aka bo'lding,"),dict(t=4.0,x='doimo ahillikda va'),dict(t=5.2,x='mehr-muhabbatda yashanglar»')]),l2=dict(lines=[dict(t=.15,x='«Endi sen birinchi bor'),dict(t=1.6,x="aka bo'lding,"),dict(t=2.5,x='doimo ahillikda va'),dict(t=4.2,x='mehr-muhabbatda yashanglar»')]),
 reg=dict(region=[1.2,3.4]),tour=dict(stops=[dict(id='moskva',n='Moskva',t=.1,dx=-26,anchor='end'),dict(id='novosibirsk',n='Novosibirsk',t=.35),dict(id='yekaterinburg',n='Yekaterinburg',t=.7,dy=-24,dx=0,anchor='middle'),dict(id='samara',n='Samara',t=1.3,dx=-26,dy=44,anchor='end'),dict(id='peterburg',n='Sankt-Peterburg',t=2.2,dx=26,dy=0)]))
PROPS=dict(NameCard=dict(at=1.55),Birth=dict(md=2.5,city=3.6),Family=dict(t=[.1,.5,.9,1.3,1.7]),Choice=dict(no=.9,yes=2.5),Span=dict(a=.3,b=4.3,ya='2003',yb='2007',la="O'qishga kirdi",lb='Tamomladi',head='Toshkent davlat teatr va rassomchilik instituti'),Top10=dict(y1=.9,y2=2.3),Medal=dict(y35=1.9),Subscribe=dict(like=1.4))
rows=[l for l in T.strip().split('\n')];S=[];used={}
def esc(s):return s
for l in rows:
    body,_,why=l.partition(' | ');p=body.split();t=float(p[0])
    if S:S[-1]['t1']=t
    if p[1]=='END':break
    s=dict(id=f"s{len(S)-sum('b' in q['id'] for q in S)-('xtra' in p):03d}"+('b' if 'xtra' in p else ''),t0=t,why=why,tr='',label='',fx='in')
    if p[1]=='G':
        n=p[2];r=p[3:];pr=dict(PROPS.get(n,{}));bg=None
        if r and r[0] in K: bg=(r[0],float(r[1]));r=r[2:]
        if n=='Chapter':pr=dict(n=int(r[0]),title=CH[int(r[0])])
        if n in('Year','Big','Doc','Sons','Letter','Tour'):pr=dict(V[r[0]])
        if n=='Recap':pr=dict(ask=bool(r))
        if n=='Comment':pr=dict(head="ENG SEVIMLI QO'SHIG'INGIZ?",text="Men eng ko'p yoqtirgan qo'shiq…") if r[0]=='song' else dict(head='KEYINGI VIDEO KIM HAQIDA?',text="San'atkor nomini yozing…")
        s.update(kind='graphic',src=n,props=pr,fit='cover',tr='whip' if n =='Chapter' and t>1 else '')
        if bg:s.update(bg=bg[0],ss=bg[1])
    else:
        c=CROP.get(p[1]);s.update(kind='video',src=p[1],ss=float(p[2]),fx=p[3],fit='blur' if 'blur' in p else 'cover',crop='427:240:210:120' if 'zoom' in p else '1426:802:247:139' if 'lb' in p else None if 'full' in p else c);s['fit']='blur' if 'full' in p else s['fit'];s['opt']=' '.join(p[4:]);s['tr']=next((x for x in p[4:] if x in('flash','whip')),'')
    if s.get('bg'):s['crop']=CROP.get(s['bg'])
    k=s.get('bg') or (p[1] if p[1]!='G' else None)
    if k:
        s['label']=f"{'Arxiv' if k in ARX else 'Manba'}: {meta[K[k]]['ch']} / YouTube{NOTE.get(k,'')}"
    if p[1]=='G' and 'label' in s['props']:s['label']=s['props'].pop('label')
    if s['src']=='Tour':s['label']='Original xarita (Natural Earth)'
    if s['src']=='Credits':s['label']=''
    S.append(s)
extra=[]
# ---- keep every in-point inside one continuous take: slide to the nearest window without a cut
def cuts(k,a,b):
    a=max(0,a);cr=CROP.get(k);vf=(f'crop={cr},' if cr else '')+"scale=160:90:flags=fast_bilinear,fps=15,select='gt(scene,0.22)',metadata=print:file=-"
    o=subprocess.run(['ffmpeg','-v','error','-threads','2','-ss',str(a),'-i',f'{W}/dl/{K[k]}.mp4','-t',str(b-a),'-an','-vf',vf,'-f','null','-'],capture_output=True,text=True).stdout
    return [a+float(x) for x in re.findall(r'pts_time:([\d.]+)',o)]
def fit(s):
    k=s['src'] if s['kind']=='video' else s.get('bg')
    if not k:return
    d=s['t1']-s['t0'];t=s['ss'];lo,hi=max(0,t-3),t+d+3.5;c=cuts(k,lo,hi)
    best=None
    for i in range(0,int((hi-lo-d)*10)):
        x=lo+i/10
        if any(x-.12<q<x+d+.1 for q in c):continue
        if best is None or abs(x-t)<abs(best-t):best=x
    s['take']='ok' if best is not None else 'cut';s['ss']=round(best if best is not None else t,2)
key=json.dumps([(s['id'],s['src'],s.get('bg'),s.get('ss'),s['t0'],s['t1'],s.get('crop')) for s in S+extra]);old=None
C='takes.json';cache=json.load(open(C)) if os.path.exists(C) else {}
def cfit(s):
    q=json.dumps([s['src'] if s['kind']=='video' else s.get('bg'),s.get('ss'),round(s['t1']-s['t0'],2),s.get('crop')])
    if 'force' in s.get('opt',''):s['take']='forced';return
    if q not in cache:fit(s);cache[q]=[s.get('take'),s.get('ss')]
    s['take'],s['ss']=cache[q]
    json.dump(dict(cache),open(C+s['id'],'w'));os.replace(C+s['id'],C)
S0=[s for s in S if not (os.path.exists(f"{W}/dl/{K.get(s['src'] if s['kind']=='video' else s.get('bg'),'')}.mp4"))]
if S0:print('waiting for download:',[s['id']+s['src'] for s in S0 if s['kind']=='video'])
with ThreadPoolExecutor(4) as e:list(e.map(cfit,S+extra))
json.dump(cache,open(C,'w'))
O=[]
def o(a,b,c,**p):O.append(dict(t0=a,t1=b,comp=c,props=p))
cs=[(s['t0'],s['props']['n']) for s in S if s['src']=='Chapter'];cs.insert(7,(306.1,0))
for (a,n),(b,_) in zip(cs,cs[1:]+[(445.8,0)]):n and o(a+3.4,b,'Counter',n=n)
def lt(a,b,n,r=''):o(a,b,'LT',name=n,role=r,top=690)
def tg(a,b,k,x):o(a,b,'Tag',kicker=k,text=x)
tg(4.45,5.85,'KLIP «SMS»','2006');tg(5.95,7.35,'BUGUN','2026')
lt(54.6,56.1,'BIR SAHNADA','Shohruhxon va ukalari');lt(69.35,71.5,"ALISHER YO'LDOSHEV",'Otasi, aktyor');lt(71.8,74.5,"ZEBO NAVRO'ZOVA",'Onasi, rejissyor va aktrisa')
lt(80.9,83.8,'SHUHRAT VA MUHAMMAD ALI','Shohruhxonning ukalari');lt(84.4,86.6,"MUHAMMAD ALI NAVRO'ZOV",'Aktyor va xonanda')
tg(104.8,107.6,'DIPLOMI',"TEATR VA KINO AKTYORI")
tg(134.3,136.05,'FILM · 2007',"«BO'RILAR»");tg(138.4,140.9,'FILM · 2008',"«BO'RILAR 2»");tg(145,146.5,'FILM','«ROMEO VA JULYETTA»');tg(146.5,147.45,'FILM','«YARIM BAXT»');tg(147.5,148.95,"KADRDA QO'SHIQ IJROSI",'«SEN KETMA»')
tg(156.4,157.45,'SAUNDTREK','«YIGITLAR»');tg(157.5,160.3,'SAUNDTREK','«VAHSHIY»')
tg(172.9,174.75,'2006 · XIT','«SMS»');tg(174.85,176.25,'2006 · XIT','«MODA»')
lt(186.4,189.0,'LOLA',"«Yig'lar osmon»");lt(189.2,193.4,'SHAHZODA','«Shoshma»');lt(194,197.8,'ASAL SHODIYEVA',"«Zo'rsan»")
tg(209.2,212.3,'KANAL OCHILGAN','2013-YIL IYUL');lt(217.3,218.9,"«QO'G'IRCHOQ»",'RizaNova kanalida');lt(219.1,220.9,'«ALLO»','Shahzoda bilan')
tg(239.4,241.1,"TO'Y",'2016-YIL IYUN');lt(241.4,243.1,'ASAL SHODIYEVA','Kino aktrisasi');lt(271.8,276.3,'SHOHRUHXON VA ASAL',"«Ikkalamiz» ko'rsatuvida")
tg(306.4,308.1,"E'TIROF","O'ZBEKISTONDA");tg(370.2,374.3,'GASTROL','MOSKVA');tg(374.5,376.7,'GASTROL','NOVOSIBIRSK')
o(394.4,400.1,'Badge',kicker='2017-YIL',text='Paxta dalasida',sub='Terimchilar uchun jonli konsert')
o(424,436,'Awards',items=[dict(t=.4,y='2008',x='«Nihol» davlat mukofoti'),dict(t=3.0,y='2011',x='Yilning eng yaxshi xonandasi'),dict(t=6.3,y='2017',x="«E'tirof» mukofoti"),dict(t=10.1,y='2023',x="«Do'stlik» ordeni")])
usedk=[];[usedk.append(k) for s in S for k in [s['src'] if s['kind']=='video' else s.get('bg')] if k and k not in usedk]
cred=[]
for k in usedk:
    c=meta[K[k]]['ch']
    if c not in cred:cred.append(c)
cred+=['Asia-Plus (sayt)','afisha.uz (sayt)']
D=dict(shots=S,extra=extra,overlays=O,credits=cred,sources={k:[K[k],meta[K[k]]['ch'],meta[K[k]]['title'],A[k]] for k in usedk})
json.dump(D,open('../src/storyboard.json','w'),ensure_ascii=False,indent=0)
print(len(S),'shots',len(usedk),'sources',len(cred),'channels; video',sum(s['kind']=='video' for s in S));print('CUT inside:',[(s['id'],s['src'],s.get('bg'),s['ss'],round(s['t1']-s['t0'],1)) for s in S+extra if s.get('take')=='cut'])
