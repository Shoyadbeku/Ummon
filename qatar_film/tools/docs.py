"""Hujjatlarni src/shots.json va data/ dan yaratadi: python3 tools/docs.py"""
import json, csv, collections
D='deliverables/'; d=json.load(open('src/shots.json')); W=json.load(open('data/words.json')); Y=json.load(open('data/yt.json'))
F={l.split()[0][:-4]:(l.split()[1].replace(',','x'),float(l.split()[2])) for l in open('data/yt_files.txt') if len(l.split())>2}
tc=lambda t:f'{int(t//60):02d}:{t%60:05.2f}'
def table(name,head,rows):
    with open(D+name,'w',newline='',encoding='utf-8-sig') as f: w=csv.writer(f);w.writerow(head);w.writerows(rows)
STRIKE='https://commons.wikimedia.org/wiki/File:Israeli_strike_on_Hamas_headquarters_in_Qatar.webm'
NOTE={ # haqiqiylik izohi, tur, xavf
'M08hrBELgCM':('Sobiq amir Xalifa vafoti haqidagi AP arxiv fayli; suratdagi shaxs sarlavha va tavsifda nomlangan','yangilik arxivi','yuqori'),
'w91JRmn_Elg':('1960-yillar Doha havaskor kinotasmasi; sanasi faqat yuklovchi yozuviga tayanadi','havaskor arxiv','oʻrta'),
'ZNSrCoqjV7w':('QatarEnergy rasmiy kanalining Ras Laffan hujjatli filmi','korporativ film','oʻrta'),
'nwtsmARvNe8':('QatarEnergy LNG (sobiq Qatargas) rasmiy korporativ filmi, 2021','korporativ film','oʻrta'),
'tZS9IHdXZLg':('Shaxs — vazir Saad al-Kaabiy; kadr 2022-yilgi anjumandan (orqa fonda sana koʻrinadi), 2026-yil bayonoti kadri EMAS, ekranda «Arxiv 2022» deb belgilangan','yangilik','yuqori'),
'fW2GpdE2fLw':('Shard va Temza havodan; bino shakli va joylashuvi aniq tanib olinadi','sayohat videosi','oʻrta'),
'ndLvxG1voRk':('Sarlavha va tavsif: B-52 lar Al-Udayd bazasiga keladi. AQSh harbiy kadri boʻlishi ehtimoli bor, lekin mustaqil tasdiqlanmagan','harbiy','past–oʻrta'),
'qhgv4jAexaE':('Harrods binosi va yozuvi kadrda koʻrinadi','sayohat videosi','oʻrta'),
'QGOlDFEWl4U':('2010-yilgi Harrods sotuvi haqidagi Bloomberg syujeti','yangilik arxivi','yuqori'),
'cTjfQEu6U4I':('AFP: Ras Laffan, 2026-yil mart zarbasidan keyingi yongʻin','yangilik','yuqori'),
'G7X4E82DcWQ':('Sobiq amir Hamad dafni haqidagi Al Jazeera reportaji. 7:27 dagi raketa kadri: diktor matni boʻyicha Eronning Qatardagi AQSh nishonlariga hujumi, amir vafoti eʼlonidan bir necha soat oldin','yangilik','yuqori'),
'YROLcyT_A7k':('AP: Tramp, 2017-yil 9-iyun — aynan audioda aytilgan bayonot','yangilik arxivi','yuqori'),
'QPaGtOLkUt8':('400–500 raqami aytilgan suhbatning oʻzi (H. at-Tavadiy, 2022-yil noyabr)','suhbat','yuqori'),
'EQsvaQ5fe_M':('PSJ jamoasi Park de Prens stadionida (Le Figaro)','sport yangiligi','yuqori'),
'9gKOHP5bB-g':('Argentina muxlislari 2022-yil finali kuni stadion oldida (oʻyin translyatsiyasi emas)','yangilik','yuqori')}
def note(i): return NOTE.get(i,(f'Rasmiy kanal; sarlavha: «{Y[i][0]}»','yangilik','yuqori'))
clips=[s for s in d['shots'] if s['kind']=='clip']; yt=[s for s in clips if s['name'] in Y]
# Storyboard
rows=[]
for s in d['shots']:
    a,b=s['s']/30,s['e']/30; sp=' '.join(w[0] for w in W if a<=(w[1]+w[2])/2<b); y=s['name'] in Y
    foot=(f"{Y[s['name']][1]}: {Y[s['name']][0]} (https://www.youtube.com/watch?v={s['name']} @ {tc(s['p']['in'])})" if y else STRIKE if s['kind']=='clip' else f"Remotion grafikasi: {s['name']}")
    an={'cut':'kesma','serr':'Qatar bayrogʻi tishlari','zoom':'zoom','whip':'tez surish','flash':'chaqnash','dark':'qoraytirish'}.get(s['tr'],s['tr'])
    rows.append([s['i']+1,sp,tc(a),tc(b),f'{b-a:.2f}',foot,f"kirish: {an}; "+('sekin zoom, manba yorligʻi' if s['kind']=='clip' else 'harakatli sahna'),s['why']])
table('Storyboard.csv',['Sahna','Asl nutq matni','Boshlanish','Tugash','Davomiylik (s)','Footage / vizual','Animatsiya','Nega aynan shu kadr'],rows)
FU='Mualliflik huquqi bilan himoyalangan; qisqa, ovozsiz, sharh ostida — Fair Use asosi (kafolatlanmagan)'
table('YouTube_Footage_Sources.csv',['YouTube havolasi','Kanal','Asl sarlavha','Asl timestamp','Yakuniy videodagi timestamp','Ishlatilgan davomiylik (s)','Haqiqiyligini tasdiqlash','Litsenziya / Fair Use','Yuklab olish usuli','Ekrandagi manba yozuvi'],
 [[f"https://www.youtube.com/watch?v={s['name']}",Y[s['name']][1],Y[s['name']][0],f"{tc(s['p']['in'])}–{tc(s['p']['in']+(s['e']-s['s'])/30)}",f"{tc(s['s']/30)}–{tc(s['e']/30)}",f"{(s['e']-s['s'])/30:.2f}",note(s['name'])[0],FU,f"loader.to ({F[s['name']][0]})",s['label']] for s in yt])
use=collections.OrderedDict()
for s in yt: use.setdefault(s['name'],[]).append(s)
at=lambda *n:'; '.join(tc(s['s']/30) for s in d['shots'] if s['name'] in n)
cop='Copernicus Sentinel maʼlumotlari — erkin foydalanish, manba koʻrsatish shart'
sat=[('Jeneva','S2A_31TGM_20250530',tc(9.1)),('Al-Udayd harbiy bazasi','S2C_39RWH_20251015',tc(248.33)+'; '+tc(402.1)),('Salva chegara punkti','S2B_39RVH_20251129',at('Food40')),('Doha','S2C_39RWJ_20260222','loyihada bor'),('Lusayl stadioni','S2C_39RWJ_20250319',at('Infra300')),('London va Hitrou','S2C_30UXC_20250619',tc(155.5)+'; '+tc(211.9)),('Ras Laffan, zarbadan oldin','S2C_39RWJ_20260314',at('RasTarget')),('Ras Laffan, dekabr (RGB va SWIR)','S2B_39RWJ_20261214',at('SatDec'))]
M=[[Y[i][0],f'https://www.youtube.com/watch?v={i}','video',note(i)[0],FU,'; '.join(tc(s['s']/30) for s in v)] for i,v in use.items()]
M+=[['Dohadagi zarba, 2025-yil 9-sentyabr',STRIKE,'video','Wikimedia Commons fayl nomi va tavsifi','Commons sahifasida jamoat mulki deb belgilangan (mustaqil tekshirilmagan)',tc(388.9)],
 ['Fors koʻrfazidagi arab marvaridchilari','https://commons.wikimedia.org/wiki/File:Arab_pearl_divers_in_the_Persian_Gulf.jpg','foto','Commons fayl nomi; aynan Qatar ekani tasdiqlanmagan, ekranda «Fors koʻrfazi» deb yozilgan','XX asr boshi surati, jamoat mulki boʻlishi kutiladi; litsenziya sahifasi 429 xatosi sabab ochilmadi — nashrdan oldin tekshiring',tc(68.3)]]
M+=[[n,f'https://registry.opendata.aws/sentinel-2-l2a-cogs/ — sahna {i}','sunʼiy yoʻldosh surati','Sahna identifikatori va koordinatasi boʻyicha',cop,t] for n,i,t in sat]
M+=[['Tungi Doha, ISS (iss072e519924, iss073e0134569, iss068e026585, iss074e0150095)','https://eol.jsc.nasa.gov/','foto','NASA rasm raqami','NASA — jamoat mulki',tc(31.3)+' va b.'],['Fors koʻrfazi / Hormuz (s35-27-016, s04-37-716)','https://eol.jsc.nasa.gov/','foto','NASA rasm raqami','NASA — jamoat mulki',at('SeaGlow')+' va b.'],['Xarita fonlari (Blue Marble, Black Marble)','https://earthdata.nasa.gov/gibs','xarita','NASA GIBS','NASA — jamoat mulki','barcha xaritalar'],['Davlat va viloyat chegaralari','https://www.naturalearthdata.com/','xarita','Natural Earth','jamoat mulki','barcha xaritalar'],
 ['«Revealed: 6,500 migrant workers…» maqolasi','https://www.theguardian.com/global-development/2021/feb/23/revealed-migrant-worker-deaths-qatar-fifa-world-cup-2022','hujjat (sahifa surati)','The Guardian sayti','Sarlavha iqtibosi — Fair Use asosi',at('GuardianDoc')],['14353-farmon matni, Federal Register 6.10.2025 (90 FR 48143)','https://www.govinfo.gov/app/details/FR-2025-10-06/2025-19483','hujjat','govinfo.gov','AQSh hukumati hujjati — jamoat mulki',at('OrderDoc')],
 ['Musiqa va tovush effektlari','audio/synth_score.py','audio','Shu loyiha uchun noldan sintez qilingan','Original — uchinchi tomon yozuvi yoʻq','butun film']]
table('Authentic_Media_Sources.csv',['Shaxs / voqea','Asl manba URL','Media turi','Haqiqiyligini tasdiqlovchi maʼlumot','Litsenziya / foydalanish huquqi','Ishlatilgan timestamp'],M)
o=['VIDEO MANBALARI / FOOTAGE SOURCES','']+[f'• {Y[i][1]} — {Y[i][0]}\n  https://www.youtube.com/watch?v={i}' for i in use]
o+=['','BOSHQA MANBALAR',f'• Wikimedia Commons — {STRIKE}','• Wikimedia Commons — https://commons.wikimedia.org/wiki/File:Arab_pearl_divers_in_the_Persian_Gulf.jpg','• Contains modified Copernicus Sentinel data 2025–2026 (ESA)','• NASA (GIBS, ISS / Earth Science and Remote Sensing Unit) · Natural Earth','• The Guardian, 23.02.2021: https://www.theguardian.com/global-development/2021/feb/23/revealed-migrant-worker-deaths-qatar-fifa-world-cup-2022','• Executive Order 14353: https://www.govinfo.gov/app/details/FR-2025-10-06/2025-19483','• Musiqa va tovush effektlari: shu video uchun yaratilgan original','','Video kadrlar sharh, tahlil va taʼlim maqsadida qisqa parchalarda ishlatilgan. Barcha huquqlar egalariga tegishli.']
open(D+'YouTube_Description_Sources.txt','w').write('\n'.join(o)+'\n')
# Fair use
sec=lambda v:sum(s['e']-s['s'] for s in v)/30
L=['# Fair Use baholash','','> Bu yuridik xulosa emas. Fair Use himoya argumenti: uni faqat sud hal qiladi. YouTube Content ID esa avtomatik ishlaydi va videoni bloklashi, daromadini egasiga oʻtkazishi yoki strike berishi mumkin.','',f'Jami YouTube kadri: **{sec(yt):.1f} s / 522 s ({sec(yt)/5.22:.0f} %)**, {len(use)} manba, {len(yt)} parcha, eng uzuni {max(s["e"]-s["s"] for s in yt)/30:.2f} s. Qolgani original grafika, xarita, ochiq maʼlumot.','','## Toʻrt omil','','1. **Maqsad:** kadrlar tarixiy-tahliliy hikoyaga dalil sifatida, original matn, grafika va montaj ichida. Kanal monetizatsiya qilinsa, tijoriy foydalanish bu omilni zaiflashtiradi.','2. **Asar tabiati:** asosan faktik yangilik. Korporativ va sayohat videolari ijodiyroq.','3. **Hajm:** bir manbadan eng kam zarur qism (jadvalda foizi bor), asl ovozlarsiz.','4. **Bozorga taʼsir:** asl videoni almashtirmaydi. Lekin AP, AFP, Bloomberg arxiv kadrlarini **litsenziya bilan sotadi**, shu sababli bu omil ularning foydasiga ishlashi mumkin.','','Manbani koʻrsatish odob va shaffoflik uchun kerak, ammo oʻzi ruxsat oʻrnini bosmaydi.','','## Manbalar boʻyicha','','| Manba | Turi | Ishlatildi (s) | Asl videodan | Xavf |','|---|---|---|---|---|']
for i,v in sorted(use.items(),key=lambda x:-sec(x[1])): L.append(f"| [{Y[i][1]}: {Y[i][0][:60].replace('|','/')}](https://youtu.be/{i}) | {note(i)[1]} | {sec(v):.1f} | {sec(v)/F[i][1]*100:.1f} % | {note(i)[2]} |")
L+=['','## Tavsiya','','- Avval videoni **«Private / Unlisted»** holatda yuklab, YouTube «Checks» natijasini kuting.','- AP, AFP, Bloomberg, Le Figaro daʼvo qilsa: shu kadrni `tools/shots.py` da grafikaga almashtiring yoki litsenziya oling.','- Tijoriy, xavfsiz nashr uchun AP va AFP kadrlariga litsenziya olish yagona ishonchli yoʻl.']
open(D+'Fair_Use_Assessment.md','w').write('\n'.join(L)+'\n')
un=[i for i in F if i not in use]
L=['# YouTube yuklab olish hisoboti','','- **Usul:** loader.to sahifasi (siz aytganingizdek): havola qoʻyildi, format tanlandi, sayt bergan tayyor fayl olindi. Login, parol, DRM yoki pullik himoya chetlab oʻtilmadi.','- **Muhim:** YouTube foydalanish shartlari uchinchi tomon orqali yuklab olishga umuman ruxsat bermaydi. Bu xavf sizning qaroringiz bilan qabul qilingan; eng toza yoʻl — egasidan fayl yoki litsenziya olish.','- Baʼzi asl videolar past sifatda (640×360 – 854×480): bu arxivning oʻz sifati, sunʼiy oshirilmagan.','',f'## Ishlatilganlar ({len(use)})','','| ID | Kanal | Sifat | Davomiyligi | Holat |','|---|---|---|---|---|']+[f'| {i} | {Y[i][1]} | {F[i][0]} | {F[i][1]:.0f} s | yuklandi, ishlatildi |' for i in use]+['',f'## Yuklangan, lekin ishlatilmagan ({len(un)})','','Sabablari: suv belgili stok kadr, mavzuga aloqasizlik, boshqa voqea yoki takror.','',', '.join(f'`{i}`' for i in un)+'.']
open(D+'YouTube_Download_Report.md','w').write('\n'.join(L)+'\n')
open(D+'Missing_Authentic_Footage.md','w').write('''# Topilmagan haqiqiy kadrlar

Quyidagilar uchun ishonchli, foydalansa boʻladigan haqiqiy kadr topilmadi. Oʻxshash kadr qoʻyilmadi, oʻrniga original grafika yoki sunʼiy yoʻldosh surati ishlatildi.

| Vaqt | Nima kerak edi | Oʻrniga nima bor |
|---|---|---|
| 00:09 | Amir Xalifa Jenevada, 1995 | Jenevaning Sentinel-2 surati (2025) va Xalifaning AP arxivi |
| 00:15 | Taxt olinganini bildirgan xabar | Grafik telegramma, ekranda «haqiqiy hujjat emas» yozuvi bilan |
| 00:59 | 1920-yillar Dohasi | Topilgan eng eski kadr: 1960-yillar, sanasi yozilgan |
| 01:06 | Qatar marvaridchilari | Fors koʻrfazi marvaridchilari arxiv surati; aynan Qatar ekani tasdiqlanmagan |
| 01:13 | Yaponiyada madaniy marvarid | Xarita |
| 01:23–01:33 | Aholining koʻchib ketishi, 1940-yillar | Xarita va hisoblagich |
| 01:37 | Shell 1971-yilda konni topgani | Animatsion kon xaritasi |
| 02:10 | 1972-yil: Ahmad ovda, taxt almashuvi | Xarita va lochin grafikasi |
| 02:23–02:45 | Ota-oʻgʻil daʼvosi, London sudi, 1996-yil fitnasi | Grafika va Londonning sunʼiy yoʻldosh surati |
| 03:32 | Hitrou ulushi bitimi | Hitrouning sunʼiy yoʻldosh surati |
| 04:42 | 2017-yil aloqalar uzilgan kun | Nomlar bilan sinxron animatsion xarita |
| 05:14 | Samolyot ichidagi sigirlar | Animatsiya, keyin Qatarga kelgan haqiqiy sigirlar (AFP) |
| 06:33 | Farmon imzolangan lahza | Farmonning haqiqiy matni |
| 06:50 | Eron raketalarining aniq yoʻnalishi | Xarita, «yoʻnalishlar sxematik» yozuvi bilan |
| 07:01 | Aynan qaysi liniyalar shikastlangani | Sxema, joylashuvi shartli |
| 07:08 | al-Kaabiyning 2026-yilgi bayonoti | Vazirning 2022-yilgi kadri, «Arxiv 2022» yorligʻi bilan |

**Commons cheklovi:** Wikimedia Commons serveri koʻp soʻrovga 429 xatosi qaytardi. Shu sabab bir nechta mos ochiq surat (masalan, 1972-yil Ahmad va Xalifa surati) olinmadi. Cheklov chetlab oʻtilmadi.
''')
import os; print(len(rows),len(yt),len(use),sorted(os.listdir(D)),f'{sec(yt):.1f}')
