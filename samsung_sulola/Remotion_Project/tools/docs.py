"""Hujjatlarni src/shots.json va data/ dan yaratadi: python3 tools/docs.py"""
import json, csv, collections, os
D = '../deliverables/'; d = json.load(open('src/shots.json')); J = json.load(open('data/sentences.json')); Y = json.load(open('data/yt.json'))
W = [w for s in J for w in s['w']]
tc = lambda t: f'{int(t // 60):02d}:{t % 60:05.2f}'; U = lambda i: f'https://www.youtube.com/watch?v={i}'; T = lambda i: Y[i]['title'].strip() or '(sarlavha olinmadi)'; C = lambda i: Y[i]['ch'].strip()
def table(name, head, rows):
    with open(D + name, 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
NOTE = {
 '72GP4eCBf6M': 'Kadrda Nocut V belgisi bor; YouTube yuklovchisi — «Alston Battersby» (qayta yuklangan boʻlishi mumkin). Ekranda asl ishlab chiqaruvchi yozilgan',
 'bZxIfTsrF_Q': 'Li Je Yonning 2017-yil fevraldagi kishanli kadri; agentlik kadri boʻlib, Sharjah24 uni qayta bergan. AFP videosi bilan solishtirilgan',
 'G3MjtB1h8FI': 'Yongsan bogʻi koʻrgazmasining ochiq videosi: vayron Seul',
 'v4DsOGGwrw0': '1930-yillar Seul kinotasmasi, kompyuterda ranglangan va 60 fps ga oʻtkazilgan — ekranda «ranglangan» deb yozilgan. Joy Seul, Tegu EMAS',
 'JB6r0UkA3SE': 'KBS Busanning 1966-yil saxarin ishi haqidagi koʻrsatuvi; parlament va talabalar namoyishi arxivi shu dasturdan. Kontrabandaning oʻz videosi yoʻq',
 'NN5T_oKylZE': 'Kompaniya ichki filmi. Peshtaxtada «Homemart … PTE LTD» — bu Osiyo doʻkoni, Amerika EMAS; ekranda shunday belgilangan',
 'zWsTShm937E': '2021-yil avgust, qamoqxona oldi. 2025-yilgi oqlov kuni EMAS; manba yorligʻida sana yozilgan',
 'oIG9b2Bt8NQ': 'Davr tasviri (1961–62), aynan Samsung bitimi emas', 'imZPLRmDPjA': 'Davr tasviri: 1967-yilgi zavod ochilishi, aynan Samsung ekani daʼvo qilinmaydi',
 'puzRiUALpqc': '1950-yillar shakar va toʻqimachilik sanoati arxivi (KBS). Har bir kadr aynan Samsung zavodi ekani alohida tasdiqlanmagan',
 'xL6dLeSv4iY': 'Tarixiy kanal tayyorlagan video; suratlar asl, Samsung Life binosi belgisi kadrda oʻqiladi', '4fbC9Rs_a7I': 'MBC dasturi; asoschi suratlari va «株式會社三星商會» yozuvli bino kadrda',
}
IND = {'홍하상TV 작가', '생각화가', 'JSK Archive', '미디어뻐꾹', 'Alston Battersby'}
note = lambda i: NOTE.get(i, f'Sarlavha, kanal va kadrdagi yozuvlar mos: «{T(i)}»')
risk = lambda i: 'yuqori' if any(k in C(i) for k in ('AFP', 'AP ', 'Bloomberg', 'SBS', 'KBS', 'MBC', 'JTBC', 'CHOSUN')) else 'oʻrta' if C(i) not in IND else 'oʻrta (asl egasi boshqa boʻlishi mumkin)'
yt = [s for s in d['shots'] if s['kind'] == 'clip']; sec = lambda v: sum(s['e'] - s['s'] for s in v) / 30
AN = {'cut': 'kesma', 'zoom': 'zoom', 'whip': 'tez surish', 'flash': 'chaqnash', 'dark': 'qoraytirish', 'ember': 'uchqunli oʻtish'}
rows = []
for s in d['shots']:
    a, b = s['s'] / 30, s['e'] / 30; c = s['kind'] == 'clip'; i = s['name']
    rows.append([s['i'] + 1, ' '.join(w[2] for w in W if a <= (w[0] + w[1]) / 2 < b), tc(a), tc(b), f'{b-a:.2f}', f"{C(i)}: {T(i)} ({U(i)} @ {tc(s['p']['in'])})" if c else f'Original grafika (Remotion): {i}', f"{AN.get(s['tr'], s['tr'])}; " + ('sekin zoom, manba yorligʻi' + (', matn' if any(k in s['p'] for k in ('tag', 'big', 'lower', 'quote')) else '') if c else 'harakatli sahna'), s['why']])
table('Storyboard.csv', ['Sahna raqami', 'Asl nutq matni', 'Boshlanish vaqti', 'Tugash vaqti', 'Davomiylik (s)', 'Haqiqiy footage yoki vizual', 'Animatsiya', 'Nima uchun aynan shu kadr'], rows)
FU = 'Mualliflik huquqi himoyasida, litsenziya OLINMAGAN; qisqa, ovozsiz, sharh ostida — Fair Use argumenti (kafolat emas)'
table('YouTube_Footage_Sources.csv', ['YouTube URL', 'Kanal nomi', 'Video sarlavhasi', 'Asl timestamp', 'Yakuniy videodagi timestamp', 'Davomiyligi (s)', 'Haqiqiyligini tasdiqlash', 'Litsenziya / Fair Use bahosi', 'Yuklab olish usuli', 'Ekrandagi manba yozuvi'],
 [[U(s['name']), C(s['name']), T(s['name']), f"{tc(s['p']['in'])}–{tc(s['p']['in'] + (s['e']-s['s'])/30)}", f"{tc(s['s']/30)}–{tc(s['e']/30)}", f"{(s['e']-s['s'])/30:.2f}", note(s['name']), FU, f"loader.to ({Y[s['name']]['res']})", s['label']] for s in yt])
use = collections.OrderedDict()
for s in yt: use.setdefault(s['name'], []).append(s)
M = [['; '.join(dict.fromkeys(s['why'] for s in v)), U(i), 'video', note(i), FU, '; '.join(tc(s['s'] / 30) for s in v)] for i, v in use.items()]
at = lambda *n: '; '.join(tc(s['s'] / 30) for s in d['shots'] if s['name'] in n)
M += [['Portretlar: Li Byong Chxol, Li Gon Xi, Li Je Yon (oila daraxti va sulola sahnalari)', 'yuqoridagi YouTube videolaridan olingan kadrlar', 'foto (video kadri)', 'Kadr olingan videolar shu jadvalda', FU, at('FamilyTree', 'Dynasty')],
 ['Xaritalar: Koreya, Yaponiya, Tegu', 'https://www.naturalearthdata.com/', 'xarita', 'Natural Earth (world-atlas). Zamonaviy chegaralar', 'Jamoat mulki', at('Title', 'MapEA', 'MapOnChip')],
 ['Infografika va animatsiyalar', 'src/scenes1–3.tsx', 'grafika', 'Raqamlar manbasi — Quality_Report.md', 'Original', 'butun film'], ['Musiqa va tovush effektlari', 'audio/synth_score.py', 'audio', 'Shu film uchun sintez qilingan', 'Original, uchinchi tomon yozuvi yoʻq', 'butun film']]
table('Authentic_Media_Sources.csv', ['Shaxs / voqea', 'Asl manba URL', 'Media turi', 'Haqiqiyligini tasdiqlovchi maʼlumot', 'Litsenziya yoki foydalanish huquqi', 'Videoda ishlatilgan timestamp'], M)
o = ['VIDEO MANBALARI / FOOTAGE SOURCES', ''] + [f"• {C(i)} — {T(i) if len(T(i)) < 36 else T(i)[:34].rstrip() + '…'}\n  https://youtu.be/{i}" for i in use]
o += ['', 'Xaritalar: Natural Earth. Grafika, musiqa va tovush effektlari shu video uchun yaratilgan.', '', 'ANIQLIK: 2024-yilda Koreyada yigʻilgan meros soligʻi taxminan 8,2 trln von. 12 trln von bu summaning yarmi emas, qariyb 1,5 barobari.', '', 'Video parchalar sharh va tahlil maqsadida qisqa koʻrinishda ishlatilgan. Barcha huquqlar oʻz egalariga tegishli.']
open(D + 'YouTube_Description_Sources.txt', 'w').write('\n'.join(o) + '\n'); nchar = len('\n'.join(o))
L = ['# Fair Use baholash', '', '> Bu yuridik xulosa emas. Hech bir klip uchun litsenziya olinmagan. Fair Use — himoya argumenti, uni faqat sud hal qiladi. YouTube Content ID avtomatik ishlaydi: videoni bloklashi, daromadni egasiga oʻtkazishi yoki strike berishi mumkin.', '',
 f'YouTube kadrlari jami **{sec(yt):.0f} s / 522 s ({sec(yt)/5.22:.0f} %)**: {len(use)} manba, {len(yt)} parcha, eng uzuni {max(s["e"]-s["s"] for s in yt)/30:.1f} s. Qolgani original grafika.', '', '## Toʻrt omil', '',
 '1. **Maqsad:** kadrlar original hikoya, sharh va grafika ichida dalil sifatida ishlatilgan. Monetizatsiya bu omilni zaiflashtiradi.', '2. **Asar tabiati:** asosan faktik yangilik va arxiv.', '3. **Hajm:** bir manbadan kichik qism, asl ovozsiz. Lekin umumiy ulush yuqori (filmning yarmi), bu zaif tomon.', '4. **Bozorga taʼsir:** asl videoni almashtirmaydi. Biroq AP, AFP, Bloomberg va telekanallar arxivni litsenziyalab sotadi — eng kuchli eʼtiroz shu yerdan kelishi mumkin.', '',
 '## Manbalar boʻyicha', '', '| Manba | Ishlatildi (s) | Asl videoning ulushi | Daʼvo xavfi |', '|---|---|---|---|']
for i, v in sorted(use.items(), key=lambda x: -sec(x[1])): L.append(f"| [{C(i)}: {T(i)[:60].replace('|', '/')}]({U(i)}) | {sec(v):.1f} | {sec(v)/Y[i]['dur']*100:.1f} % | {risk(i)} |")
L += ['', '## Tavsiya', '', '- Avval **Private** yoki **Unlisted** qilib yuklang va YouTube «Checks» natijasini kuting.', '- Daʼvo kelsa, kadrni `tools/shots.py` da grafikaga almashtirib qayta render qiling.', '- Tijoriy nashr uchun ishonchli yoʻl — egalaridan litsenziya olish.']
open(D + 'Fair_Use_Assessment.md', 'w').write('\n'.join(L) + '\n')
un = [i for i in Y if i not in use]
L = ['# YouTube yuklab olish hisoboti', '', '- **Usul:** loader.to, siz aytganingizdek. Havola sahifaga qoʻyildi va sayt bergan tayyor fayl olindi. Login, parol yoki DRM chetlab oʻtilmadi.', '- **Muhim:** YouTube foydalanish shartlari uchinchi tomon sayti orqali yuklab olishga ruxsat bermaydi. Bu xavf sizning topshirigʻingiz bilan qabul qilingan. Eng toza yoʻl — egasidan fayl yoki litsenziya olish.', '- Ayrim arxiv videolarining oʻzi past sifatli (640×360 – 854×480). Ular sunʼiy intellekt bilan oshirilmagan.', f'- Jami {len(Y)} video yuklandi, {len(use)} tasi ishlatildi.', '',
 f'## Ishlatilganlar ({len(use)})', '', '| Video | Kanal | Sifat | Davomiyligi |', '|---|---|---|---|'] + [f"| [{i}]({U(i)}) | {C(i)} | {Y[i]['res']} | {Y[i]['dur']:.0f} s |" for i in use]
L += ['', f'## Yuklangan, lekin ishlatilmagan ({len(un)})', '', 'Sabab: takror, mavzuga mos emas yoki yetarli aniq kadr yoʻq.', ''] + [f"- [{i}]({U(i)}) — {C(i) or 'kanal maʼlumoti olinmadi'}" for i in un]
open(D + 'YouTube_Download_Report.md', 'w').write('\n'.join(L) + '\n')
g = lambda n, k=0: tc([s['s'] / 30 for s in d['shots'] if s['name'] == n][k])
open(D + 'Missing_Authentic_Footage.md', 'w').write(f'''# Topilmagan haqiqiy kadrlar

Quyidagilar uchun ishonchli haqiqiy kadr topilmadi. Boshqa odam yoki voqea asl kadr sifatida koʻrsatilmadi.

| Vaqt | Nima kerak edi | Oʻrniga nima bor |
|---|---|---|
| 01:00 | Tegu shahri, 1938-yil | 1930-yillar Seul kinotasmasi (yorliqda yozilgan), keyin Tegu xaritasi va Samsung Sanghoe binosining asl surati |
| {g('Deal')} | Davlat va oilalar bitimi | Grafika hamda 1961–67-yillar davr xronikasi |
| {g('Saccharin')} | 1966-yil kontrabandasi videosi | Grafika va shu ish haqidagi KBS Busan dasturidagi arxiv |
| {g('FamilyTree')} | Li Men Xi va Li Chang Xi | Ismli siluetlar: tasdiqlangan surat topilmadi |
| {g('Clock')} | Oʻlimdan keyingi 30 daqiqa | Soat animatsiyasi |
| 02:34 | Amerikadagi doʻkon, 1993-yil | Kompaniya ichki filmidagi Osiyo doʻkoni, ekranda «Osiyodagi doʻkon» deb belgilangan |
| {g('DeadPhone')} | Ishlamagan sovgʻa telefonlar | Grafika |
| {g('Envelope')} | Xvan Sang Giga pul taklif qilingan lahza, uning taksisi | Siluetli grafika va Xvanning haqiqiy intervyusi |
| {g('Cases')} | Li Gon Xi sud zalida, 1996 va 2009 | Uning boshqa haqiqiy kadrlari va grafika |
| {g('Ecg')} | Li Gon Xi yiqilgan kun, 2014-yil 10-may | Yurak chizigʻi animatsiyasi |
| 05:58 | 2025-yilgi oqlovga tarafdor va tanqidchilar | 2021-yil avgustdagi plakatlar, yorliqda sanasi yozilgan |
''')
L = [s['e'] - s['s'] for s in d['shots']]
print(len(rows), 'sahna;', len(yt), 'klip;', len(use), 'manba;', f'{sec(yt):.1f} s;', 'oʻrtacha kadr', round(sum(L) / len(L) / 30, 2), 's; tavsif belgisi', nchar); print(sorted(os.listdir(D)))
