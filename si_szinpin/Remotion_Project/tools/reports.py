"""shots.json + sources.json -> CSV/MD/TXT hisobotlar (Quality_Report.md dan tashqari). python3 reports.py <o'lchamlar.txt>"""
import json,csv,os,sys
H=os.path.dirname(os.path.abspath(__file__));O=H+'/../../';J=lambda n:json.load(open(f'{H}/../src/data/{n}.json'))
S=J('shots');Q=J('sources');CP=J('captions');RES=dict(l.split()[:2] for l in open(sys.argv[1]) if len(l.split())>1)
def tc(x):return '%02d:%02d:%05.2f'%(x//3600,x%3600//60,x%60)
def w(n,h,rows):
    with open(O+n,'w',encoding='utf-8-sig',newline='') as f:c=csv.writer(f);c.writerow(h);c.writerows(rows)
clips=[s for s in S if s['k']=='clip'];use={k:[s for s in clips if s['src']==k] for k in Q};use={k:v for k,v in use.items() if v}
# ovozda aytilgan vaqt bilan kadr vaqti farq qiladigan joylar
NOTE={18:'Kadrlar 1980-yillarniki; ovoz oldingi davr haqida',36:'Zamonaviy kadr; ovozda 1969-yil',37:'Zamonaviy kadr; ovozda 1969-yil',38:'Zamonaviy kadr; ovozda 1969-yil',41:'Bugungi ko‘rinish; ovozda 1970-yillar',65:'2020-yil iyul kadri; voqea 2012-yil fevralda bo‘lgan (joy aynan o‘sha)',66:'2020-yil iyul kadri; voqea 2012-yil fevralda bo‘lgan (joy aynan o‘sha)',73:'2022-yilgi nutq; shior 2013-yilda aytilgan',75:'2022-yil qurultoyi',136:'2022-yil qurultoyi; ovozda 2027-yil haqida',88:'Davos, 2015-yil',89:'2019-yil sentyabr; ovozda 2020-yil oktyabr'}
for i in(26,28,29,30,2,140):NOTE[i]='1968-yil umumiy olomon kadrlari; aynan Si oilasi emas'
FN={'CC BY':'YouTube’da Creative Commons BY deb belgilangan','FU':'Litsenziyasiz: iqtibos / Fair Use asosida'}
end=lambda s:(s['f']+s['d'])/30
w('YouTube_Footage_Sources.csv',['№','Original URL','Kanal','Video nomi','Original taymkod','Yakuniy taymkod','Davomiyligi (s)','Kadrda nima bor','Haqiqiylik izohi','Litsenziya / asos','Yuklash usuli','Ekrandagi manba yozuvi'],
 [[s['i']+1,Q[s['src']]['url']+f"&t={int(s['at'])}s",Q[s['src']]['channel'],Q[s['src']]['title'].replace('\n',' '),f"{tc(s['at'])}–{tc(s['at']+s['d']/30)}",f"{tc(s['f']/30)}–{tc(end(s))}",round(s['d']/30,2),s['why'],NOTE.get(s['i'],'Shaxs/joy/voqea mos'),FN[Q[s['src']]['lic']],'loader.to',s['label']] for s in clips])
w('Authentic_Media_Sources.csv',['Turi','Nima','URL yoki kelib chiqishi','Muallif / kanal','Sana','Litsenziya / asos','Filmda'],
 [['YouTube video',v['title'].replace('\n',' '),v['url'],v['channel'],v['date'] or 'ko‘rsatilmagan',FN[v['lic']],f"{len(use[k])} klip, {sum(s['d'] for s in use[k])/30:.1f} s"] for k,v in Q.items() if k in use]+
 [['Surat qirqimi (YouTube kadridan)',s['desc'],s['label'],'yozuvda','', 'manba videodagi asosda',tc(s['f']/30)] for s in S if s['k']=='g' and s.get('label')]+
 [['Xarita','Natural Earth konturlari (world-atlas, d3-geo)','https://www.naturalearthdata.com','Natural Earth','','Public domain','xarita sahnalari'],['Shrift','Montserrat, Playfair Display','https://fontsource.org','','','SIL OFL','hamma matn'],['Musiqa va SFX','Noldan sintez qilingan','tools/score.py','original','2026','original','butun film'],['Ovoz','Taqdim etilgan ovoz','foydalanuvchi fayli','','','foydalanuvchiniki','00:00–08:55']])
def nar(s):
    a,b=s['f']/30,end(s);return ' '.join(x for c in CP for q,x in c['w'] if a-.08<=q<b-.08)
TR={'none':'to‘g‘ri kesim','flash':'yorug‘lik zarbi','whip':'tez siljish','zoom':'yaqinlashish'}
w('Storyboard.csv',['№','Boshlanishi','Tugashi','Davomiyligi (s)','Ovozdagi matn','Turi','Vizual','Ekrandagi matn','Manba','O‘tish','Illyustratsiya belgisi'],
 [[s['i']+1,tc(s['f']/30),tc(end(s)),round(s['d']/30,2),nar(s),'haqiqiy kadr' if s['k']=='clip' else 'original grafika',s.get('why') or s['desc'],' '.join(filter(None,[s.get('big',''),s.get('txt','').replace('|',' — ')])),s.get('label',''),TR.get(s.get('tr','none')),'ha' if s.get('ill') else ''] for s in S])
L=['FOOTAGE SOURCES / VIDEO MANBALARI','','Ushbu film tahliliy-hujjatli maqsadda yaratilgan. Qisqa parchalar izoh bilan va manbasi ko‘rsatilgan holda ishlatilgan.','']
for g,t in(('CC BY','Creative Commons BY (kanal belgisi bo‘yicha):'),('FU','Iqtibos / Fair Use asosida:')):
    L+=[t]+[f"• {Q[k]['channel']} — {Q[k]['title'].splitlines()[0].strip()}: {Q[k]['url']}" for k in use if Q[k]['lic']==g]+['']
L+=['Xarita: Natural Earth. Musiqa, SFX va infografikalar: shu film uchun yaratilgan.','«Illyustratsiya» yozuvi bor sahnalar hujjatli kadr emas.']
open(O+'YouTube_Description_Sources.txt','w').write('\n'.join(L)+'\n')
fu=[k for k in use if Q[k]['lic']=='FU'];cc=[k for k in use if Q[k]['lic']!='FU'];sec=lambda k:sum(s['d'] for s in use[k])/30
T=['# Fair Use bahosi','','> Bu yuridik xulosa emas. Yakuniy qaror huquqshunos bilan olinishi kerak. Fair Use — AQSh doktrinasi; boshqa davlatlarda iqtibos qoidalari boshqacha.','',f'Filmda {len(clips)} klip, jami {sum(s["d"] for s in clips)/30:.0f} s; shundan {len(cc)} manba CC BY ({sum(map(sec,cc)):.0f} s), {len(fu)} manba litsenziyasiz ({sum(map(sec,fu)):.0f} s).','','## To‘rt omil (umumiy)','','1. **Maqsad:** tahlil va izoh; har parcha ovozdagi aniq gapni tasdiqlaydi. Kanal monetizatsiya qilinsa, tijoriy jihat xavfni oshiradi.','2. **Asar tabiati:** asosan yangilik va arxiv, ya’ni faktik material.','3. **Hajm:** klip o‘rtacha '+f'{sum(s["d"] for s in clips)/30/len(clips):.1f}'+' s; asl ovozi ishlatilmagan.','4. **Bozorga ta’siri:** film asl reportaj o‘rnini bosmaydi, lekin agentliklar (Reuters, AFP) kadrlarni litsenziya bilan sotadi, shuning uchun bu omil ularda bizga qarshi.','','## Litsenziyasiz manbalar','','| Manba | Klip | Jami s | Xavf | Sabab |','|---|---|---|---|---|']
HI={'U8WZWhNwej8','e_osVCYHgSY'};ME={'nKc0-QoJhNs','LK12dOUN-ps','Cpk7zt2Eyh8','MwagWNT4gTw','fhtZdzxZbEM','ZyF-WtKRfXE','c5Zm4P2xu-A','DsWpaDKx-dc','tIaSWl0rVkI','lbV1hdirlGU'}
for k in fu:T.append(f"| [{Q[k]['channel']}]({Q[k]['url']}) | {len(use[k])} | {sec(k):.1f} | {'yuqoriroq' if k in HI else 'o‘rta' if k in ME else 'pastroq'} | {'agentlik kadrlarni sotadi; juda qisqa olingan' if k in HI else 'telekanal yoki arxiv; Content ID ehtimoli bor' if k in ME else 'qisqa parcha, izoh bilan'} |")
T+=['','## CC BY manbalar','','Kanallarning o‘z belgisiga tayanilgan. **Diqqat:** 中国新闻社 (China News Service) va 罕见历史资料大全库 roliklarining bir qismida CCTV yoki boshqa arxiv kadri bor; kanal bunga CC BY berishga haqli ekanini mustaqil tekshirib bo‘lmadi.','']+[f"- [{Q[k]['channel']}]({Q[k]['url']}): {len(use[k])} klip, {sec(k):.1f} s" for k in cc]+['','## Tavsiya','','- E’lon qilishdan oldin YouTube Studio «Checks» bo‘limida Content ID natijasini ko‘ring.','- Da’vo kelsa, birinchi navbatda «yuqoriroq» xavfli kliplarni almashtiring; ular `tools/timeline.py` jadvalida bitta qatordan iborat.']
open(O+'Fair_Use_Assessment.md','w').write('\n'.join(T)+'\n')
R=['# YouTube yuklash hisoboti','','| Usul | Natija |','|---|---|','| yt-dlp | YouTube «Sign in to confirm you’re not a bot» deb to‘xtatdi. Cookie yoki aylanma yo‘l ishlatilmadi |','| snapyt.app | Formatlar ro‘yxatini berdi, 3 ta yuklash urinishi 70 soniyada javobsiz tugadi. Sahifadagi Cloudflare Turnstile tekshiruviga tegilmadi |',f'| loader.to (foydalanuvchi topshirig‘i) | Ishladi: {len(RES)} ta video yuklandi, {len(use)} tasi filmga kirdi |','','Muvaffaqiyatsiz: `aQtjojNZM84` (uzatish vaqti tugadi, ixtiyoriy manba edi, filmda yo‘q).','','Eslatma: loader.to orqali yuklash YouTube foydalanish shartlariga zid bo‘lishi mumkin; CC BY yoki Fair Use asosi buni o‘z-o‘zidan hal qilmaydi.','','## Filmga kirgan fayllar','','| ID | Kanal | Yuklangan o‘lcham | Izoh |','|---|---|---|---|']
for k in use:
    r=RES.get(k,'?');a=[int(x) for x in r.split('x')] if 'x' in r else [0,0]
    R.append(f"| [{k}]({Q[k]['url']}) | {Q[k]['channel']} | {r} | {'vertikal: 16:9 ichida kartochka yoki qirqim' if a[1]>a[0] else 'yuklangan nusxa past o‘lchamda' if a[0]<1000 else ''} |")
open(O+'YouTube_Download_Report.md','w').write('\n'.join(R)+'\n')
print(len(clips),'klip,',len(use),'manba; bo‘sh matnli sahna:',[s['i'] for s in S if not nar(s) and s.get('name')!='Credits'])
