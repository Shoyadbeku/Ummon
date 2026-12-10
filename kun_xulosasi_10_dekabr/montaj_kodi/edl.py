# Edit decision list for "Kun xulosasi — 10-dekabr" news video.
# Times are seconds on the voice-over timeline.
END = 338.5

CREDITS = {
    "TLrS8-B2HGI": "Al Jazeera English", "eilKL4CV2qw": "Yuval Dax / YouTube",
    "CMwQPhurN1Q": "9 News Australia", "7cbTMAHouuI": "DWS News",
    "uLlrLZa_e-Q": "First Alert 6", "mESomL7jmec": "Al Jazeera English",
    "YMGCnp1n9pI": "Jovem Pan News", "_pNlZ-qGHdg": "FRANCE 24 English",
    "FFaBHbwSRb4": "euronews (No Comment)", "X702i6tnf28": "euronews",
    "GEO1XJhoN6w": "FRANCE 24 English", "GNIN31ftooo": "Reuters",
    "qOKVnQsYPw8": "ARXIV 2017 / Nexo Actual", "uupfrqmSHr0": "NBC News",
    "eqQW-TOTITY": "PBS NewsHour", "qdGin1IPgh0": "Drone Snap / YouTube",
    "tyLmxJwWVak": "CityTv", "4C3TZlc7uaA": "N+ Univision",
    "e58DKJUDfPo": "Drone Snap / YouTube", "32lgLay6SBk": "ChessBase India",
    "1krLvYR97Sg": "ChessBase India", "N3K5CT357Xo": "MTI Aerials",
    "RWiBJwqNnf0": "CNBC Television", "S_rOGbw_C50": "Bloomberg Television",
    "d9iHoY3XnOM": "NBC News", "_VSNpaHDUdg": "NBC News", "P7YituoG-18": "BBC News",
    "Ea8en-5e-yQ": "Class CNBC", "DrCI4m2Egvo": "SPORTS EXTRA",
    "2J4qUyT6SAk": "Footballia", "2xltpNwqmX4": "NewsX World",
}
YTID = {k: k for k in CREDITS}
YTID["_VSNpaHDUdg"] = "-VSNpaHDUdg"

# Shot: (start, clip, in_point, opts)  -- shot ends where the next starts.
# opts: z=zoom, ay=vertical anchor (0 top..1 bottom), ax, crop=(x,y,w,h) fractions,
#       fill=True (blurred background for vertical/inset), blur=True (card background),
#       tag="ARXIV ..." small label. clip "MAP:<name>" draws a map, "BLACK" a dark plate.
S = [
 # --- HOOK
 (0.0,  "TLrS8-B2HGI", 30.5, dict(z=1.18, ay=0.0)),
 (1.4,  "eilKL4CV2qw", 12.0, dict(z=1.25, ay=0.0)),
 (2.7,  "mESomL7jmec", 8.0,  dict(z=1.3, ay=0.25, tag="ARXIV KADRLAR")),
 (4.2,  "_pNlZ-qGHdg", 13.0, dict(z=1.1, ay=0.3)),
 (5.6,  "RWiBJwqNnf0", 13.0, dict(z=1.45, ay=0.12)),
 (7.4,  "d9iHoY3XnOM", 18.5, dict(z=1.2, ay=0.0)),
 (9.2,  "32lgLay6SBk", 125.0, dict(z=1.12, ay=0.3)),
 (11.4, "1krLvYR97Sg", 168.0, dict(z=1.12, ay=0.3)),
 # --- INTRO CARD
 (13.9, "N3K5CT357Xo", 30.0, dict(blur=True)),
 # --- ISRAEL
 (19.3, "eilKL4CV2qw", 6.0, dict(z=1.25, ay=0.0)),
 (20.9, "TLrS8-B2HGI", 105.0, dict(z=1.15, ay=0.0)),
 (24.6, "CMwQPhurN1Q", 33.0, dict(blur=True)),
 (30.4, "CMwQPhurN1Q", 57.0, dict(z=1.08, ay=0.0)),
 (33.2, "CMwQPhurN1Q", 60.0, dict(z=1.08, ay=0.0)),
 (34.2, "TLrS8-B2HGI", 55.0, dict(crop=(0.0, 0.03, 0.655, 0.62))),
 (38.6, "TLrS8-B2HGI", 66.0, dict(crop=(0.0, 0.03, 0.655, 0.62))),
 (44.0, "TLrS8-B2HGI", 14.0, dict(z=1.12, ay=0.0)),
 (47.4, "CMwQPhurN1Q", 15.5, dict(z=1.35, ay=0.2)),
 (50.6, "CMwQPhurN1Q", 36.0, dict(z=1.08, ay=0.0)),
 (52.7, "CMwQPhurN1Q", 87.0, dict(z=1.08, ay=0.0, tag="ARXIV KADRLAR")),
 # --- HORMUZ
 (55.6, "MAP:hormuz", 0, {}),
 (58.0, "7cbTMAHouuI", 30.0, dict(z=1.22, ay=0.0)),
 (62.5, "uLlrLZa_e-Q", 24.0, dict(z=1.5, ay=0.3, tag="ARXIV KADRLAR")),
 (65.0, "uLlrLZa_e-Q", 27.0, dict(z=1.5, ay=0.3, tag="ARXIV KADRLAR")),
 (67.7, "7cbTMAHouuI", 200.0, dict(z=1.22, ay=0.0)),
 (70.1, "uLlrLZa_e-Q", 51.0, dict(z=1.5, ay=0.3, tag="ARXIV KADRLAR")),
 (73.0, "uLlrLZa_e-Q", 54.5, dict(z=1.5, ay=0.3, tag="ARXIV KADRLAR")),
 (76.7, "uLlrLZa_e-Q", 33.0, dict(z=1.5, ay=0.3)),
 (80.1, "uLlrLZa_e-Q", 48.0, dict(blur=True)),
 (84.9, "YMGCnp1n9pI", 70.0, dict(crop=(0.328, 0.066, 0.655, 0.654))),
 (88.0, "YMGCnp1n9pI", 105.0, dict(crop=(0.328, 0.066, 0.655, 0.654))),
 (90.8, "YMGCnp1n9pI", 125.0, dict(crop=(0.328, 0.066, 0.655, 0.654))),
 (92.6, "mESomL7jmec", 8.0, dict(z=1.3, ay=0.25, tag="ARXIV KADRLAR")),
 (96.5, "mESomL7jmec", 15.0, dict(z=1.3, ay=0.25, tag="ARXIV KADRLAR")),
 (101.2, "mESomL7jmec", 20.0, dict(blur=True)),
 (104.1, "MAP:saudi", 0, {}),
 (106.8, "_pNlZ-qGHdg", 33.0, dict(z=1.1, ay=0.3)),
 (109.1, "_pNlZ-qGHdg", 36.0, dict(z=1.1, ay=0.3)),
 (111.3, "FFaBHbwSRb4", 0.5, dict(z=1.3, ay=0.9)),
 (114.0, "_pNlZ-qGHdg", 12.5, dict(z=1.1, ay=0.3)),
 (116.5, "FFaBHbwSRb4", 16.0, dict(z=1.3, ay=0.9)),
 (119.6, "X702i6tnf28", 24.0, dict(z=1.1, ay=0.3)),
 (122.8, "mESomL7jmec", 10.0, dict(blur=True)),
 # --- UKRAINE
 (128.2, "MAP:ukraine", 0, {}),
 (130.9, "GEO1XJhoN6w", 3.0, dict(z=1.2, ay=0.6, tag="ARXIV: ABU-DABI MUZOKARALARI, NOYABR")),
 (134.7, "GEO1XJhoN6w", 9.0, dict(z=1.2, ay=0.6, tag="ARXIV: ABU-DABI MUZOKARALARI, NOYABR")),
 (138.9, "GEO1XJhoN6w", 18.0, dict(blur=True)),
 (142.6, "d9iHoY3XnOM", 18.5, dict(z=1.2, ay=0.0)),
 (145.0, "GNIN31ftooo", 120.0, dict(z=1.1, ay=0.3)),
 (148.9, "GNIN31ftooo", 105.5, dict(z=1.1, ay=0.3)),
 (150.6, "qdGin1IPgh0", 40.0, dict(blur=True)),
 (153.8, "MAP:taganrog", 0, {}),
 (156.5, "qOKVnQsYPw8", 1.0, dict(z=1.15, ay=0.0)),
 (158.0, "qOKVnQsYPw8", 25.0, dict(blur=True)),
 # --- WASHINGTON
 (164.2, "qdGin1IPgh0", 60.0, {}),
 (166.0, "uupfrqmSHr0", 8.5, dict(z=1.22, ay=0.0)),
 (169.2, "eqQW-TOTITY", 153.0, dict(blur=True)),
 (173.2, "eqQW-TOTITY", 207.5, dict(z=1.15, ay=0.0)),
 # --- COLOMBIA
 (177.6, "MAP:colombia", 0, {}),
 (180.3, "tyLmxJwWVak", 85.0, dict(fill=True, crop=(0.33, 0.0, 0.34, 0.86))),
 (185.3, "4C3TZlc7uaA", 30.0, dict(z=1.25, ay=0.0)),
 (188.6, "4C3TZlc7uaA", 12.0, dict(z=1.25, ay=0.0)),
 (191.0, "tyLmxJwWVak", 160.0, dict(fill=True, crop=(0.33, 0.0, 0.34, 0.86))),
 # --- UZBEKISTAN / CHESS
 (193.0, "N3K5CT357Xo", 10.0, dict(blur=True)),
 (195.1, "e58DKJUDfPo", 30.0, {}),
 (197.1, "1krLvYR97Sg", 168.5, dict(z=1.12, ay=0.3)),
 (199.3, "32lgLay6SBk", 93.0, dict(z=1.1, ay=0.3)),
 (201.9, "32lgLay6SBk", 300.0, dict(blur=True)),
 (208.8, "32lgLay6SBk", 62.0, dict(z=1.1, ay=0.3)),
 (210.5, "32lgLay6SBk", 400.0, dict(z=1.12, ay=0.3)),
 # --- TARIFFS
 (213.4, "N3K5CT357Xo", 60.0, {}),
 (219.5, "N3K5CT357Xo", 90.0, dict(blur=True)),
 (224.6, "N3K5CT357Xo", 120.0, dict(blur=True)),
 # --- MIRZIYOYEV / IDA
 (232.0, "N3K5CT357Xo", 150.0, {}),
 (236.2, "N3K5CT357Xo", 175.0, dict(blur=True)),
 (243.0, "N3K5CT357Xo", 200.0, {}),
 # --- FED
 (247.5, "RWiBJwqNnf0", 14.0, dict(z=1.45, ay=0.12)),
 (250.9, "S_rOGbw_C50", 40.0, dict(blur=True)),
 (256.9, "S_rOGbw_C50", 60.0, dict(blur=True)),
 (260.3, "RWiBJwqNnf0", 22.0, dict(z=1.45, ay=0.12)),
 (263.1, "S_rOGbw_C50", 100.0, dict(blur=True)),
 (267.3, "d9iHoY3XnOM", 25.0, dict(z=1.22, ay=0.0)),
 (270.5, "uLlrLZa_e-Q", 45.0, dict(z=1.5, ay=0.3)),
 (275.3, "N3K5CT357Xo", 240.0, {}),
 (278.7, "uLlrLZa_e-Q", 27.5, dict(blur=True)),
 # --- TECH
 (285.5, "_VSNpaHDUdg", 15.0, dict(z=1.2, ay=0.0)),
 (288.5, "_VSNpaHDUdg", 33.5, dict(z=1.2, ay=0.0)),
 (291.0, "P7YituoG-18", 48.0, dict(z=1.22, ay=0.0)),
 (294.4, "Ea8en-5e-yQ", 8.0, dict(fill=True, crop=(0.06, 0.39, 0.88, 0.145))),
 # --- SPORT
 (298.7, "DrCI4m2Egvo", 67.0, dict(z=1.25, ax=0.2, ay=0.7)),
 (302.7, "DrCI4m2Egvo", 147.0, dict(z=1.25, ax=0.2, ay=0.7)),
 (304.7, "2J4qUyT6SAk", 100.0, dict(z=1.1, ay=0.4)),
 (308.9, "2xltpNwqmX4", 12.0, dict(z=1.28, ay=0.0)),
 # --- SUMMARY / OUTRO
 (316.9, "N3K5CT357Xo", 280.0, dict(blur=True)),
 (320.3, "eilKL4CV2qw", 20.0, dict(z=1.25, ay=0.0)),
 (322.5, "mESomL7jmec", 18.0, dict(z=1.3, ay=0.25)),
 (324.5, "1krLvYR97Sg", 5.0, dict(z=1.1, ay=0.3)),
 (328.4, "e58DKJUDfPo", 100.0, {}),
 (333.6, "e58DKJUDfPo", 140.0, dict(blur=True)),
]

# Lower thirds: (t0, t1, tag, headline)
LT = [
 (19.6, 24.4, "ISROIL", "Knesset bugun Eyzenkot hukumatiga ishonch ovozi beradi"),
 (30.6, 47.2, "ISROIL", "Eyzenkot ultra-ortodokslar bilan koalitsiya kelishuvini imzaladi"),
 (47.6, 55.4, "ISROIL", "Netanyaxu bosh vazir lavozimini tark etadi"),
 (58.2, 80.0, "FORS KO‘RFAZI", "AQSH Eronni ogohlantirdi, yangi sanksiyalar e’lon qilindi"),
 (85.1, 92.5, "ERON", "Yoqilg‘i tanqisligi: maktablar va banklar yopildi"),
 (92.8, 101.0, "HORMUZ", "Eron xabari: ikki kemada kuchli portlash sodir bo‘ldi"),
 (107.0, 119.4, "SAUDIYA ARABISTONI", "Husiylar Riyodga hujum qilganini da’vo qilmoqda"),
 (131.1, 138.7, "UKRAINA", "Kiyev AQSH va Yevropa bilan xavfsizlik kafolatlarini muhokama qildi"),
 (142.8, 150.4, "UKRAINA", "Reuters: Tramp Ukrainaga yordamni to‘xtatish bilan tahdid qilgan"),
 (164.4, 169.0, "AQSH", "Senat yil oxiri xarajatlar paketini o‘tkaza olmadi"),
 (173.4, 177.4, "AQSH", "Hukumat ishi qisman to‘xtashi mumkin"),
 (180.5, 192.8, "KOLUMBIYA", "Pastoda terakt: hujum prezidentga qaratilgan bo‘lishi mumkin"),
 (195.3, 201.7, "SHAXMAT", "Jahon chempionati, Jeneva: Sindarov — Gukesh"),
 (209.0, 213.2, "SHAXMAT", "Gukesh faqat g‘alaba bilan o‘yinda qolishi mumkin"),
 (213.6, 219.3, "O‘ZBEKISTON", "Issiqlik va issiq suv uchun yangi tariflar kuchga kirdi"),
 (232.2, 235.9, "O‘ZBEKISTON", "Prezident Shavkat Mirziyoyev muhim bayonot berdi"),
 (243.2, 247.3, "O‘ZBEKISTON", "Xalqaro moliya tizimidagi o‘rin o‘zgarmoqda"),
 (247.7, 250.7, "IQTISODIYOT", "Federal rezerv stavkani 25 bazis punktga oshirdi"),
 (260.5, 262.9, "IQTISODIYOT", "Sabab: yuqori inflyatsiya"),
 (267.5, 278.5, "IQTISODIYOT", "Yuqori stavka dollarni mustahkamlaydi, mintaqa valyutalariga bosim"),
 (285.7, 294.2, "TEXNOLOGIYA", "Nvidia: Jensen Xuangning asosiy maoshi 1 dollarga tushirildi"),
 (294.6, 298.5, "YEVROPA", "Yevropa Ittifoqi raqamli yevro bo‘yicha siyosiy kelishuvga erishdi"),
 (298.9, 304.5, "SPORT", "Arsenal 2:4 Real Madrid — Mbappedan dubl"),
 (304.9, 308.7, "SPORT", "Liverpul 1:2 Porto"),
 (309.1, 316.7, "SPORT", "Kristian Eriksen 34 yoshida futbolni tark etdi"),
]

# Name supers: (t0, t1, name, role)
NAMES = [
 (21.2, 24.3, "Gadi Eyzenkot", "Sobiq Bosh shtab boshlig‘i"),
 (58.4, 62.3, "Skott Bessent", "AQSH moliya vaziri"),
 (119.8, 122.6, "UNOPS rahbari", "BMT loyihalar xizmati"),
 (185.5, 188.4, "Abelardo de la Espriella", "Kolumbiya prezidenti"),
 (197.3, 201.7, "Javohir Sindarov", "O‘zbekiston"),
 (208.9, 210.4, "Dommaraju Gukesh", "Amaldagi jahon chempioni"),
]

# Full-screen cards: (t0, t1, kind, data)
CARDS = [
 (13.9, 19.3, "intro", {}),
 (24.6, 30.4, "stat", dict(kicker="ISROIL · KNESSET", title="Ishonch ovozi", rows=[("17:30", "mahalliy vaqt"), ("20:30", "Toshkent vaqti")])),
 (80.1, 84.9, "quote", dict(kicker="SKOTT BESSENT", text="Bugun dengizda Eron neftini tashiyotgan kema yo‘q", src="AQSH moliya vaziri bayonoti")),
 (101.2, 104.1, "quote", dict(kicker="HORMUZ BO‘G‘OZI", text="Bu ma’lumotni hozircha faqat Eron tomoni bermoqda", src="Mustaqil tasdiq yo‘q")),
 (122.8, 128.2, "stat", dict(kicker="BMT · UNOPS", title="Ochlik xavfi", big="45 mln", sub="kishi — Hormuzdagi uzilishlar tufayli")),
 (138.9, 142.6, "quote", dict(kicker="RUSTAM UMEROV", text="Xavfsizlik kafolatlari va urushdan keyingi tiklanish rejasi muhokama qilindi", src="Ukraina MXX kotibi")),
 (150.6, 153.8, "quote", dict(kicker="REUTERS", text="Qo‘shinlarni Yevropadan olib chiqish masalasi ham ko‘tarilgan", src="Agentlik qo‘lga kiritgan hujjat asosida")),
 (158.0, 164.2, "stat", dict(kicker="TAGANROG · ROSTOV VILOYATI", title="Hujum oqibatlari", rows=[("8", "kishi halok bo‘ldi"), ("78", "kishi yaralandi")], foot="Raqamlar Rossiya tomoniga tegishli")),
 (169.2, 173.2, "vote", dict(kicker="AQSH SENATI", title="Xarajatlar paketi", a=("50", "YOQLAB"), b=("45", "QARSHI"), need="Kerakli ovoz: 60")),
 (193.0, 195.1, "section", dict(title="O‘ZBEKISTON", sub="yangiliklari")),
 (201.9, 208.8, "score", dict(kicker="JAHON CHEMPIONATI · JENEVA", a=("SINDAROV", "7"), b=("GUKESH", "5"), foot="13-partiya · Toshkent vaqti bilan 19:00", note="Durang ham Sindarovga chempionlik unvonini beradi")),
 (219.5, 224.6, "stat", dict(kicker="ISSIQLIK VA ISSIQ SUV", title="Yangi tariflar", rows=[("10-dekabr", "gacha oldindan to‘laganlar"), ("2 oy", "eski narxda oladi")])),
 (224.6, 232.0, "stat", dict(kicker="2028-YILDAN BOSHLAB", title="Tariflar inflyatsiyaga bog‘lanadi", big="≤ 10%", sub="yillik o‘sish chegarasi")),
 (236.2, 243.0, "quote", dict(kicker="SHAVKAT MIRZIYOYEV", text="O‘zbekiston 2028-yilda Jahon banki Xalqaro taraqqiyot assotsiatsiyasi donoriga aylanadi", src="Toshkentdagi xalqaro uchrashuvda")),
 (250.9, 256.9, "stat", dict(kicker="AQSH FEDERAL REZERV TIZIMI", title="Asosiy stavka", big="4,00–4,25%", sub="+25 bazis punkt")),
 (256.9, 260.3, "stat", dict(kicker="QAROR", title="Bir ovozdan", big="12 : 0", sub="Federal ochiq bozor qo‘mitasi")),
 (263.1, 267.3, "quote", dict(kicker="FED PROGNOZI", text="2027-yilda stavka yana oshishi mumkin", src="Federal rezerv bayonoti")),
 (278.7, 285.5, "stat", dict(kicker="NEFT BOZORI", title="Brent markasi", big="≈ $89,06", sub="bir barrel narxi")),
 (316.9, 320.3, "section", dict(title="XULOSA", sub="bugun e’tibor uch nuqtada")),
 (320.3, 322.5, "point", dict(n="1", text="Isroildagi ishonch ovozi")),
 (322.5, 324.5, "point", dict(n="2", text="Hormuzdagi tanglik")),
 (324.5, 328.4, "point", dict(n="3", text="Jenevadagi hal qiluvchi partiya")),
 (333.6, END, "outro", {}),
]

# Maps: name -> spec
MAPS = {
 "hormuz": dict(center=(53.5, 26.8), span=30, hi=["IRN"], dim=["SAU", "ARE", "OMN", "QAT", "KWT", "IRQ", "BHR"],
                labels=[("ERON", 54.5, 31.0), ("SAUDIYA ARABISTONI", 47.5, 23.5), ("BAA", 54.0, 23.6), ("UMMON", 57.2, 21.5), ("QATAR", 51.2, 25.4)],
                pts=[("Hormuz bo‘g‘ozi", 56.4, 26.55)], title="FORS KO‘RFAZI"),
 "saudi": dict(center=(46.0, 20.5), span=32, hi=["SAU", "YEM"], dim=["OMN", "ARE", "IRN", "EGY", "JOR", "IRQ"],
               labels=[("SAUDIYA ARABISTONI", 45.0, 22.5), ("YAMAN", 47.5, 15.6)],
               pts=[("Riyod", 46.72, 24.71), ("San’o", 44.2, 15.35)], arrow=((44.2, 15.35), (46.72, 24.71)), focus=(45.5, 20.0), title="RIYOD"),
 "ukraine": dict(center=(34.0, 48.6), span=30, hi=["UKR"], dim=["RUS", "BLR", "POL", "ROU", "MDA", "HUN", "SVK"],
                 labels=[("UKRAINA", 31.0, 49.0), ("ROSSIYA", 41.0, 51.5), ("BELARUS", 27.5, 53.2)],
                 pts=[("Kiyev", 30.52, 50.45)], title="UKRAINA"),
 "taganrog": dict(center=(38.0, 47.6), span=14, hi=["RUS"], dim=["UKR"],
                  labels=[("ROSSIYA", 41.2, 49.2), ("UKRAINA", 35.0, 48.6), ("Azov dengizi", 36.6, 46.2)],
                  pts=[("Taganrog", 38.9, 47.21), ("Rostov-na-Donu", 39.72, 47.24)], title="ROSTOV VILOYATI"),
 "colombia": dict(center=(-74.5, 4.0), span=24, hi=["COL"], dim=["ECU", "VEN", "PER", "BRA", "PAN"],
                  labels=[("KOLUMBIYA", -73.0, 5.6), ("EKVADOR", -78.4, -1.6), ("VENESUELA", -66.5, 7.6)],
                  pts=[("Pasto", -77.28, 1.21), ("Bogota", -74.07, 4.71)], title="KOLUMBIYA"),
}

TICKER = [
 "Isroil: Knesset bugun Eyzenkot hukumatiga ishonch ovozi beradi",
 "Fors ko‘rfazi: AQSH Eronga yangi sanksiyalar e’lon qildi",
 "BMT: Hormuzdagi uzilishlar 45 mln kishini ochlik xavfiga duchor qilishi mumkin",
 "Fed stavkani 4,00–4,25% oralig‘iga ko‘tardi",
 "Jeneva: Javohir Sindarov jahon chempionligiga bir qadam yaqin",
 "Issiqlik va issiq suv uchun yangi tariflar kuchga kirdi",
]

# Section transitions (whoosh + flash)
WHOOSH = [13.9, 19.3, 55.6, 104.1, 128.2, 153.8, 164.2, 177.6, 193.0, 213.4, 232.0, 247.5, 285.5, 298.7, 316.9, 333.6]
FLASH = [13.9, 55.6, 128.2, 164.2, 177.6, 193.0, 247.5, 285.5, 298.7, 316.9]
HOOK_CUTS = [1.4, 2.7, 4.2, 5.6, 7.4, 9.2, 11.4]
