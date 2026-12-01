import sys, json, re
sys.path.insert(0,'tools'); from edit import *
tr=[l for l in open('tr_clean.txt',encoding='utf-8') if l.startswith('[')]
segs=[]
for l in tr:
    m=re.match(r'\[\s*([\d.]+)-\s*([\d.]+)\]\s*(.*)',l); segs.append((float(m[1]),float(m[2]),m[3].strip()))
def tc(x): m=int(x//60); s=x-m*60; return f'{m:02d}:{s:05.2f}'
LIC={'Free Stock Videos':'Kanal "free for personal/commercial use" deb e’lon qilgan (tavsifdagi shartlarni tekshiring)',
     'Mediame':'Stock-preview; litsenziya tasdiqlanmagan — YUQORI XAVF, litsenziyali stock bilan almashtirish tavsiya etiladi',
     'Motion Array':'Stock-preview; litsenziya tasdiqlanmagan — YUQORI XAVF, almashtirish tavsiya etiladi',
     'Stock Videos for Designs':'Stock-preview; litsenziya tasdiqlanmagan — YUQORI XAVF, almashtirish tavsiya etiladi'}
used={}
for s in shots(): used.setdefault(s['clip'],[]).append(s)
L=['# Storyboard va timecode ro‘yxati','',f'Video: 25 fps, 3840×2160, davomiylik {tc(TOTAL)}. Audio: muallif ovozi (voice-over).','',
   '| # | Timecode | Audio (transkripsiya, taxminiy) | Kadr / manba | Manba ichidagi vaqt | Effekt |','|---|---|---|---|---|---|']
for s in shots():
    txt=' '.join(t for a,b,t in segs if b>s['start']+0.1 and a<s['end']-0.1)
    vid,ch,title=SOURCES[s['clip']]
    sp=s.get('speed',1.0); d=(s['end']-s['start'])*sp
    eff=[]
    if s.get('blur'): eff.append('blur fon + grafika')
    if s.get('dim'): eff.append('xiralashtirilgan fon + karta')
    if sp!=1: eff.append(f'slow motion {sp}x')
    eff.append('Ken Burns pan, rang korreksiyasi')
    gr=[o for o in O if o[0]<s['end'] and o[1]>s['start']]
    if gr: eff.append('grafika: '+', '.join(sorted(set(o[2] for o in gr))))
    L.append(f"| {s['i']+1} | {tc(s['start'])}–{tc(s['end'])} | {txt[:160].replace('|','/')} | {ch} — youtu.be/{vid} | {tc(s['src'])}–{tc(s['src']+d)} | {'; '.join(eff)} |")
open('out/STORYBOARD.md','w',encoding='utf-8').write('\n'.join(L)+'\n')
M=['# Ishlatilgan materiallar, manbalar va litsenziyalar','',
   'Barcha tashqi videolar YouTube’dan snapyt.app orqali yuklab olindi va faqat qisqa parchalar (odatda 1–8 s) jurnalistik sharh/tahlil maqsadida, muallif ovozi, grafika va montaj bilan transformativ shaklda ishlatildi. Har bir parcha ekranda ko‘ringan paytda pastki chap burchakda manbasi ko‘rsatiladi.','',
   '**Muhim:** Fair use avtomatik ruxsat emas. Quyidagi videolarning aksariyati standart YouTube litsenziyasida (barcha huquqlar muallifda). Copyright claim bo‘lmasligiga kafolat yo‘q.','',
   '| Material | Kanal | Havola | Litsenziya / holat | Videoda ishlatilgan joylar |','|---|---|---|---|---|']
for n,ss in used.items():
    vid,ch,title=SOURCES[n]
    lic=LIC.get(ch,'Standart YouTube litsenziyasi — qisqa parcha, fair use asosida (kafolatsiz)')
    if n in ('msk_timelab','spb_timelab'): lic+='. Dron kadrlari — muallifdan ruxsat so‘rash tavsiya etiladi'
    M.append(f"| {title} | {ch} | https://www.youtube.com/watch?v={vid} | {lic} | {', '.join(tc(s['start']) for s in ss)} |")
M+=['','## Boshqa materiallar','',
    '- Xarita: Natural Earth (public domain) — https://www.naturalearthdata.com/',
    '- Fon musiqasi va sound effektlar (whoosh, impact, blip): shu loyiha uchun kod orqali sintez qilingan original audio (tools/music.py) — mualliflik huquqi muammosi yo‘q.',
    '- Grafikalar, lower third, ticker, xarita animatsiyasi: original (tools/gfx.py). BBC/CNN logotiplari yoki brendingi ishlatilmagan.',
    '- Shriftlar: Inter (SIL Open Font License).','',
    '## Faktlarni tekshirish uchun manbalar','',
    '- Interfax: https://www.interfax.ru/moscow/1130498',
    '- RIA Novosti, 20.11.2026: https://ria.ru/20261120/migranty-2133066216.html',
    '- ppt.ru (Mosgorduma 25-noyabrda qabul qilgani): https://ppt.ru/news/patent-dlya-inostrancev/patent-dlya-migrantov-v-moskve-s-2027-goda-podorozhaet',
    '- OSN Media: https://www.osnmedia.ru/obshhestvo/patent-do-15-6-tysyachi-rublej-v-mesyats-chto-izmenitsya-dlya-migrantov-v-moskve',
    '- Spot.uz / Kommersant, Kun.uz — audio matnida tilga olingan; aniq maqola havolalari topilmadi, tekshirib qo‘shing.','',
    '## Ishlatilmagan (rad etilgan) materiallar','',
    '- Gap Shu (vKyOdqRieZQ) — boshqa kanalning tayyor grafikasi, transformativ emas.',
    '- RTVI reyd kadrlari — "savdo" mavzusi uchun noto‘g‘ri kontekst (faqat Moskva meriyasi binosi ishlatildi).',
    '- Kun.uz studiya intervyusi, MMTs ekran yozuvlari — vizual jihatdan mos emas.']
open('out/MANBALAR.md','w',encoding='utf-8').write('\n'.join(M)+'\n')
D=['Moskvada patent narxi 1-yanvardan oshadi: kim qancha to‘laydi va yangi daromad talabi nimani anglatadi?','',
   '00:00 Patent narxi oshmoqda','00:38 Qisqacha tarix: qonun qanday qabul qilindi','01:01 Yangi narxlar: 11 000 va 15 600 rubl','01:44 Nega narx oshyapti?','02:02 Narx qanday hisoblanadi','02:26 Yangi talab: daromadni isbotlash','03:00 Boshqa shaharlarda narxlar','03:21 Bu biz uchun nimani anglatadi','03:41 Amaliy maslahatlar','04:25 Xulosa','',
   'MANBALAR VA KREDITLAR','Videoda tahlil va sharh maqsadida quyidagi materiallardan qisqa parchalar ishlatildi:']
for n,ss in used.items():
    vid,ch,title=SOURCES[n]; D.append(f'• {ch} — "{title}" — https://www.youtube.com/watch?v={vid}')
D+=['• Xarita: Natural Earth (public domain)','• Musiqa va ovoz effektlari: original','',
    'Faktlar: Interfax, RIA Novosti, Kun.uz, Spot.uz, Kommersant, ppt.ru.',
    'Rasmiy ma’lumotlar uchun Rossiya IIV va Moskva Ko‘p funksiyali migratsiya markazi rasmiy saytlariga murojaat qiling.','',
    '#patent #Moskva #migrant #Rossiya #yangiliklar']
open('out/YOUTUBE_TAVSIF.txt','w',encoding='utf-8').write('\n'.join(D)+'\n')
open('out/TRANSKRIPSIYA.txt','w',encoding='utf-8').write(''.join(tr))
print('docs ok')
