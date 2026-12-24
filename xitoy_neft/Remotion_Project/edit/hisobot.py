"""scenes.json -> CSV/MD/TXT hisobotlar: python3 edit/hisobot.py meta.json sent.json"""
import json,csv,sys,os,re
from collections import defaultdict
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D); O=os.path.dirname(R); sys.path.insert(0,D)
from sources import S
meta=json.load(open(sys.argv[1])); sent=json.load(open(sys.argv[2])); sc=json.load(open(R+'/src/scenes.json'))
def tc(t): t=round(t,2); return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{t%60:05.2f}'
def yts(t): return f'{int(t//60)}:{int(t%60):02d}'
url=lambda i:'https://www.youtube.com/watch?v='+i
# alias: (kadrda nima bor / kim, matnga nega mos)
W={
'wh1':('Tramp Pekinga keladi, may 2026','Tramp va Xitoy muzokarasi haqidagi gap'),
'wh2':('Tramp Pekindagi Osmon ibodatxonasida, may 2026','Trampga bosim nazariyasi'),
'ships':('Hurmuz bo‘g‘ozidagi kemalar, iyun 2026','Hurmuz va tankerlar haqidagi gap'),
'nca':('Hurmuz va Fors ko‘rfazidagi kemalar, 2026','bo‘g‘oz yopilishi va neft oqimi'),
'nbc':('Osiyodagi yonilg‘i navbatlari va Hurmuz, 2026','Osiyodagi taqchillik'),
'cnnq':('Osiyodagi yonilg‘i va gaz navbatlari, 2026','Osiyodagi taqchillik'),
'frq':('Fransiyadagi benzin navbatlari, 2026','narx oshishi va yonilg‘i xavotiri'),
'indq':('Hindistonda gaz balloni (LPG) navbati, mart 2026','Hindistondagi yoqilg‘i taqchilligi; bu neft emas, pishirish gazi navbati'),
'cuba':('Kubadagi elektr uzilishi, 2026','ommaviy uzilish qanday ko‘rinishini ko‘rsatadi; yozuvda “Kuba” deyilgan'),
'abc':('Reyslar qisqarishi, 2026','aviareyslar haqidagi gap'),
'sky':('Britaniyada aviayonilg‘i xavotiri, 2026','aviareyslar va yonilg‘i'),
'cent':('AQSH CENTCOM zarbalari videosi, 2026','Eron urushi'),
'teh':('Tehrondagi portlash tutuni, 2026','urush boshlanishi'),
'f24':('Xark oroli va Eron nefti, 2026','Eron neft eksporti'),
'wsjt':('Donald Tramp, 2026','Tramp neft narxi haqida'),
'cbst':('Donald Tramp, 2026','Tramp neft narxi haqida'),
'f24t':('Rossiya nefti va Putin, mart 2026','Rossiya neftiga sanksiyalar'),
'spr':('AQSH strategik neft zaxirasi (WSJ arxivi, 2022)','strategik zaxiralar haqidagi gap'),
'kare':('AQSH zaxirasi kamayishi, 2026','strategik zaxiralar'),
'shan':('Shinjondagi Shanshan neft ombori, CCTV hujjatli filmi','Xitoyning neft zaxiralari'),
'dong':('Dongjyakou neft ombori, Sindao porti','Xitoyning neft zaxiralari'),
'daxie':('Ningbo Dase orolidagi yer osti neft ombori','Xitoyning yashirin g‘or omborlari'),
'aosh':('Aoshan neft oroli, sun’iy yo‘ldosh tasviri','“kosmosdan ko‘rinadi” degan gap'),
'refi':('Xitoydagi neft-kimyo zavodi','Xitoy neftni qayta ishlashi va eksport'),
'daq6':('Datsin neft koni, arxiv, 1960-yillar','Xitoy neft mustaqilligi tarixi'),
'daq5':('Datsin neft koni, 1959, arxiv','Xitoy neft mustaqilligi tarixi'),
'yang':('Yanshan konteyner porti','Xitoy eksport iqtisodiyoti'),
'ning':('Ningbo-Chjoushan porti','Xitoy eksport iqtisodiyoti'),
'roro':('Xitoy avtomobillari eksporti, 2025','Xitoy eksport iqtisodiyoti'),
'nev':('Xitoy elektromobil zavodi','elektromobillar haqidagi gap'),
'su7':('Xiaomi SU7 zavodi','matnda Xiaomi SU7 tilga olingan'),
'hsr':('Xitoy tezyurar poyezdi','havodan temir yo‘lga o‘tish'),
'rail':('Xitoy tezyurar temir yo‘li','havodan temir yo‘lga o‘tish'),
'solar':('Sinxaydagi quyosh stansiyasi','Xitoyning qayta tiklanuvchi energiyasi'),
'wind':('Guandundagi dengiz shamol stansiyasi','Xitoyning qayta tiklanuvchi energiyasi'),
'coal':('Sichuandagi ko‘mir elektr stansiyasi','neft o‘rniga ko‘mir'),
'mine':('Xitoy ko‘mir koni','neft o‘rniga ko‘mir'),
'coal2':('Xitoydagi yangi ko‘mir bloki','yangi ko‘mir stansiyalari'),
'ctl':('Ningsyadagi ko‘mirdan yoqilg‘i zavodi','ko‘mirdan neft mahsuloti olish'),
'clin':('Bill Klinton Eron-Liviya sanksiyasini imzolaydi, 1996','Eronga sanksiyalar tarixi'),
'vdl':('Ursula fon der Lyayen, may 2022','Yevropaning Rossiya neftiga embargosi'),
'dark':('Eron neftini tashiydigan “soya floti”','soya floti haqidagi gap'),
'mal':('Malakka bo‘g‘ozi, Avstraliya harbiy floti','Malakka bo‘g‘ozi'),
'navy':('AQSH va ittifoqchilar floti, ANNUALEX 2021 mashqi','Malakkani harbiy to‘sish ehtimoli; mashq kadri, urush emas'),
'pla1':('Xitoy armiyasining Tayvan atrofidagi mashqi, dekabr 2025','Tayvan nazariyasi'),
'pla2':('Xitoy armiyasining Tayvan atrofidagi mashqi, dekabr 2025','Tayvan nazariyasi'),
'tpe':('Taypey 101, dekabr 2025','Tayvan nazariyasi'),
'thaad':('THAAD Koreyadan ko‘chirilishi, mart 2026','AQSH harbiy kuchi Osiyodan ketishi'),
'xp':('Si Szinpin va Vladimir Putin, Pekin, may 2026','Si Szinpin va Xitoy hukumati qarori'),
'ara':('Araqchi va Van I, Pekin, may 2026','Eron va Xitoy aloqasi'),
'npc':('Xitoy parlamenti ochilishi, Si Szinpin, mart 2026','Xitoy rahbariyati'),
'adcop':('Abu-Dabi neft quvuri (ADCOP)','Hurmuzni aylanib o‘tuvchi quvurlar'),
'aram':('Saudi Aramco obyektlari','Saudiya nefti va Petroline'),
'g73ap':('1973-yil AQSH yonilg‘i inqirozi','1973-yil embargosi'),
'g73uk':('1973-yil Britaniya benzin taloni','1973-yil embargosi'),
'g73us':('1973-1974-yil AQSH benzin inqirozi','1973-yil embargosi'),
'blas':('Xavyer Blas, Bloomberg (kadrda ism yozuvi bor)','matnda uning fikri keltirilgan; arxiv intervyu'),
'opec':('OPEK yig‘ilishi, Vena','OPEK haqidagi gap'),
'usd':('Dollar bosish, AQSH','neft dollari'),
'usd2':('Dollar bosish, AQSH','neft dollari'),
'cny':('Yuan bosish','yuanda neft savdosi'),
'yen':('Yangi yapon iyenasi','muqobil valyutalar'),
'eur':('Yevro bosish, YMB','muqobil valyutalar'),
'kun':('Kunlun banki haqidagi reportaj','matnda Kunlun banki tilga olingan'),
'sh':('Shanxay tunda','Xitoy shaharlari'),
'bj':('Pekin, Si Szinpinning 2026 yangi yil murojaati','Xitoy rahbariyati va poytaxti'),
'flyc':('Pekin Dasin aeroporti, 2020 (arxiv)','Xitoy aviatsiyasi; yozuvda yil ko‘rsatilgan'),
'ukr':('Kiyev chekkasi, 2022','Ukraina urushi va Rossiya nefti'),
'jog':('Yaponiya neft zaxiralari (JOGMEC)','strategik zaxiralar'),
'jpn':('Yaponiya zaxirani ochadi, 2026','strategik zaxiralar'),
'usgas':('AQSH yoqilg‘i shoxobchalari, 2026','benzin narxi'),
'irn':('Tehrondagi olomon, 2026','Eron ta’siri'),
'druz':('“Drujba” quvuri zavodi','Rossiya nefti'),
'tx':('Tramp va Si, davlat ziyofati, Pekin, may 2026','Tramp va Si muzokarasi'),
'kpl':('Kpler bozor tahlili, aprel 2026','matnda Kpler ma’lumoti'),
'man':('Manxetten, Nyu-York, 2025','matnda Manxetten bilan taqqoslash'),
'ref2':('Szyansudagi neft-kimyo majmuasi','Xitoy neftni qayta ishlashi'),
'tea':('Shandundagi “choynak” zavodlari','choynak zavodlari haqidagi gap'),
}
PD={'wh1','wh2','cent','navy','clin'}
def lic(a):
    if a in('wh1','wh2','navy','clin'): return 'AQSH federal hukumati materiali, odatda public domain','past'
    if a=='cent': return 'Asl video AQSH CENTCOM (public domain); AP nusxasi va grafikasi AP huquqida','past-o‘rta'
    if a=='mal': return 'Avstraliya hukumati (Crown copyright), litsenziya tasdiqlanmadi','o‘rta'
    if a in('g73ap','g73uk','g73us'): return 'Tijoriy arxiv, mualliflik huquqi himoyasida; litsenziya olinmagan','yuqori'
    if a in('sh','man','su7','cny','aosh','daxie'): return 'Mustaqil kanal/kompaniya, standart YouTube litsenziyasi deb hisoblandi; ruxsat olinmagan','o‘rta-yuqori'
    if a in('aram','adcop','jog','opec','eur','kpl'): return 'Tashkilotning rasmiy videosi; litsenziya tasdiqlanmadi, ruxsat olinmagan','o‘rta'
    return 'OAV materiali, mualliflik huquqi himoyasida; ruxsat olinmagan, Fair Use da’vosi','yuqori' if a in('xp','ships','frq','teh','usgas','indq','ukr','nbc','cnnq','abc','sky','spr','wsjt','blas','tx') else 'o‘rta-yuqori'
def al(s): return s['file'].rsplit('_',1)[0]
clips=[s for s in sc if s.get('yt')]
def speech(a,b): return ' '.join(x[2] for x in sent if min(b,x[1])-max(a,x[0])>.25 or (x[0]>=a and x[1]<=b)).replace(" '","'")
def w(f,h,rows):
    with open(O+'/'+f,'w',newline='',encoding='utf-8-sig') as fh: c=csv.writer(fh); c.writerow(h); c.writerows(rows)
GR={'map':('xarita, kamera harakati, yo‘nalish chizig‘i','geografiyani tushuntiradi'),'big':('katta matn/raqam animatsiyasi','asosiy raqam yoki savolni ajratadi'),'title':('bo‘lim sarlavhasi','yangi bo‘limni ochadi'),'bars':('ustunli infografika','matndagi raqamlarni taqqoslaydi'),'list':('ro‘yxat animatsiyasi','nazariyalarni tartiblaydi'),'headline':('haqiqiy maqola sarlavhasi kartasi','matndagi da’voga ochiq manba'),'ledger':('100 bochkalik neft hisobi','bozor balansini ko‘rsatadi'),'flow':('oqim sxemasi','jarayonni bosqichma-bosqich ko‘rsatadi'),'chart':('Brent narxi grafigi (EIA/FRED)','narx o‘zgarishini haqiqiy ma’lumotda ko‘rsatadi'),'caves':('yer osti ombori sxemasi (illyustratsiya)','haqiqiy ichki kadr yo‘q joyni tushuntiradi'),'credits':('manbalar ro‘yxati','mualliflarni ko‘rsatadi')}
rows=[]
for n,s in enumerate(sc,1):
    yt=s.get('yt'); g=GR.get(s['k'])
    if yt: a=al(s); vis=f"{W[a][0]} ({s['label']}) {url(yt['id'])}&t={int(yt['at'])}s"; why=W[a][1]+(('; '+g[1]) if g else '')
    else: vis='Original Remotion grafikasi'; why=g[1]
    an=g[0] if g else 'sekin zum, manba yozuvi'+(', katta matn: '+s['big'] if s.get('big') else '')
    rows.append([n,tc(s['t']),tc(s['e']),round(s['e']-s['t'],2),speech(s['t'],s['e']),s['k'],vis,an,why])
w('Storyboard.csv',['Sahna','Boshlanish','Tugash','Davomiylik (s)','Asl nutq (transkripsiya)','Tur','Kadr','Animatsiya','Nega kerak'],rows)
rows=[]
for n,s in enumerate(clips,1):
    a=al(s); i=s['yt']['id']; m=meta[i]; L,r=lic(a)
    rows.append([n,url(i),m['channel'],m['title'],tc(s['yt']['at']),tc(s['yt']['at']+s['e']-s['t']),tc(s['t']),tc(s['e']),round(s['e']-s['t'],2),W[a][0]+'. Kanal, nom va kadr matni solishtirildi',f'{L}. Xavf: {r}','loader.to (brauzer orqali)',s['label']])
w('YouTube_Footage_Sources.csv',['#','YouTube URL','Kanal','Video nomi','Manbada boshlanish','Manbada tugash','Videoda boshlanish','Videoda tugash','Uzunlik (s)','Autentiklik holati (kadrda nima/kim)','Litsenziya / Fair Use','Yuklash usuli','Ekrandagi yozuv'],rows)
by=defaultdict(list)
for s in clips: by[al(s)].append(s)
if 'usd2' in by: by['usd']+=by.pop('usd2')
rows=[]
for a,v in by.items():
    i=v[0]['yt']['id']; m=meta[i]
    rows.append([W[a][0],url(i),'YouTube video',f"Kanal: {m['channel']}; nomi: “{m['title']}”; kadrlar ko‘z bilan tekshirildi",lic(a)[0],'; '.join(yts(s['t']) for s in v)])
H=[('Semafor sarlavhasi','https://www.semafor.com/article/06/11/2026/chinas-reduced-oil-purchases-help-keep-global-prices-lower','5:59'),('Fortune sarlavhasi','https://fortune.com/2026/06/10/oil-prices-stable-china-imports-strait-of-hormuz-iran-war/','6:02'),('The National sarlavhasi','https://www.thenationalnews.com/business/energy/2026/06/01/how-china-is-quietly-calming-global-oil-markets/','7:39'),('CFR sarlavhasi','https://www.cfr.org/articles/the-import-cut-beijing-did-not-order','7:46'),('Reuters / The Standard sarlavhasi','https://www.thestandard.com.hk/finance/article/326493/China-orders-immediate-ban-on-March-fuel-exports-sources-say','8:14'),('IEA sarlavhasi','https://iea.org/news/iea-member-countries-to-carry-out-largest-ever-oil-stock-release-amid-market-disruptions-from-middle-east-conflict','4:39'),('CREA / GEM sarlavhasi','https://energyandcleanair.org/','9:17'),('Atlantic Council sarlavhasi','https://www.atlanticcouncil.org/blogs/econographics/the-axis-of-evasion-behind-chinas-oil-trade-with-iran-and-russia/','14:03'),('Columbia CGEP sarlavhasi','https://www.energypolicy.columbia.edu/how-xi-jinping-turned-oil-from-a-weakness-into-a-geopolitical-weapon/','22:49')]
for n,u,t in H: rows.append([n,u,'maqola sarlavhasi (matn, qayta terilgan karta)','sahifa sarlavhasi yoki qidiruv natijasi bilan solishtirildi','faqat sarlavha iqtibosi',t])
rows.append(['Brent narxi grafigi','https://fred.stlouisfed.org/series/DCOILBRENTEU','ma’lumot','FRED qatori','AQSH EIA, public domain','; '.join(yts(s['t']) for s in sc if s['k']=='chart')])
rows.append(['Xaritalar','https://www.naturalearthdata.com/','xarita','Natural Earth (world-atlas)','public domain','; '.join(yts(s['t']) for s in sc if s['k']=='map')])
w('Authentic_Media_Sources.csv',['Shaxs / voqea','URL','Media turi','Haqiqiylik dalili','Litsenziya / huquq','Videodagi vaqt'],rows)
MU=['Impending Boom','Deep Haze','Interloper','Long Note Two','The Complex','Crypto','Dark Times','Lightless Dawn','Echoes of Time v2','Ossuary 5 - Rest']
d=['FOOTAGE SOURCES / VIDEO MANBALARI','','Videoda ishlatilgan parchalarning asl manbalari (barcha huquqlar egalariga tegishli):','']
for a,v in by.items(): i=v[0]['yt']['id']; m=meta[i]; d.append(f"{yts(v[0]['t'])} {m['channel']}: {m['title'].replace('<','').replace('>','')}\nhttps://youtu.be/{i}")
d+=['','MAQOLA VA MA’LUMOTLAR']+[f'{t} {n}: {u}' for n,u,t in H]+['Brent narxi: EIA / FRED, https://fred.stlouisfed.org/series/DCOILBRENTEU','Xarita: Natural Earth, https://www.naturalearthdata.com/','','MUSIQA','Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/',', '.join(MU),'','Parchalar sharh, tahlil va axborot maqsadida qisqa shaklda, manbasi ko‘rsatilib ishlatilgan.']
txt='\n'.join(d); open(O+'/YouTube_Description_Sources.txt','w').write(txt)
# qisqa variant: YouTube tavsifi chegarasi 5000 belgi
k=['FOOTAGE SOURCES / VIDEO MANBALARI']+[f"{meta[v[0]['yt']['id']]['channel']}: https://youtu.be/{v[0]['yt']['id']}" for v in by.values()]+['Brent: EIA/FRED. Xarita: Natural Earth.','Music: Kevin MacLeod (incompetech.com), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/']
ks='\n'.join(k); open(O+'/YouTube_Description_Sources.txt','w').write('=== 1-QISM. TAVSIFGA QO‘YISH UCHUN (YouTube chegarasi 5000 belgi) ===\n\n'+ks+'\n\n=== 2-QISM. TO‘LIQ RO‘YXAT (birinchi izohga yoki alohida sahifaga) ===\n\n'+txt+'\n')
tot=sum(s['e']-s['t'] for s in clips)
f=['# Fair Use bahosi','','Bu yuridik maslahat emas. Manbani yozish ruxsat o‘rnini bosmaydi. Hech bir OAV kanalidan litsenziya olinmagan. YouTube Content ID parchalarni topib, daromadni to‘xtatishi yoki videoni bloklashi mumkin, ayniqsa AP, Reuters, NBC, CNN, WSJ va Bloomberg kadrlarida.','',f'Jami {len(clips)} parcha, {tot:.0f} soniya, {len(by)} manba. Eng uzun parcha {max(s["e"]-s["t"] for s in clips):.1f} s, o‘rtacha {tot/len(clips):.1f} s. Asl ovoz ishlatilmagan.','','Umumiy omillar:','- Maqsad: diktor sharhi va tahlili uchun; lekin kanal daromad olsa, bu foydalanuvchiga qarshi omil.','- Asar tabiati: asosan faktik yangilik kadrlari.','- Hajm: parchalar qisqa. Bir manbadan ko‘p olingan joylarda xavf oshadi.','- Bozorga ta’siri: AP, Reuters va arxivlar aynan kadr sotadi, shuning uchun xavf yuqori.','- Ba’zi kadrlarning chetidagi yozuv va tasmalar kesilgan; asl kanal nomi har parchada ekranda turadi.','','| Manba | Kanal | Parcha | Jami, s | Asl videodan ulushi | Huquq holati | Xavf |','|---|---|---|---|---|---|---|']
import subprocess
dl=sys.argv[3] if len(sys.argv)>3 else None
for a,v in sorted(by.items(),key=lambda x:-sum(s['e']-s['t'] for s in x[1])):
    i=v[0]['yt']['id']; m=meta[i]; T=sum(s['e']-s['t'] for s in v); L,r=lic(a); q='?'
    if dl: q=f"{100*T/float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{dl}/{i}.mp4'],capture_output=True,text=True).stdout):.0f} %"
    f.append(f"| [{W[a][0]}]({url(i)}) | {m['channel']} | {len(v)} | {T:.1f} | {q} | {L} | {r} |")
f+=['','Xavfni kamaytirish: 1) “yuqori” qatordagi kadrlarga AP Archive, Reuters va boshqalardan litsenziya olish; 2) yoki ularni White House, US Navy va original grafikalar bilan almashtirish; 3) videoni avval “Private” yuklab, YouTube Studio tekshiruvini ko‘rish.']
open(O+'/Fair_Use_Assessment.md','w').write('\n'.join(f)+'\n')
print(len(sc),len(clips),len(by),round(tot),len(ks),'belgi; eng uzun',max(s['e']-s['t'] for s in clips))
