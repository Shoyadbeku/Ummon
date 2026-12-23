"""Shot list -> src/storyboard.json. Each row: start | source | in-point | camera | options | why this picture."""
import json,re,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W='../..';H=os.path.dirname(os.path.abspath(__file__));os.chdir(H)
K=dict(ISM='N5E79RkiHw8',SY='Mqvtbe3uZbA',W97='BbGR-UYFe9E',KEL='oDn4U_Gbsv0',MH='se19Ic8gqZ0',MX='wyRG5QLrKZs',USTT='ENaaJwxPD34',SB='j3_VZRosDx8',X02='YCyGDcCZ18Q',ALB='oaxAvnESWeU',C09='77HlPeeB0sI',C10='ZrcIKgV_cHc',C11='vYSj4eyBbwI',QH='uWh9XCTW4Nw',KK='fmWfas4gCcQ',UMI='hUUrpigCJXc',XOR='DH4rGlwtbRw',YUR='WV8P8DWzQ-Q',FAR='CaSoNTGlwDg',YIG='a4Im_lfAioY',OSB='PIDlHFpbjo8',M11='KP3uZ3Y9K_Y',M12='kPNhh_Eksfw',USA='_H_uVDMxU-8',YT='bBSogQziAjI',DEP='44RrWOHg3Zo',MIN='1DtcWI4CDUk',SCR='c9co_XfC1iM',UZD='3nhVALs4mPY',VGI='MW6a_XfL8wU',OPR='Gp4tsUViTRU',VIS='TkgUkX9vRDA',SRU='qK6-Ddd5w_I',XSO='xrcFkUQerkw',SHB='UTFDN4nV12E',INS='Zms9jcFAp28',PRF='-UTD_L7oS-k',SCH='YeLXQgIuTZ4',SHA='MV7Wg8A94_A',ORD='jem6J4piO2I',KGN='svSGhLqDuO0',TJ='XMa9Cxf87ak',OSH='fGs9XDto2Ow',PAR='BkQZBbfWpYc',R98='98nKiiu4Ni4',RBN='BnLHvioMj8s',Z25='u7NMgQ4cW0Y',UST='tUC0_8XVcSY',RET='xsOBmjt7dGY',SHH='9JyoooRMiS4',SAI='VEwtAzf7VKM',TAT='O3NLOBDbbzw')
# channel, full title, authenticity, risk, extra label note
A=dict(ISM="Ozodbek Nazarbekovning o'zi, ISM TV intervyusi",SY="Yosh Ozodbek Nazarbekov, 'Salom yoshlar' ko'rsatuvi (kanal sanasi: 1995)",W97="Yosh Ozodbek Nazarbekov to'yda; kadrdagi sana 4.10.1997",KEL="Ozodbek Nazarbekovning ilk klipi 'Kel, ey yorim'",MH="Ustoz Muhriddin Xoliqov va Ozodbek Nazarbekov birga",MX="Muhriddin Xoliqovning o'zi, 'Unutma yor'",USTT="Ozodbek Nazarbekov ustozi haqida so'zlamoqda (rasmiy kanal)",SB="Faqat Ozodbek Nazarbekovning reaksiyasi olingan",X02="Ozodbek Nazarbekov, 'Xotira', 2002",ALB="Rasmiy kanaldagi albom muqovasi",C09="Aynan 2009-yilgi yakkaxon konsert (rasmiy kanal)",C10="Aynan 2010-yilgi yakkaxon konsert (rasmiy kanal)",C11="Aynan 2011-yilgi yakkaxon konsert (rasmiy kanal)",QH="Aynan 'Qadamlar hikmati' 2010 konserti reklamasi",KK="Ozodbek Nazarbekov 'Kundan kun yaxshi' ijrosi, stadion",UMI="'Umid' filmiga saundtrek klipi",XOR="'Xo'rlanganlar' filmiga saundtrek klipi",YUR="Ozodbek Nazarbekov 'Yuragimey' (soundtrack) klipi",FAR="'Faryod' filmining o'zi",YIG="'Yig'lamagin' filmining o'zi",OSB="'Osiy banda' filmining o'zi",M11="Aynan Moskvadagi konsert, 2011",M12="Aynan Moskvadagi konsert, 2012",USA="Ozodbek Nazarbekovning AQSH safari surat-albomi",YT="Yoshlar telekanali rahbari sifatida press-klubda, 2017",DEP="Vazir o'rinbosari sifatidagi intervyu, 2017",MIN="Madaniyat vaziri Ozodbek Nazarbekov, Kun.uz",SCR="Vazirning OAVga intervyusi, Andijon hokimligi",UZD="Vazirning intervyusi",VGI="Vazirning tabrik nutqi, O'zbekiston bayrog'i fonida",OPR="Vazirning Masqat opera teatriga tashrifi",VIS="Vazirning madaniyat muassasalariga tashrifi",SRU="Vazirning intervyusi",XSO="Vazirning nutqi",SHB="Ozodbek Nazarbekovning haqiqiy suratlari",INS="Aynan O'zMMSI ochilish marosimi, Ozodbek Nazarbekov ishtirokida",PRF="Aynan professorlik unvoni topshirilishi",SCH="Shahrixondagi o'zi o'qigan maktabda",SHA="Aynan Shahrixon shahri, 2017",ORD="Aynan 'El-yurt hurmati' ordeni topshirilishi",KGN="Aynan Qirg'iziston xalq artisti unvoni haqidagi xabar, 05.09.2024",TJ="Aynan Tojikiston xalq hofizi unvoni (titrda yozilgan)",OSH="Ozodbek Nazarbekov Qirg'iziston, O'shda",PAR="Ozodbek Nazarbekov, 'Pariro'y'",R98="Ozodbek Nazarbekov, 'Dil bo'ldi'",RBN="Ozodbek Nazarbekov, 'Kelgin gulim'",Z25="Ozodbek Nazarbekov konserti, 2025",UST="Vazir ustozlari haqida intervyuda",RET="Ozodbek Nazarbekov, 'Chang ko'chalar'",SHH="ShHT vazirlari yig'ilishi: stol yorlig'ida 'Nazarbekov'",SAI="Mannon Uyg'ur nomidagi institut vorisi — O'zDSMI haqidagi hujjatli film (2007-yil kadri emas)",TAT="Vazir Tatariston madaniyat kunlari ko'rgazmasida")
CROP=dict(KEL='1728:972:96:0',QH='1400:788:255:50',YT='530:298:0:36',C09='960:540:160:60',C10='480:270:0:28',ORD='400:225:0:14',M11='640:360:0:70',UMI='300:169:100:96',MH='500:281:20:20',KK='480:270:0:40',FAR='1280:540:0:90',YIG='1280:540:0:90',SHB='1700:956:110:40',ALB='480:480:0:0',W97='620:349:122:45',PRF='720:810:0:0',MX='1680:945:0:50',USTT='1024:576:150:68',X02='420:236:108:10',YUR='1600:900:160:90',XOR='972:547:154:86',SAI='980:551:150:84')
NOTE=dict(SAI=' (bugungi institut)',FAR=' («Faryod» filmi)',YIG=' («Yig\'lamagin» filmi)',OSB=' («Osiy banda» filmi)')
meta={}
for l in open(W+'/src.txt'):
    l=l.rstrip('\n').split('\t')[0];p=l.split('|');meta[p[0]]=dict(ch=p[2].strip() if p[0]!='tUC0_8XVcSY' else "Respublika ta'lim markazi",title='|'.join(p[4:] if p[0]!='tUC0_8XVcSY' else p[5:]))
T="""
0 C11 8812 in | zal to'la: hukni birinchi soniyadan ushlaydi
1.1 SHA 42 left | 'oddiy tuman' — Shahrixon
2.7 W97 75 in | kamtarin yigitlik: 1997
3.8 RET 110 out | 'butun mamlakat'
5.2 PAR 48 in flash | 'eng sevimli xonanda'
6.9 MIN 120 in flash | 'keyin esa O'zbekistonning madaniyat vaziri'
8.7 VGI 40 right | vazir, bayroq fonida
9.7 INS 10 in flash | 'oliygoh rektori'
10.7 PRF 20 in flash | 'professor'
12.0 G Split
14.4 G Title RBN 65
18.2 YUR 224 in | 'xuddi kinoga o'xshaydi' — klipdagi kinematografik kadr
20.45 PAR 89 in | 'uning qo'shiqlarini'
22.2 RBN 180 out | 'yillar davomida tinglab'
23.6 C11 464 in | 'katta saroylardagi'
25.1 C10 8724 out | 'rekord konsertlar' — 2010 zali
26.55 UZD 40 in flash | 'bugun esa davlat minbarlarida'
29.0 SHH 36 in | 'katta anjumanlarda' — yorliqda Nazarbekov
30.65 Z25 1236 in | 'Biroq Ozodbek Nazarbekov haqida'
33.1 SB 104.2 in | 'hayratlanarli' — uning hayajoni
35.2 C10 1145 out | 'faktlar borki'
38.0 SY 45 in flash | 'oddiy yigitlikdan'
39.7 VIS 4.2 left | 'vazirlikkacha'
41.4 Z25 1662 in | 'yanada boshqacha baho'
43.45 R98 72 in | 'o'zbek san'atining'
45.6 R98 120 right | 'noyob taqdir egasi'
47.5 G Ten R98 104
52.15 G Chapter SHA 25 1
55.4 SCH 40 in | o'zi o'qigan maktabda ustozlari bilan
57.85 G Birth W97 135
61.7 G MapUz
66.2 SHA 59 left | 'uning oilasi' — tug'ilgan tumani
68.3 SHA 93 right | 'yiroq' — Shahrixon ko'chalari
70.1 ISM 62 in | ota-onasi haqida o'zi so'zlamoqda
73.75 UST 107 in | 'ko'pchilik bilmaydigan jihat'
76.3 SHB 35 out | Ozodbek Nazarbekov surati
78.0 G Age UST 60
84.3 C09 2359.2 in flash | 2007-yilda u allaqachon yulduz
86.3 C09 4246 out | muxlislar qurshovida
88.65 SAI 10.4 in whip force | institut binosi
90.6 SAI 13.6 left force | institut o'quv teatri
92.4 SAI 336.8 right force | 'o'qish va izlanish' — institut kutubxonasi
94.5 UST 155 in | 'hech qachon kech emas'
99.2 G Chapter MX 5 2
102.1 MX 60 in | ustoz Muhriddin Xoliqov
103.65 SY 52 in | ijodiy yo'l boshi
105.9 G Year SY 36
108.6 MX 40 in whip | afsonaviy namoyanda
111.4 MX 100 left zoom | marhum hofiz
113.9 MH 12 in | ustoz va shogird birga
116.2 MH 19 out | munosib shogird
118.5 MH 2 in | ustozi sahnada
121.1 X02 131 in | sahna madaniyati
122.8 USTT 60 in | ustozidan o'rganganlari haqida
125.9 X02 387.3 out | 2002-yil kadri
129.0 C09 5943 in | 'yakkaxon xonanda sifatida' (2009-yilgi konsert)
132.3 USTT 120 in | ustoz xotirasi
135.0 ALB 30 in blur | «Ustozim» — albom muqovasi
137.4 G Chapter C11 481 3
140.6 C11 8858 out | rekord zal
142.1 QH 1 in | 'poytaxtdagi bosh konsert saroyi'
144.3 QH 8.6 in | «Istiqlol» san'at saroyi
146.2 RET 15 left | 'zal to'ldirish'
148.5 RBN 22 in | 'oylab tayyorgarlik' — sozandalar
150.55 C11 1020 in flash | 'Ozodbek esa'
152.6 C11 8818 out | 'hech kim takrorlay olmagan'
155.5 C09 3303 in | aynan 2009-yilgi konsert
158.3 G Calendar C09 1982 2009
165.0 QH 13.6 in force band | «Qadamlar hikmati» reklamasi
166.9 G Calendar C10 5728 2010
169.15 C10 264 in | 'eng yuqori cho'qqi'
170.9 C11 611 out | 2011-yil sahnasi
172.7 C11 645 in | «Kundan kun yaxshi»
175.7 G Calendar C11 1762 2011
181.2 C11 8832 left | 'har kuni to'la zalda'
182.5 C11 2504 in | 'bir oy davomida'
184.7 C11 8842 right | 'minglab muxlislar qarshisiga'
187.2 G Bars C11 4173
190.35 G Chapter KEL 72 4
193.6 YUR 64.2 in | filmga yozilgan qo'shiq klipi
196.1 KEL 74 in | ilk albom davri klipi
198.3 KEL 160.5 left | «Kel, ey yorim»
200.3 G Albums C10 441
211.6 C10 1498 in | 'mashhur albomlar'
213.2 C11 2689 out | 'muxlislarga taqdim etgan'
214.95 C10 3788 in | 'yana bir jihati bor'
218.05 XOR 34 in | studiyada saundtrek yozmoqda
220.5 XOR 63 right | kino uchun qo'shiq
222.95 FAR 3044 in | «Faryod»
224.0 UMI 57 in | «Umid»
224.85 YIG 2956 in | «Yig'lamagin»
225.75 XOR 44 in | «Xo'rlanganlar»
227.1 OSB 268 in | «Osiy banda»
228.4 UMI 82 in | 'dardli qo'shiqlar'
231.0 YUR 262 out | 'uning ovozi'
234.1 OSB 1158.1 in | «Osiy banda» filmi
236.2 OSB 2587 out | «Osiy banda» filmi
239.2 G Chapter M12 22 5
242.2 G MapUz all
247.1 KK 30 in | viloyatdagi stadion konserti
249.95 M12 51 in whip | 'mamlakat ichida cheklanmay'
253.8 M11 20 in | Rossiya — Moskva
255.2 USA 18 left | AQSH: aeroport
256.9 USA 252.5 in left | AQSH: Bruklin
259.0 USA 231 right | 'minglab vatandoshlar'
261.4 USA 195 in | gullar bilan
263.0 M12 96 out | vatandoshlar oldida
264.75 G Chapter YT 523 6
267.6 YT 136 in | yangi rahbar
268.7 PAR 185.6 in | 'sahnadan...'
271.0 VIS 78 in | '...vazirlik kursiga'
274.55 YT 197 in | 'birinchi katta qadami'
277.2 YT 682 out | teledastur
279.7 YT 379 in flash | titrda ismi va lavozimi
283.4 YT 439 in | direktor
286.6 YT 258 left | bosh prodyuser
289.8 YT 651 in | 'mas'uliyatli davr'
292.8 YT 530 out | matbuot klubi
296.05 G Chapter RET 87 7
299.8 RET 203 in | 'xonandalikdan'
301.1 SCR 4 in flash | 'vazirigacha'
303.3 DEP 130 in | aynan vazir o'rinbosari davri
306.2 DEP 736 left | o'rinbosar kabinetida
309.1 DEP 823 in | 'birinchi o'rinbosar'
313.1 MIN 200 in flash | madaniyat vaziri
316.2 VGI 60 in | vazir, bayroq fonida
319.4 XSO 30 out | vazir minbarda
322.6 C09 5568 in | 'xalq orasidan chiqqan xonanda'
324.9 SRU 79 in | 'sohaga rahbarlik'
327.6 TAT 289 left | xorijiy hamkorlar bilan
330.0 VGI 120 in | 'kam uchraydigan hodisa'
332.7 G Chapter INS 3 8
336.0 INS 20 in | akademik yutuqlar
338.2 MIN 300 in | 'nafaqat vazir'
341.0 INS 30 in flash | aynan shu institut ochilishi
344.2 INS 24 out | rektor lenta kesmoqda
348.05 PRF 10 in flash | professorlik topshirilishi
351.6 PRF 50 in | OAK qarori
355.2 PRF 75 left | 'musiqa san'ati'
357.3 PRF 100 in | 'professor unvoni'
359.65 SCH 100 left | 'shahrixonlik yigitcha'
362.3 SRU 100 in | 'professor va rektor'
366.65 G Chapter TJ 1864 9
369.8 ORD 4 in | orden topshirilishi
371.6 C10 4493 left | mukofotlar ro'yxati foni: 2010-yilgi konsert
376.1 C11 7325.2 in | mukofotlar ro'yxati foni: 2011-yilgi konsert
381.2 C11 1947 out | mukofotlar ro'yxati foni: 2011-yilgi konsert
384.6 ORD 25 in | aynan «El-yurt hurmati» marosimi
388.55 Z25 2174 in flash | 'shu bilan to'xtab qolmagan'
391.35 TJ 1849 in | 2024: medali bilan
394.0 OSH 35 left | Qirg'izistonda kutib olinishi
396.2 KGN 273 in | unvon haqidagi xabar
398.0 TJ 1833 in | titrda: Tojikiston xalq hofizi
400.5 SHB 265 in flash | 2025
403.6 SHB 196 out | xizmat ko'rsatgan madaniyat xodimi
407.6 G Chapter Z25 2003 10
410.6 ISM 14 in | shaxsiy hayoti haqida so'zlamoqda
411.95 G Noise 99
419.1 ISM 66 in flash | oila haqidagi intervyu
421.75 G Noise 0
424.5 UST 202 in | 'ijodiy va davlat ishlari'
427.3 G Five UST 226
430.4 UST 298 in | vazminligi
432.6 XSO 60 in | milliy do'ppida
434.5 SCH 130 left | yurtdoshlari orasida
436.65 SHA 8 in | Shahrixon
439.3 PAR 117 out | 'xalq qalbi'
441.9 C11 8802 in | bir oylik rekord
445.6 VIS 34 left | vazir
447.2 PRF 111 in | professor
449.2 G Recap Z25 1918
455.35 G Recap Z25 1918 ask
458.95 C11 5098.2 in | 'qaysi qo'shig'i'
461.0 G Comment Z25 1406 song
466.0 RBN 151 in | 'keyingi videoda'
468.4 G Comment RET 249 next
473.3 G Subscribe R98 168
476.6 PAR 212.3 out | xayrlashuv
479.6 G Credits RET 110
490 END
"""
CH={1:["Kamtarin bolalik","va oliy ta'lim"],2:["Hayotini o'zgartirgan","buyuk ustoz"],3:["Aql bovar qilmas","konsert rekordi"],4:["Albomlar va","kino qo'shiqlari"],5:["Xorijiy","gastrollar"],6:["Kutilmagan telekanal","rahbarligi"],7:["Xonandalikdan","madaniyat vazirigacha"],8:["Ilmiy va akademik","yutuqlar"],9:["E'tirof va","mukofotlar"],10:["Shaxsiy hayot va","katta oila"]}
CAL={2009:dict(year=2009,name='Mushtarak manzil',**{'from':4},n=21,a=1.1,b=5.0,range='4–24-aprel'),2010:dict(year=2010,name='Qadamlar hikmati',**{'from':5},n=19,a=.25,b=1.4),2011:dict(year=2011,name='Kundan kun yaxshi',**{'from':2},month2=True,n=31,a=.4,b=4.2,range='2-aprel – 2-may')}
PROPS=dict(Split=dict(la='1997',lb='BUGUN'),Birth={},Age=dict(a20=.6,a07=2.5,a33=4.4),Year=dict(y='1994',sub="IJODIY YO'L BOSHLANDI"),
 Albums=dict(items=[dict(t=t,title=n,y=y) for t,n,y in[(0,'Kel, ey yorim',1996),(2.9,'Besh kunlik dunyo',None),(3.9,'Sen gulsan',2002),(4.7,"Devona ko'ngil",2004),(5.7,'Yuragimdan kuylaganim sen',2005),(7.5,'Sening darding',2006),(8.6,'Diydor shirin',2007),(9.7,'Jondan aziz',2008)]]),Subscribe=dict(like=1.6))
rows=[l for l in T.strip().split('\n')];S=[];used={}
def esc(s):return s
for l in rows:
    body,_,why=l.partition(' | ');p=body.split();t=float(p[0])
    if S:S[-1]['t1']=t
    if p[1]=='END':break
    s=dict(id=f's{len(S):03d}',t0=t,why=why,tr='',label='',fx='in')
    if p[1]=='G':
        n=p[2];r=p[3:];pr=dict(PROPS.get(n,{}));bg=None
        if r and r[0] in K: bg=(r[0],float(r[1]));r=r[2:]
        if n=='Chapter':pr=dict(n=int(r[0]),title=CH[int(r[0])])
        if n=='Calendar':pr=CAL[int(r[0])]
        if n=='MapUz':pr=dict(all=bool(r))
        if n=='Noise':pr=dict(calm=float(r[0]))
        if n=='Recap':pr=dict(ask=bool(r))
        if n=='Comment':pr=dict(head="ENG SEVIMLI QO'SHIG'INGIZ?",text="Men eng ko'p yoqtirgan qo'shiq…") if r[0]=='song' else dict(head='KEYINGI VIDEO KIM HAQIDA?',text="San'atkor nomini yozing…")
        s.update(kind='graphic',src=n,props=pr,fit='cover',tr='whip' if n in('Chapter','Calendar') and t>1 else '')
        if bg:s.update(bg=bg[0],ss=bg[1])
        if n=='Split':
            pr.update(a='xa',b='xb')
    else:
        s.update(kind='video',src=p[1],ss=float(p[2]),fx=p[3],fit='blur' if p[1] in('PRF','ALB') else 'cover',crop=CROP.get(p[1]));s['opt']=' '.join(p[4:]);s['crop']='1400:694:255:145' if 'band' in p else s['crop'];s['fit']='blur' if 'band' in p else s['fit'];s['crop']='1200:675:250:60' if 'zoom' in p else '400:225:0:60' if p[-1]=='left' and p[1]=='USA' else s['crop'];s['tr']=next((x for x in p[4:] if x in('flash','whip')),'')
    if s.get('bg'):s['crop']=CROP.get(s['bg'])
    k=s.get('bg') or (p[1] if p[1]!='G' else None)
    if k:
        pre='Arxiv: ' if k in('SY','W97','KEL','MH','X02','C09','C10','C11','QH','M11','M12') else 'Manba: ';s['label']=f"{pre}{meta[K[k]]['ch']} / YouTube{NOTE.get(k,'')}"
    if s['src']=='Credits':s['label']=''
    if s['src']=='Split':s['label']=f"Arxiv: {meta[K['W97']]['ch']} · {meta[K['Z25']]['ch']} / YouTube"
    S.append(s)
extra=[dict(id='xa',kind='video',src='W97',ss=45,t0=0,t1=2.6,fit='cover'),dict(id='xb',kind='video',src='Z25',ss=2856,t0=0,t1=2.6,fit='cover')]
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
with ThreadPoolExecutor(4) as e:list(e.map(cfit,S+extra))
json.dump(cache,open(C,'w'))
O=[]
def o(a,b,c,**p):O.append(dict(t0=a,t1=b,comp=c,props=p))
sd=[s['t0'] for s in S if s['src']=='Chapter']+[436.65]
for n in range(10):o(sd[n]+3.4,sd[n+1],'Counter',n=n+1)
o(7.1,9.6,'LT',name='MADANIYAT VAZIRI',role="O'zbekiston Respublikasi",top=690);o(9.75,10.65,'LT',name='REKTOR',top=690);o(10.75,11.95,'Tag',kicker='ILMIY UNVON',text='PROFESSOR')
o(55.5,57.7,'LT',name='SHAHRIXON',role="O'zi o'qigan maktab, ustozlari bilan",top=690);o(66.4,70,'LT',name='SHAHRIXON SHAHRI',role='Andijon viloyati',top=690)
o(88.9,92.35,'Badge',kicker='2007-YIL',text="San'at institutini tamomladi",sub="Mannon Uyg'ur nomidagi O'zbekiston davlat san'at instituti")
o(109,113.6,'LT',name='MUHRIDDIN XOLIQOV',role="Hofiz, Ozodbek Nazarbekovning ustozi",top=690);o(114.1,118.3,'Tag',kicker='USTOZ VA SHOGIRD',text='BIR SAHNADA')
o(126,128.95,'Tag',kicker='2002-YILDAN',text="O'ZBEKNAVO");o(135.1,137.3,'Tag',kicker="USTOZ XOTIRASIGA",text="«USTOZIM»")
o(155.7,158.2,'Tag',kicker='2009-YIL',text='«MUSHTARAK MANZIL»');o(172.9,175.6,'Tag',kicker='2011-YIL',text='«KUNDAN KUN YAXSHI»')
o(196.6,200.2,'Tag',kicker='1996 · ILK ALBOM',text='«KEL, EY YORIM»');o(218.3,222.8,'LT',name='SAUNDTREKLAR',role='Kinoga yozilgan qo\'shiqlar',top=690)
for a,b,x in((222.95,224,'«FARYOD»'),(224,224.85,'«UMID»'),(224.85,225.75,"«YIG'LAMAGIN»"),(225.75,227.1,"«XO'RLANGANLAR»"),(227.1,228.4,'«OSIY BANDA»')):o(a,b,'Tag',kicker='FILM',text=x)
o(235.9,239,'Tag',kicker='FILMGA MUSIQA',text='«OSIY BANDA»');o(253.9,255.15,'Tag',kicker='ROSSIYA',text='MOSKVA');o(255.3,259,'Tag',kicker='AQSH',text='AMERIKA SAFARI')
o(280,285.6,'Tag',kicker='2017 · IYUL–AVGUST · «YOSHLAR»',text='DIREKTOR');o(286.6,289.7,'Tag',kicker='TELEKANALNING',text='BOSH PRODYUSERI')
o(303.5,308.8,'Step',date='10-AVGUST 2017',role="Vazir o'rinbosari",active=0);o(309.2,313,'Step',date='2018-YIL',role="Birinchi o'rinbosar",active=1);o(313.3,319.3,'Step',date='22-YANVAR 2020',role='Madaniyat vaziri',active=2)
o(341.6,347.9,'Badge',kicker='2020-YILDAN · REKTOR',text="Yunus Rajabiy nomidagi institut",sub="O'zbek milliy musiqa san'ati instituti");o(350,359.4,'Tag',kicker='21-IYUL 2023',text='PROFESSOR')
AW=[(373.3,'2007',"O'zbekistonda xizmat ko'rsatgan artist"),(376.3,'2010',"O'zbekiston xalq artisti"),(379.2,'2010','Yilning eng yaxshi erkak xonandasi'),(381.6,'2012',"Qoraqalpog'iston xalq artisti"),(385.2,'2014',"«El-yurt hurmati» ordeni")]
o(372.6,388.45,'Awards',items=[dict(t=round(t-372.6,2),y=y,x=x) for t,y,x in AW])
o(394.2,396.1,'Tag',kicker='2024-YIL',text="QIRG'IZISTON XALQ ARTISTI")
o(401.2,407.4,'Tag',kicker="2025 · XIZMAT KO'RSATGAN",text='MADANIYAT XODIMI')
for p in[x for s in S if s['src']=='Albums' for x in s['props']['items']]:p['y']=p['y'] or ''
usedk=[];[usedk.append(k) for s in S for k in [s['src'] if s['kind']=='video' else s.get('bg')] if k and k not in usedk]
cred=[]
for k in usedk:
    c=meta[K[k]]['ch']
    if c not in cred:cred.append(c)
D=dict(shots=S,extra=extra,overlays=O,credits=cred,sources={k:[K[k],meta[K[k]]['ch'],meta[K[k]]['title'],A[k]] for k in usedk})
json.dump(D,open('../src/storyboard.json','w'),ensure_ascii=False,indent=0)
print(len(S),'shots',len(usedk),'sources',len(cred),'channels; video',sum(s['kind']=='video' for s in S));print('CUT inside:',[(s['id'],s['src'],s.get('bg'),s['ss'],round(s['t1']-s['t0'],1)) for s in S+extra if s.get('take')=='cut'])
