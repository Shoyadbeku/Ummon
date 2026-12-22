# -*- coding: utf-8 -*-
"""CSV / MD / TXT deliverables generated from the real timeline. usage: reports.py <out_dir>"""
import json,csv,sys,os,re,glob
sys.path.insert(0,'tools')
from storyboard import PH
from sources import CRED,YT
O=sys.argv[1];os.makedirs(O,exist_ok=True)
T=json.load(open('proj/src/data/timeline.json'))['scenes'];CU=[l.rstrip('\n').split('|') for l in open('tools/transcript_uz.txt') if l.strip()]
cm=json.load(open('commons.json'));cm.update({k:v for k,v in json.load(open('commons2.json')).items() if k not in cm});IN=json.load(open('inat/meta.json'))
N=lambda s:re.sub(r'[^A-Za-z0-9]+','',s.encode('ascii','ignore').decode())
CI={N(k[5:].rsplit('.',1)[0]):(k,v) for k,v in cm.items()}
tc=lambda t:f"{int(t//60):02}:{t%60:05.2f}"
def said(a,b):
    return ' '.join(t for s,e,t in CU if min(float(e),b)-max(float(s),a)>0.25 or (float(s)>=a and float(e)<=b))
def info(s_src,k):
    """-> kind,title,url,evidence,licence"""
    if s_src in YT: y=YT[s_src];return('YouTube videosi (qisqa parcha)' if k!='p' else 'YouTube videosining ochiq kadri',f"{y['title']} — {y['channel']}",y['url'],y['ev'],'Mualliflik huquqi himoyasida; litsenziya olinmagan (qarang: Fair_Use_Assessment.md)')
    if s_src in ('b26','c41'): c=CRED[s_src];return(c['kind'],c['title'],c['url'],c['ev'],c['lic'])
    f,c=PH[s_src]
    if c in YT: return info(c,'p')
    cr=CRED[f if c=='inat' else c]
    if f.startswith('inat/'): m=IN[f];return('Foto',f"{m['taxon']} — {m['name']}, {m['date']}",m['url'],cr['ev'],cr['lic'])
    base=os.path.basename(f)[:-4];h=CI.get(N(base))
    if h: return('Foto',h[0][5:],h[1]['page'],cr['ev'],cr['lic'])
    i=re.search(r'(\d{9,})',base);
    return('Foto',base.replace('_',' ').strip(),'https://commons.wikimedia.org/w/index.php?search='+(i.group(1) if i else base)+'&ns6=1',cr['ev'],cr['lic'])
SUB=lambda s:PH[s][1] if s in PH and PH[s][1] in YT else s
MV={'v':'manba kamerasi + sekin zoom','f':'arxiv kadri, asl nisbatda','p':'2.5D parallax / sekin kamera','m':'xarita bo‘ylab uchish','g':'grafika animatsiyasi'}
GN=dict(cards='Ikon-kartochkalar',title='Kinetik sarlavha',name='Kinetik sarlavha: orol nomi',map35='Xarita: Itanhaém–orol ≈35 km',area='43 ga infografika',species='Ilmiy nom',endemic='Xarita: yagona yashash joyi',years='Hisoblagich ≈11 000 yil',prey='O‘lja infografikasi',lancehead='Nom sarlavhasi',venom='Zahar ta’siri: 3 karta',rumors='Namunaviy sarlavhalar',sqm='1 m² da’vosi infografikasi',pop='Populyatsiya bahosi shkalasi',timeline='Mayoq vaqt chizig‘i',proof='“Dalil yetarli emas”',split='Bo‘lingan ekran: ikki ilon turi',article='2026-yilgi maqola sahifasi',dots='230 manba / 94%',rumors2='Sarlavhalar “NOTO‘G‘RI”',cr='IUCN shkalasi: CR',habitat='Yashash hududi xaritasi',cta='Izoh / obuna',credits='Manbalar titri')
rows=[];use={};yt=[];SRC={}
for s in T:
    src=s.get('src');k=s['k'];lst=[]
    if src: lst.append((src,'p' if src in PH else k,s.get('label')))
    if s.get('g')=='split': lst=[('olm2','p',s['labelL']),('dips1','p',s['labelR'])]
    if s.get('g') in('map35','area','endemic','habitat') or s.get('file')=='satzoom': lst.append(('eox','x',s['label']))
    if s.get('overlay')=='sea': lst.append(('terr','x',s['label']))
    if s.get('g') in('article','dots'): lst.append(('aabc','x',CRED['aabc']['label']))
    I=[]
    for q,kk,l in lst:
        z=(CRED[q]['kind'],CRED[q]['title'],CRED[q]['url'],CRED[q]['ev'],CRED[q]['lic']) if kk=='x' else info(q,kk)
        I.append(z);u=use.setdefault(z[2],[z,[],l]);u[1].append((s['s'],s['e']))
        y=SUB(q)
        if y in YT: yt.append((y,s,kk))
    rows.append([f"{s['i']+1:03}",tc(s['s']),tc(s['e']),f"{s['e']-s['s']:.2f}",said(s['s'],s['e']),' + '.join(z[0] for z in I) or 'Neytral grafika',' + '.join(z[1] for z in I) or '—',' ; '.join(z[2] for z in I),(tc(s['in']) if 'in' in s else ''),(s.get('label') or ' / '.join(filter(None,(s.get('labelL'),s.get('labelR')))) or ('Manba: Borges, Banci, Marques — An. Acad. Bras. Ciênc., 2026' if s.get('g')=='dots' else '')),MV[k],GN.get(s.get('g'),'')+((' | lower third: '+s['tag']) if s.get('tag') else '')+((' | shtamp: '+s['stamp']) if s.get('stamp') else '')+(' | dengiz sathi hisoblagichi' if s.get('overlay') else ''),{'whoosh1':'zoom-blur + whoosh','whoosh2':'zoom-blur + whoosh','impact':'zoom-blur + impact','riser':'cut + riser'}.get(s.get('sfx'),'cut'),s.get('why') or GN.get(s.get('g')) or 'shu paytda aytilayotgan orol / tur / joyni ko‘rsatadi'])
def w(n,h,R):
    with open(f'{O}/{n}','w',encoding='utf-8-sig',newline='') as f: c=csv.writer(f);c.writerow(h);c.writerows(R)
w('Storyboard.csv',['Sahna','Boshlanish','Tugash','Davomiylik (s)','Shu paytdagi matn','Vizual turi','Manba nomi','Manba URL','Manbadagi vaqt','Ekrandagi manba yozuvi','Kamera','Grafika','O‘tish','Nega kerak'],rows)
span=lambda L:'; '.join(f'{tc(a)}–{tc(b)}' for a,b in L)
w('Authentic_Media_Sources.csv',['Shaxs / obyekt / voqea','Manba URL','Media turi','Autentiklik dalili','Litsenziya / huquq holati','Muallif yozuvi','Videoda ishlatilgan vaqt'],[[z[1],u,z[0],z[3],z[4],l or '',span(L)] for u,(z,L,l) in use.items()])
R=[]
for id,s,kk in yt:
    y=YT[id];R.append([y['url'],y['channel'],y['title'],tc(s['in'])+'–'+tc(s['in']+(s['e']-s['s'])*s.get('speed',1)) if 'in' in s and id=='kjaz0mynQvk' else 'YouTube avtomatik kadri (aniq vaqti ko‘rsatilmaydi)',tc(s['s'])+'–'+tc(s['e']),f"{s['e']-s['s']:.2f}",'harakatli parcha' if id=='kjaz0mynQvk' else 'harakatsiz kadr',y['ev'],y['why'],'Litsenziya olinmagan; Fair Use bahosi: '+y['risk']+' xavf','Internet Archive (1080p nusxa)' if id=='kjaz0mynQvk' else 'i.ytimg.com ochiq kadri',y['label']])
w('YouTube_Footage_Sources.csv',['Original YouTube URL','Kanal','Video nomi','Original timestamp','Yakuniy video timestamp','Davomiylik (s)','Media turi','Autentiklik','Nega kerak','Huquq / Fair Use','Olish usuli','Ekrandagi yozuv'],R)
used={id for id,_,_ in yt};vt=sum(s['e']-s['s'] for i,s,_ in yt if i=='kjaz0mynQvk');vn=sum(1 for i,_,_ in yt if i=='kjaz0mynQvk');st=sum(s['e']-s['s'] for i,s,_ in yt if i!='kjaz0mynQvk')
d="ILONLAR OROLI — Ilha da Queimada Grande, Braziliya\n\nBraziliya sohilidan taxminan 35 km uzoqlikdagi 43 gektarlik orol va faqat shu yerda yashaydigan oltin nayzabosh (Bothrops insularis) haqida hujjatli video.\n\nFOOTAGE SOURCES / VIDEO MANBALARI\n"
for id in YT:
    if id in used: y=YT[id];d+=f"• {y['channel']} — {y['title']}\n  {y['url']}\n"
d+="\nARXIV FILMLAR\n"+''.join(f"• {CRED[k]['title']}: {CRED[k]['url']}\n" for k in('b26','c41'))+"\nSURATLAR\n"
for u,(z,L,l) in use.items():
    if z[0]=='Foto': d+=f"• {l.replace('Foto: ','')} — {u}\n"
d+="\nXARITA, MA’LUMOT VA ILMIY MANBALAR\n• Sentinel-2 cloudless – https://s2maps.eu by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 & 2017)\n• Terrain Tiles: https://registry.opendata.aws/terrain-tiles/\n• Borges, Banci, Marques (2026), An. Acad. Bras. Ciênc. 98(1): https://doi.org/10.1590/0001-3765202620250488\n• Agência FAPESP: https://agencia.fapesp.br/37723\n\nMusiqa va tovush effektlari shu video uchun yaratilgan. Suratlarga kadrlash va yengil kamera harakati berilgan.\nMualliflik huquqi tegishli egalarida. Kadrlar sharhlash va ta’lim maqsadida qisqa iqtibos sifatida keltirilgan; manba ko‘rsatish ruxsat o‘rnini bosmaydi.\n"
open(f'{O}/YouTube_Description_Sources.txt','w').write(d)
f=f"""# Fair Use / mualliflik huquqi bahosi

**Bu yuridik xulosa emas.** Manbani ko‘rsatish ruxsat o‘rnini bosmaydi, Fair Use esa AQSh huquqidagi himoya vositasi bo‘lib, kafolat emas. YouTube materiallari uchun egalaridan ruxsat **olinmagan**.

## Hajm
- VICE filmidan {vn} ta parcha, jami **{vt:.0f} soniya** (28 daqiqalik filmning ≈{vt/1682.7*100:.0f}%), bitta parcha {max(s['e']-s['s'] for i,s,_ in yt if i=='kjaz0mynQvk'):.1f} s dan oshmaydi, asl ovozi ishlatilmagan.
- Boshqa kanallardan faqat harakatsiz kadrlar, jami {st:.0f} soniya.

## Har bir manba
| Manba | Maqsad | Asar turi | Hajm | Bozorga ta’sir | Xavf |
|---|---|---|---|---|---|
"""
for id in YT:
    if id in used:
        n=[s for i,s,_ in yt if i==id];y=YT[id];f+=f"| [{y['channel']}]({y['url']}) | {y['why']} | hujjatli/faktik | {len(n)} ta, {sum(s['e']-s['s'] for s in n):.1f} s | asl asarni almashtirmaydi | **{y['risk']}** |\n"
f+="""
## Eng katta xavf
**VICE.** Eng ko‘p ishlatilgan himoyalangan manba. Bunday hajm Content ID da’vosi yoki strike keltirishi mumkin. E’londan oldin ruxsat so‘rang; da’vo kelsa, `YouTube_Footage_Sources.csv` dagi vaqtlar bo‘yicha parchalarni almashtiring.

**1926 va 1941-yil filmlari.** Internet Archive sahifalarida litsenziya ko‘rsatilmagan. Eski va davlat/institut ishlab chiqarishi bo‘lgani uchun xavf past deb baholandi, lekin jamoat mulki ekani tasdiqlanmagan.

**CC suratlar.** Ishlatish mumkin, lekin tavsifda muallif va litsenziya ko‘rsatilishi shart (tayyor: `YouTube_Description_Sources.txt`). CC BY-SA suratlarning o‘zgartirilgan variantlari shu litsenziyada qoladi.
"""
open(f'{O}/Fair_Use_Assessment.md','w').write(f)
r="""# YouTube yuklab olish hisoboti

**Natija: snapyt.app orqali birorta ham video yuklab olinmadi.**

20 ta video sayt interfeysi orqali sinab ko‘rildi (oddiy tugma, muqobil havola, ovozsiz sifatlar). Sayt sifatlar ro‘yxatini ko‘rsatadi, lekin fayl berilmaydi: server 503, muqobil havola va Google havolalari 403 qaytaradi. Bu cheklovlar **chetlab o‘tilmadi**.

| Video | snapyt natijasi | Filmda ishlatilishi |
|---|---|---|
"""
ym=json.load(open('yf/meta.json'))
for l in sorted(glob.glob('yt/*.log')):
    id=os.path.basename(l)[:-4];m=ym.get(id) if isinstance(ym.get(id),dict) else {'title':(ym.get(id) or id)};r+=f"| [{m.get('title',id).replace('|','/')}](https://www.youtube.com/watch?v={id}) | yuklanmadi | {'harakatsiz ochiq kadr' if id in used else 'ishlatilmadi'} |\n"
r+=f"""
## O‘rniga nima qilindi
- **VICE, “Snake Island (Full Length Documentary)”**: [YouTube asl havolasi]({YT['kjaz0mynQvk']['url']}). Fayl YouTube’dan emas, Internet Archive’dagi ochiq 1080p nusxadan olindi: https://archive.org/details/SnakeIslandFullLengthDocumentary. U yerda litsenziya ko‘rsatilmagan, film huquqi VICE Media’da.
- **Boshqa kanallar**: YouTube’ning o‘zi ochiq beradigan kadr rasmlari (`i.ytimg.com`), harakatsiz.

## Rad etilganlari
- CNN (fiZ-Q2uqDBU): Ukrainadagi Ilon oroli haqida, boshqa joy.
- Earth Touch (Zc5CE-X5ZYI) va FX3vLbu0QnA: boshqa orollar.
- 5FRUaATJwAo: sun’iy yoki stok tasvirli.
"""
open(f'{O}/YouTube_Download_Report.md','w').write(r)
open(f'{O}/Missing_Authentic_Footage.md','w').write("""# Topilmagan haqiqiy kadrlar

| Matndagi joy | Nima topilmadi | O‘rniga nima qo‘yildi |
|---|---|---|
| 01:37–01:46, orol materikdan ajralishi | Tasvir bo‘lishi mumkin emas | Dengiz tubi ma’lumotidan hisoblangan xarita-model, ekranda “model” deb yozilgan |
| 03:58–04:12, mayoqchi va uning oilasi | 1909–1920-yillarda orolda yashagan oilaning tasdiqlangan surati | Mayoqning haqiqiy suratlari, VICE filmidagi oq-qora kadrlar va vaqt chizig‘i. Kadrdagi odamlar mayoqchi oilasi emas |
| 04:12–04:19, oila halok bo‘lgani haqidagi hikoya | Voqeaning ishonchli dalili yo‘q | Orolning tungi o‘rmoni va “AFSONA” shtampi. Voqea sahnalashtirilmadi |
| 02:36–02:44, odamni chaqish holati | Oltin nayzabosh chaqqan odamning hujjatli kadri | Butantan institutining 1926-yilgi filmi (zahar olish, zardob ukoli); sana va joy ekranda yozilgan. Kadrdagi ilon turi filmda aniq ko‘rsatilmagan |
| 02:04–02:15, qush ovlash lahzasi | Ov lahzasining erkin litsenziyali videosi | Orolda olingan ilmiy surat (O. Marques): ilon va yutilgan qush |
| 04:40–04:43, ikkinchi ilon turi | Dipsas albifrons’ning aynan oroldagi yuqori sifatli surati | Shu turning materikdagi surati; ekranda “materikda olingan surat” deb yozilgan |
| 03:43–03:49, noqonuniy ov | Ilon tutilayotgan payt | VICE filmidagi yashirin ilon savdogari bilan intervyu |
""")
print(len(rows),'shots',len(use),'sources; VICE',vn,round(vt,1),'YT stills',round(st,1)); print([ (z[1]) for u,(z,L,l) in use.items() if 'index.php' in u])
