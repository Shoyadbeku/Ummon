# -*- coding: utf-8 -*-
# Storyboard / edit decision list. Times are seconds on the voice-over timeline.
FPS = 25
TOTAL = 297.0

# Source metadata: name -> (YouTube id, channel, title)
SOURCES = {}
for line in open('clips/list.tsv', encoding='utf-8'):
    n, vid, ch, title = line.rstrip('\n').split('\t')
    SOURCES[n] = (vid, ch, title)

# Credit label shown on screen for each source
CREDIT = {
    'mvd_sakharovo': 'VIDEO: МВД России / YouTube',
    'mmc_patent': 'VIDEO: Многофункциональный миграционный центр / YouTube',
    'mmc_app': 'VIDEO: Многофункциональный миграционный центр / YouTube',
    'novgaz_workers': 'VIDEO: Новая газета / YouTube',
    'prizma_stroika': 'VIDEO: Prizma / YouTube',
    'ca360_stroika': 'VIDEO: ЦентрАзия 360 / YouTube',
    'kunuz_patentsiz': 'VIDEO: Kun.uz / YouTube',
    'mgd_sobyanin': 'ARXIV: Московская городская Дума / YouTube (2017)',
    'mgd_live': 'ARXIV: Московская городская Дума / YouTube',
    'msk_timelab': 'VIDEO: Timelab Pro / YouTube',
    'msk_drone2': 'VIDEO: Путешествие с высоты / YouTube',
    'spb_timelab': 'VIDEO: Timelab Pro / YouTube',
    'ekb_hyper': 'VIDEO: Дмитрий Крылов / YouTube',
    'rub_count1': 'VIDEO: Free Stock Videos / YouTube',
    'rub_count2': 'VIDEO: Free Stock Videos / YouTube',
    'courier_nv': 'VIDEO: Настоящее Время / YouTube',
    'rtvi_market': 'ARXIV: RTVI / YouTube',
    'msk_snow': 'VIDEO: Moscow Serenity Walk / YouTube',
    'nanny1': 'VIDEO: Mediame / YouTube',
    'nanny2': 'VIDEO: Mediame / YouTube',
    'care1': 'VIDEO: Motion Array / YouTube',
    'care2': 'VIDEO: Stock Videos for Designs / YouTube',
}

# crop boxes (x, y, w) in fractions of source; height follows 16:9
CROP = {
    'mgd_sobyanin': (0.12, 0.07, 0.66),
    'ca360_stroika': (0.13, 0.14, 0.68),
    'courier_nv': (0.10, 0.02, 0.78),
    'rtvi_market': (0.05, 0.05, 0.80),
    'mvd_sakharovo': (0.08, 0.0, 0.84),
}

# Shots: (end_time, clip, src_in, options). start = previous end.
# options: speed (<1 = slow motion), blur (background for graphics), kb (ken burns dir), crop override
S = [
    (2.60,  'rub_count1', 12.0, {}),
    (6.20,  'rub_count2', 12.0, {'speed': 0.7}),
    (9.00,  'msk_timelab', 10.0, {}),
    (11.70, 'novgaz_workers', 100.0, {}),
    (13.70, 'mvd_sakharovo', 36.3, {}),
    (19.10, 'msk_timelab', 44.5, {}),
    (22.30, 'msk_snow', 370.0, {}),
    (26.40, 'mmc_patent', 5.3, {}),
    (30.60, 'mvd_sakharovo', 40.0, {}),
    (34.00, 'mvd_sakharovo', 19.5, {}),
    (38.20, 'kunuz_patentsiz', 0.3, {}),
    (40.00, 'rtvi_market', 209.5, {'blur': True}),
    (45.30, 'mgd_sobyanin', 722.0, {}),
    (49.00, 'mgd_live', 403.5, {}),
    (53.00, 'rtvi_market', 209.5, {}),
    (61.00, 'mgd_live', 218.0, {'blur': True}),
    (64.00, 'mvd_sakharovo', 48.0, {}),
    (67.30, 'mvd_sakharovo', 56.0, {'blur': True}),
    (71.40, 'ca360_stroika', 39.5, {}),
    (73.00, 'novgaz_workers', 63.0, {}),
    (74.40, 'msk_snow', 427.0, {}),
    (75.70, 'msk_snow', 1225.0, {}),
    (77.50, 'courier_nv', 618.0, {}),
    (84.60, 'prizma_stroika', 13.0, {'blur': True}),
    (89.00, 'nanny1', 2.0, {}),
    (91.00, 'nanny2', 3.0, {}),
    (93.20, 'care2', 3.0, {}),
    (96.40, 'care1', 1.0, {}),
    (104.40, 'rub_count2', 30.0, {'blur': True}),
    (106.40, 'novgaz_workers', 34.0, {'blur': True}),
    (115.00, 'novgaz_workers', 84.0, {}),
    (122.50, 'prizma_stroika', 20.0, {'blur': True}),
    (126.90, 'msk_timelab', 107.0, {}),
    (146.00, 'mgd_live', 425.0, {'blur': True}),
    (151.40, 'msk_snow', 541.0, {'blur': True}),
    (160.00, 'mvd_sakharovo', 56.5, {}),
    (172.00, 'mvd_sakharovo', 36.5, {'blur': True}),
    (176.00, 'mmc_patent', 63.0, {}),
    (180.80, 'mvd_sakharovo', 72.0, {}),
    (186.80, 'msk_timelab', 150.0, {'blur': True}),
    (191.20, 'spb_timelab', 17.0, {}),
    (195.40, 'ekb_hyper', 39.0, {}),
    (201.40, 'msk_timelab', 150.0, {'blur': True}),
    (208.60, 'kunuz_patentsiz', 15.0, {}),
    (216.20, 'novgaz_workers', 108.0, {'blur': True}),
    (221.80, 'kunuz_patentsiz', 23.0, {}),
    (229.20, 'mvd_sakharovo', 41.0, {'dim': True}),
    (237.10, 'courier_nv', 406.0, {'dim': True}),
    (248.90, 'mvd_sakharovo', 48.5, {'dim': True}),
    (257.10, 'mvd_sakharovo', 52.0, {'dim': True}),
    (265.30, 'mmc_app', 17.0, {'dim': True}),
    (272.90, 'msk_timelab', 142.0, {}),
    (279.60, 'msk_timelab', 128.0, {}),
    (287.50, 'novgaz_workers', 43.0, {}),
    (291.40, 'msk_snow', 655.0, {}),
    (297.00, 'msk_timelab', 156.0, {'blur': True}),
]

def shots():
    out = []; st = 0.0
    for i, (en, clip, src, o) in enumerate(S):
        out.append(dict(i=i, start=st, end=en, clip=clip, src=src, **o))
        st = en
    return out

# ---------------------------------------------------------------- overlays
# (t0, t1, kind, params)
O = [
    # HOOK
    (0.25, 2.55, 'big', dict(text='+1 000 ₽', sub='OYIGA', color='white')),
    (1.35, 2.55, 'big2', dict(text='+12 000 ₽', sub='YILIGA')),
    (2.90, 6.10, 'big', dict(text='+67 200 ₽', sub='BA’ZILAR UCHUN — YILIGA', color='red')),
    (6.30, 11.60, 'tag', dict(text='1-YANVARDAN • MOSKVA')),
    (11.80, 13.60, 'kinetic', dict(text='BU HALI HAMMASI EMAS')),
    # TITLE
    (13.90, 19.00, 'title', dict(kicker='MIGRATSIYA • ROSSIYA', text='MOSKVADA PATENT\nQIMMATLASHMOQDA', sub='Kim qancha to‘laydi va yangi talab nimani anglatadi')),
    (22.40, 30.50, 'bullets', dict(head='BUGUN NIMALAR HAQIDA', items=[(22.4, 'Patent narxi oshyapti'), (24.4, 'Kim qancha to‘laydi?'), (25.6, 'Nega oshyapti?'), (26.5, 'Narxdan ham muhimroq yangi talab')])),
    (30.90, 33.90, 'chip', dict(text='OXIRIDA — AMALIY MASLAHATLAR')),
    (34.10, 38.10, 'chip', dict(text='ROSSIYADAGI YAQINLARINGIZGA ULASHING')),
    # HISTORY
    (38.20, 40.00, 'section', dict(num='01', text='QISQACHA TARIX')),
    (40.30, 45.20, 'lower3', dict(name='SERGEY SOBYANIN', title='Moskva meri')),
    (40.30, 45.20, 'datechip', dict(date='21-NOYABR', text='Qonun loyihasi Moskva shahar dumasiga kiritildi')),
    (45.40, 48.90, 'datechip', dict(date='25-NOYABR', text='Moskva shahar dumasi qonunni qabul qildi')),
    (49.20, 52.90, 'datechip', dict(date='1-YANVAR 2027', text='Yangi narxlar kuchga kirishi kerak')),
    (53.00, 60.90, 'timeline', dict()),
    # PRICES
    (61.20, 63.90, 'big', dict(text='10 000 ₽', sub='HOZIRGI NARX — OYIGA', color='white')),
    (64.00, 67.20, 'split', dict()),
    (67.50, 71.30, 'chip', dict(text='1-GURUH: KOMPANIYA YOKI YaTT QO‘LIDA')),
    (71.50, 72.95, 'chip', dict(text='QURILISH')),
    (73.05, 74.35, 'chip', dict(text='SAVDO')),
    (74.45, 75.65, 'chip', dict(text='TRANSPORT')),
    (75.75, 77.45, 'chip', dict(text='XIZMAT KO‘RSATISH')),
    (77.60, 84.50, 'bars', dict(a=10000, b=11000, label='1-GURUH', note='+1 000 ₽ oyiga  •  +12 000 ₽ yiliga')),
    (84.80, 88.90, 'chip', dict(text='2-GURUH: JISMONIY SHAXSLAR UYIDA')),
    (89.10, 90.95, 'chip', dict(text='ENAGALAR')),
    (91.05, 93.15, 'chip', dict(text='KEKSALARGA QAROVCHILAR')),
    (93.25, 96.30, 'big', dict(text='15 600 ₽', sub='2-GURUH — OYIGA', color='red')),
    (96.50, 104.30, 'bars', dict(a=10000, b=15600, label='2-GURUH', note='1,5 barobardan ko‘p  •  yiliga farq: 67 200 ₽', red=True)),
    # WHY
    (104.40, 106.40, 'section', dict(num='02', text='NEGA OSHYAPTI?')),
    (106.70, 114.90, 'quote', dict(src='QONUN LOYIHASI IZOHIDAN', text='Migrantlar an’anaviy ishlaydigan sohalarda o‘rtacha ish haqi o‘sgan')),
    (115.10, 122.40, 'ndfl', dict()),
    (122.70, 126.80, 'chip', dict(text='TEXNIK TOMONI: NARX QANDAY HISOBLANADI')),
    (126.90, 145.90, 'formula', dict()),
    # INCOME
    (146.00, 151.40, 'section', dict(num='03', text='YANGI TALAB: DAROMAD')),
    (151.60, 159.90, 'quote', dict(src='2027-YILDAN', text='Migrant o‘zini va oilasini boqishga yetadigan daromadi borligini isbotlashi kerak bo‘ladi')),
    (160.00, 171.90, 'family', dict()),
    (172.10, 175.90, 'chip', dict(text='TALAB ROSSIYA FEDERAL QONUNLARIGA ASOSLANGAN')),
    (176.10, 180.70, 'chip', dict(text='TEKSHIRISH TARTIBI HALI E’LON QILINMAGAN')),
    # OTHER CITIES
    (180.80, 186.80, 'map', dict(stage=0)),
    (186.90, 191.10, 'cityprice', dict(city='SANKT-PETERBURG', a='8 000 ₽', b='11 000 ₽')),
    (191.30, 195.30, 'cityprice', dict(city='SVERDLOVSK VILOYATI', a='9 500 ₽', b='11 000 ₽')),
    (195.40, 201.40, 'map', dict(stage=1)),
    # WHAT IT MEANS
    (201.60, 208.50, 'chip', dict(text='BU YURTDOSHLARIMIZ UCHUN NIMANI ANGLATADI?')),
    (208.60, 216.20, 'expenses', dict()),
    (216.40, 221.70, 'chip', dict(text='HISOB-KITOB ENDI YANADA MUHIM')),
    # TIPS
    (221.80, 229.20, 'tip', dict(n=1, text='Patent to‘lovini hech qachon kechiktirmang', sub='Kechikkan to‘lov patent bekor bo‘lishiga olib kelishi mumkin')),
    (229.20, 237.10, 'tip', dict(n=2, text='Kimning qo‘lida ishlayotganingizni aniq biling', sub='Kompaniyadami yoki xonadondami — narx shunga qarab farq qiladi')),
    (237.10, 248.90, 'tip', dict(n=2, text='Kompaniyada ishlasangiz', sub='Ish beruvchi arizangiz asosida patent uchun to‘lagan pulingizni maoshdan ushlanadigan daromad solig‘idan chegirishi mumkin. Buxgalteriyadan so‘rang.')),
    (248.90, 257.10, 'tip', dict(n=3, text='Daromadni tasdiqlovchi hujjatlarni oldindan yig‘ing', sub='Mehnat shartnomasi va maosh bo‘yicha ma’lumotnoma kerak bo‘lishi mumkin')),
    (257.10, 265.30, 'tip', dict(n=4, text='Rasmiy ma’lumotni faqat ishonchli manbalardan oling', sub='Ijtimoiy tarmoqlardagi tezkor xabarlarga ko‘r-ko‘rona ishonmang')),
    # SUMMARY
    (265.40, 279.40, 'summary', dict()),
    (279.80, 287.40, 'question', dict(text='Siz yoki yaqinlaringiz Rossiyada ishlaysizmi?\nBu narxlar rejalaringizni o‘zgartiradimi?')),
    (287.60, 291.30, 'chip', dict(text='IZOHLARDA YOZING: SHAHAR VA PATENT NARXI')),
    (291.40, 297.00, 'endcard', dict()),
]

# persistent elements
TICKER = (13.9, 291.3, 'MOSKVA: PATENT NARXI 1-YANVARDAN OSHADI  •  1-GURUH: 11 000 ₽ / OY  •  2-GURUH: 15 600 ₽ / OY  •  2027-YILDAN DAROMAD TALABI  •  SANKT-PETERBURG: 11 000 ₽  •  SVERDLOVSK VILOYATI: 11 000 ₽  •  ')
FLASHES = [2.60, 13.70, 38.20, 104.40, 146.00, 291.40]
# SFX cue list: (time, name, gain)
SFX = [(0.0, 'impact', 0.55), (2.55, 'whoosh', 0.45), (6.15, 'whoosh', 0.40), (11.75, 'impact', 0.65), (13.65, 'whoosh', 0.45),
       (38.10, 'whoosh', 0.45), (49.10, 'blip', 0.35), (53.0, 'whoosh', 0.30), (61.1, 'blip', 0.35), (64.0, 'whoosh', 0.30), (77.55, 'whoosh', 0.30),
       (93.2, 'impact', 0.40), (96.45, 'whoosh', 0.30), (104.3, 'whoosh', 0.45), (126.85, 'whoosh', 0.30), (145.9, 'whoosh', 0.45),
       (160.0, 'whoosh', 0.30), (180.75, 'whoosh', 0.35), (195.35, 'whoosh', 0.30), (208.55, 'whoosh', 0.30),
       (221.75, 'whoosh', 0.35), (229.15, 'whoosh', 0.3), (248.85, 'whoosh', 0.3), (257.05, 'whoosh', 0.3), (265.35, 'whoosh', 0.35), (291.35, 'impact', 0.45)]
