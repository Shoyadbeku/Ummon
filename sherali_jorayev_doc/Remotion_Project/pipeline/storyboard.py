"""Storyboard: every shot is tied to the sentence it illustrates.
kind: video (YouTube via snapyt.app) | image (Wikimedia Commons) | graphic (original motion graphic, no footage)
"""
import json

SRC = {
    "L8L0-qTniqk": ("Sherali Jo'rayev (rasmiy kanal)", "Sherali Jo'rayev - Oy yuzingga (jonli ijro) 2018"),
    "8CkXJwFt858": ("Sherali Jo'rayev (rasmiy kanal)", "Sherali Jo'rayev - O'zbegim (jonli ijro) 2018"),
    "YBsW3p74Pgw": ("Sherali Jo'rayev (rasmiy kanal)", "Sherali Jo'rayev - Birinchi muhabbatim (jonli ijro) 2018"),
    "L7FdrSglfzk": ("Sherali Jo'rayev (rasmiy kanal)", "Sherali Jo'rayev - Karvon (jonli ijro) 2018"),
    "llyNNBCqoug": ("Sherali Juraev Team", "Sherali Jo'rayev Erkin Vohidov bilan | O'rtada Begona Yo'q | Eksklyuziv arxiv"),
    "jVDbRAt1IQ0": ("Daryo", "Xalq hofizi Sherali Jo'rayev olamdan o'tdi"),
    "txx_RYtC6E8": ("Sherali Juraev Team", "Sahna Orqasidan: Sherali Juraev va Sevara Nazarxon | 2019-yil Konsertidan"),
    "lndcZPmmY_M": ("Sherali Juraev Team", "Sherali Jo'rayev - Bilmassan (Jaloliddin Rumiy kechasi)"),
    "ejNiM2XtAKU": ("Jasur Hamroyev", "Shohjahon Jo'rayev va Zohirshoh Jo'rayev ilk marta duet kuyladi"),
    "GciMQ1npP8M": ("Farhod M12 Retro Uz", "Sherali Jo'rayev vs Muhriddin Xoliqov 1991 yil to'yda (Retro video)"),
    "Hgc4IFrlUhk": ("Qalampir UZ", "Sherali Jo'rayev \"O'zbegim\" bilan Mustaqillik tantanalarida"),
    "x3Zp_zCkBUc": ("New Vizual, Pozitiv, Creator, Owners", "Asaka City Uzbekistan"),
    "qHb2iejif84": ("Sherali Juraev Team", "Sherali va Oybarchin | Musiqiy Drama"),
    "h6S_pRLBLvk": ("Sherali Jo'rayev (rasmiy kanal)", "Sherali Jo'rayev - Bo'yingga Munosib (Konsert 1992)"),
    "7gJCJzJ7Stc": ("Sherali Jo'rayev (rasmiy kanal)", "Sherali Jo'rayev - Tavallud kuni 2004"),
}
LABEL = {
    "L8L0-qTniqk": "Manba: Sherali Jo'rayev (rasmiy kanal) / YouTube",
    "8CkXJwFt858": "Manba: Sherali Jo'rayev (rasmiy kanal) / YouTube",
    "YBsW3p74Pgw": "Manba: Sherali Jo'rayev (rasmiy kanal) / YouTube",
    "L7FdrSglfzk": "Manba: Sherali Jo'rayev (rasmiy kanal) / YouTube",
    "llyNNBCqoug": "Arxiv: Sherali Juraev Team / YouTube",
    "jVDbRAt1IQ0": "Manba: Daryo / YouTube",
    "txx_RYtC6E8": "Manba: Sherali Juraev Team / YouTube · 2019-yilgi konsert",
    "lndcZPmmY_M": "Manba: Sherali Juraev Team / YouTube · Rumiy kechasi",
    "ejNiM2XtAKU": "Manba: Jasur Hamroyev / YouTube",
    "GciMQ1npP8M": "Arxiv: Farhod M12 Retro Uz / YouTube · 1991",
    "Hgc4IFrlUhk": "Manba: Qalampir UZ / YouTube · O'zbekiston 24 efiri, 2017",
    "x3Zp_zCkBUc": "Manba: New Vizual / YouTube · Asaka",
    "qHb2iejif84": "Film: \"Sherali va Oybarchin\" (1989) · Sherali Juraev Team / YouTube",
    "h6S_pRLBLvk": "Arxiv: Sherali Jo'rayev (rasmiy kanal) / YouTube · Konsert 1992",
    "7gJCJzJ7Stc": "Arxiv: Sherali Jo'rayev (rasmiy kanal) / YouTube · \"Tavallud kuni\" 2004",
}
IMG = {
    "navoiy": ("img/navoiy.jpg", "Rasm: Wikimedia Commons · Public domain"),
    "hofiz": ("img/hofiz.jpg", "Rasm: Wikimedia Commons · Public domain (BnF)"),
    "nizomiy": ("img/nizomiy.jpg", "Rasm: Wikimedia Commons · Public domain"),
    "usmon": ("img/usmon.jpg", "Rasm: Wikimedia Commons · CC BY-SA 4.0"),
    "rumiy": ("img/rumiy.jpg", "Rasm: Wikimedia Commons · Public domain"),
    "queen": ("img/queen.jpg", "Rasm: Wikimedia Commons · Public domain (1959)"),
    "kaaba": ("img/kaaba.jpg", "Rasm: Wikimedia Commons · CC BY 2.0 · Ka'ba (bugungi ko'rinish)"),
    "makka": ("img/makka.jpg", "Rasm: Wikimedia Commons · CC BY-SA 4.0 · Masjid al-Haram"),
    "elyurt": ("img/elyurt.jpg", "Rasm: Wikimedia Commons · \"El-yurt hurmati\" ordeni"),
}

S = []  # shots


def v(t0, t1, src, ss, fx="in", why="", fit="cover", crop=None):
    S.append(dict(t0=t0, t1=t1, kind="video", src=src, ss=ss, fx=fx, fit=fit, crop=crop, label=LABEL[src], why=why))


def im(t0, t1, key, fx="in", why="", fit="cover"):
    S.append(dict(t0=t0, t1=t1, kind="image", src=key, fx=fx, fit=fit, label=IMG[key][1], why=why))


def g(t0, t1, comp, why="", **props):
    S.append(dict(t0=t0, t1=t1, kind="graphic", src=comp, props=props, label="", why=why))


FILM = "640:480:107:0"  # 4:3 picture inside the source's own blurred 16:9 frame

# ---- HOOK (0-15)
v(0.0, 1.7, "L8L0-qTniqk", 105.6, "in", "Ovoz haqida: hofizning yaqin plan ijrosi")
v(1.7, 3.1, "8CkXJwFt858", 201.0, "right", "Tinglovchilar: 'uni eshitgan har qanday inson'")
v(3.1, 5.0, "YBsW3p74Pgw", 210.5, "in", "Hofizning emotsional yaqin plani")
v(5.0, 7.3, "8CkXJwFt858", 73.5, "out", "Katta sahna: konsert ko'lami")
v(7.3, 8.8, "L8L0-qTniqk", 126.0, "left", "'zal jim bo'lib qolardi' — zal")
v(8.8, 10.8, "8CkXJwFt858", 393.0, "in", "Sahnadagi hofiz")
v(10.8, 12.9, "lndcZPmmY_M", 240.5, "in", "'tor chertilishi' — hofizning o'z cholg'usi, yaqin plan")
v(12.9, 15.2, "YBsW3p74Pgw", 432.0, "right", "'minglab odamlar' — zal")
# ---- INTRO
v(15.2, 19.2, "jVDbRAt1IQ0", 70.0, "in", "Ism aytiladi: hofiz portreti (Daryo)")
v(19.2, 22.6, "Hgc4IFrlUhk", 50.5, "in", "'shunchaki qo'shiqchi emas'")
v(22.6, 26.4, "8CkXJwFt858", 116.0, "in", "'millatning ruhi, dardi' — 'O'zbegim' ijrosi")
v(26.4, 28.6, "8CkXJwFt858", 265.0, "in", "'O'zbegim' aytiladi — shu qo'shiq ijrosi")
v(28.6, 30.9, "YBsW3p74Pgw", 150.0, "in", "'Birinchi muhabbatim' — shu qo'shiq ijrosi")
v(30.9, 33.6, "L7FdrSglfzk", 13.0, "in", "'Karvon' — shu qo'shiq ijrosi")
v(33.6, 37.2, "jVDbRAt1IQ0", 120.5, "in", "'hayotida' — yosh hofizning arxiv surati")
v(37.2, 40.6, "GciMQ1npP8M", 8.0, "in", "Arxiv: 1991 yil")
v(40.6, 43.6, "llyNNBCqoug", 157.0, "in", "Davrada tor chalib kuylash")
v(43.6, 46.7, "YBsW3p74Pgw", 29.5, "in", "'hurmatingiz ortadi' — kulib turgan hofiz")
g(46.7, 55.34, "TenFacts", "'o'nta fakt' — sarlavha grafikasi", bg="8CkXJwFt858")
# ---- FACT 1
g(55.34, 60.1, "FactCard", "Fakt sarlavhasi", n=1, title="Asl ismi va tug'ilgan kunining muqaddas siri")
g(60.1, 64.2, "DateCard", "'12-aprel deb biladi'", big="12", small="APREL", note="ko'pchilik biladigan sana")
v(64.2, 69.9, "jVDbRAt1IQ0", 62.0, "in", "'haqiqiy tug'ilgan sanasi emas' — yoshlikdagi arxiv efir")
g(69.9, 74.4, "MapAsaka", "'1947, Andijon viloyati, Asaka' — xarita")
v(74.4, 76.5, "x3Zp_zCkBUc", 150.0, "right", "Asaka shahri (bugungi ko'rinish)")
g(76.5, 79.6, "NameCard", "'Shermat, ya'ni Shermuhammad'", a="SHERMAT", b="SHERMUHAMMAD", year="1947")
g(79.6, 84.5, "NameCard", "'ismini rasman Sherali deb o'zgartirgan'", a="SHERMAT", b="SHERALI", year="80-yillar oxiri")
g(84.5, 90.4, "DateCard", "'qaysi sanada tug'ilgani qayd etilmagan'", big="?", small="SANA NOMA'LUM", note="1947")
v(90.4, 94.0, "7gJCJzJ7Stc", 5450.8, "in", "'ramziy tug'ilgan kun' — \"Tavallud kuni\" bazmi, 2004")
v(94.0, 97.6, "L8L0-qTniqk", 207.0, "in", "'12-aprelni ramziy tug'ilgan kun sifatida tanlagan'")
g(97.6, 99.3, "Question", "'Nega aynan 12-aprel?'", text="NEGA AYNAN 12-APREL?")
im(99.3, 104.9, "makka", "in", "'Makka shahriga borganida' — Masjid al-Haram")
im(104.9, 115.0, "kaaba", "in", "'Ka'baning ichiga kirish sharafi' — Ka'ba")
v(115.0, 120.1, "lndcZPmmY_M", 133.0, "in", "'qayta tug'ilgan kuni deb bilgan' — hofizning chuqur ifodasi")
# ---- FACT 2
g(120.1, 125.2, "FactCard", "", n=2, title="Teleekranlardan uzoq yillar chetlatilishi")
v(125.2, 127.6, "8CkXJwFt858", 200.0, "left", "'qarsaklar' — olqishlayotgan zal")
v(127.6, 130.0, "8CkXJwFt858", 72.5, "out", "'shon-shuhrat' — katta sahna")
g(130.0, 135.1, "OffAir", "'2002-yildan TV va radioda chiqishi to'xtatilgan'", year="2002", bg="jVDbRAt1IQ0", bgss=62.0)
g(135.1, 141.6, "Counter", "'qariyb 15 yil' — hisoblagich", to=15, unit="YIL", sub="katta ekranlardan uzoqda", bg="lndcZPmmY_M", bgss=150.0)
v(141.6, 146.0, "h6S_pRLBLvk", 348.0, "in", "'xalq muhabbati' — konsert tomoshabinlari (arxiv, 1992)")
v(146.0, 150.0, "llyNNBCqoug", 292.0, "in", "Davradagi tinglovchilar")
v(150.0, 153.0, "GciMQ1npP8M", 50.0, "in", "'to'ylarda' — to'y (arxiv)")
v(153.0, 156.6, "llyNNBCqoug", 337.0, "in", "'xonadonlarda' — uy davrasida ijro")
v(156.6, 160.4, "lndcZPmmY_M", 151.0, "in", "'hech qachon nolimagan' — sokin ijro")
v(160.4, 163.9, "llyNNBCqoug", 202.0, "in", "'sabr va matonat bilan ijodini davom ettirgan'")
v(163.9, 166.9, "Hgc4IFrlUhk", 6.5, "out", "'2017 — yana davlat televideniyesida' — O'zbekiston 24 efiri")
v(166.9, 169.6, "Hgc4IFrlUhk", 36.0, "in", "2017 Mustaqillik tantanasi, 'O'zbegim'")
v(169.6, 172.3, "Hgc4IFrlUhk", 154.0, "right", "'butun mamlakat bayramdek kutib olgan' — tomoshabinlar")
# ---- FACT 3
g(172.3, 177.9, "FactCard", "", n=3, title="Afsonaviy \"O'zbegim\" qo'shig'i", bg="8CkXJwFt858", bgss=116.0)
v(177.9, 181.6, "llyNNBCqoug", 606.0, "in", "'Erkin Vohidov' — shoir (arxiv davra)")
v(181.6, 186.6, "Hgc4IFrlUhk", 270.5, "out", "'norasmiy madhiya' — Mustaqillik tantanasida 'O'zbegim'")
v(186.6, 190.5, "Hgc4IFrlUhk", 286.0, "in", "'O'zbegim' ijrosi")
v(190.5, 194.5, "8CkXJwFt858", 307.5, "left", "'jahon musiqa olamida e'tirof'")
g(194.5, 208.2, "Album", "'2005, Buyuk Britaniya, xalqaro albom' — original grafika (muqova tasdiqlanmagan)")
v(208.2, 212.4, "8CkXJwFt858", 456.5, "in", "'millionlab marta tinglanib' — zal")
v(212.4, 216.9, "8CkXJwFt858", 498.5, "in", "'o'zbeklarni birlashtirib' — 'O'zbegim' final")
# ---- FACT 4
g(216.9, 220.3, "FactCard", "", n=4, title="Qirolicha Yelizaveta II sharafiga tantana")
im(220.3, 227.2, "queen", "in", "'Yelizaveta II' — qirolicha portreti")
g(227.2, 241.5, "EventCard", "'2004-yil 23-aprel, Toshkent, elchi qarorgohi, 78 yillik yubiley, 1000+ mehmon'")
v(241.5, 246.8, "7gJCJzJ7Stc", 5810.0, "in", "'asosiy san'atkorlardan biri — Sherali Jo'rayev': 2004-yildagi ko'rinishi (elchixona tantanasi kadri topilmadi, bu boshqa tadbir)")
v(246.8, 250.4, "txx_RYtC6E8", 167.0, "in", "'Sevara Nazarxon' — ikkalasi bir sahnada (2019, boshqa konsert)")
g(250.4, 257.0, "Ensemble", "'shotlandiyalik mashhur ansambl' — footage topilmadi, grafika")
# ---- FACT 5
g(257.0, 262.7, "FactCard", "", n=5, title="Yuksak didli bastakor va shoir")
g(262.7, 271.8, "Counter", "'600 dan ziyod, mingga yaqin qo'shiq'", to=600, unit="+ QO'SHIQ", sub="ayrim hisob-kitoblarga ko'ra ~1000", bg="llyNNBCqoug", bgss=336.0)
v(271.8, 275.2, "lndcZPmmY_M", 26.0, "in", "'yengil-yelpi so'zlarga murojaat qilmagan'")
g(275.2, 277.1, "Poet", "'Alisher Navoiy' — rasm yuklanmadi (Wikimedia 429)", name="ALISHER NAVOIY")
g(277.1, 278.0, "Poet", "'Bobur' — rasm topilmadi", name="ZAHIRIDDIN MUHAMMAD BOBUR")
im(278.0, 279.4, "hofiz", "in", "'Hofiz Sheroziy'")
g(279.4, 283.8, "Poet", "'Nizomiy Ganjaviy' — rasm yuklanmadi (Wikimedia 429)", name="NIZOMIY GANJAVIY")
g(283.8, 284.8, "Poet", "'Abdulla Oripov' — rasm topilmadi", name="ABDULLA ORIPOV")
v(284.8, 285.9, "llyNNBCqoug", 606.0, "none", "'Erkin Vohidov'")
im(285.9, 289.0, "usmon", "in", "'Usmon Azim'")
g(289.0, 300.4, "SongList", "Hofiz matnini o'zi yozgan qo'shiqlar", bg="L8L0-qTniqk", bgss=24.0)
v(300.4, 303.6, "lndcZPmmY_M", 62.0, "in", "'o'z uyida Rumiy kechalari' — Rumiy kechasidan ijro")
im(303.6, 306.2, "rumiy", "in", "'Jaloliddin Rumiy'")
v(306.2, 308.3, "lndcZPmmY_M", 420.0, "in", "Rumiy kechasi")
# ---- FACT 6
g(308.3, 314.8, "FactCard", "", n=6, title="Yozuvchilik faoliyati")
v(314.8, 318.8, "jVDbRAt1IQ0", 171.0, "in", "'kitoblar ham yozgan' — kitoblar bilan (Daryo)")
g(318.8, 324.0, "Book", "'1988 — \"Bola dunyoni tebratar\"'", year="1988", title="Bola dunyoni tebratar")
v(324.0, 333.5, "jVDbRAt1IQ0", 153.5, "in", "'\"Bir qo'shiq kuylayki\" — ikkinchi kitob' — kitob muqovasi (Daryo)")
v(333.5, 339.5, "jVDbRAt1IQ0", 162.5, "in", "'Yozuvchilar uyushmasida taqdimot' (Daryo)")
g(339.5, 345.1, "DateCard", "'a'zolik guvohnomasi'", big="4", small="MAY 2023", note="O'zbekiston Yozuvchilar uyushmasi")
# ---- FACT 7
g(345.1, 348.9, "FactCard", "", n=7, title="Kino olamidagi unutilmas iz")
v(348.9, 352.6, "qHb2iejif84", 6211.0, "in", "'\"Sherali va Oybarchin\"' — Sherali roli", "contain", FILM)
v(352.6, 355.6, "qHb2iejif84", 6378.0, "right", "Filmdan karvon sahnasi", "contain", FILM)
v(355.6, 358.6, "qHb2iejif84", 9594.0, "in", "Oybarchin obrazi", "contain", FILM)
v(358.6, 362.8, "qHb2iejif84", 6087.0, "in", "'O'zbekfilm, Tojikfilm, Ozarbayjonfilm hamkorligi'", "contain", FILM)
v(362.8, 367.4, "qHb2iejif84", 6336.0, "in", "'bosh rolni mahorat bilan ijro etgan'", "contain", FILM)
v(367.4, 373.0, "qHb2iejif84", 6669.0, "in", "'ssenariysini ham yozgan'", "contain", FILM)
v(373.0, 378.1, "qHb2iejif84", 6795.0, "in", "'aktyorlik va dramaturglik salohiyati'", "contain", FILM)
# ---- FACT 8
g(378.1, 381.9, "FactCard", "", n=8, title="Siyosatdagi mas'uliyatli yillar")
v(381.9, 386.5, "h6S_pRLBLvk", 6.5, "in", "'Mustaqillik arafasida va ilk yillarida' — 1992 konsert arxivi")
v(386.5, 390.4, "h6S_pRLBLvk", 100.0, "in", "'xalq vakili' — 1992 yilgi tomoshabinlar")
g(390.4, 398.8, "Deputy", "'1990–1995 Oliy Kengash deputati'")
v(398.8, 402.5, "h6S_pRLBLvk", 317.0, "in", "'sahnadan yangragan so'zlari' — 1992 konsert")
v(402.5, 406.2, "8CkXJwFt858", 117.0, "in", "'xalqqa ruhiy dalda'")
# ---- FACT 9
g(406.2, 410.7, "FactCard", "", n=9, title="Yuksak davlat mukofotlari va e'tirof")
g(410.7, 421.7, "Timeline", "'1972–1976 Toshkent, Shodlik, Andijon, filarmoniya'", items=[["1972–1976", "Toshkentdagi oliy san'at dargohi"], ["", "\"Shodlik\" ansambli"], ["", "Andijon viloyat filarmoniyasi"], ["", "O'zbekiston davlat filarmoniyasi"]])
g(421.7, 433.8, "Timeline", "'1987 xalq artisti, 1991 Navoiy mukofoti'", items=[["1987", "O'zbekiston xalq artisti"], ["1991", "Alisher Navoiy nomidagi Davlat mukofoti"]])
g(433.8, 444.4, "Poet", "'\"El-yurt hurmati\" ordeni' — rasm yuklanmadi (Wikimedia 429)", name="\"EL-YURT HURMATI\" ORDENI")
# ---- FACT 10
g(444.4, 451.9, "FactCard", "", n=10, title="Maktabi, farzandlari va abadiy merosi")
v(451.9, 456.8, "8CkXJwFt858", 413.5, "in", "'ulkan ijodiy maktab qoldirdi'")
v(456.8, 462.8, "GciMQ1npP8M", 26.0, "in", "'Muhriddin Holiqov' — 1991 yilgi to'yda ustozi bilan")
v(462.8, 466.0, "ejNiM2XtAKU", 55.0, "in", "'Shohjahon va Zohirshoh' — ikkalasi sahnada")
v(466.0, 468.8, "ejNiM2XtAKU", 135.0, "in", "O'g'illar duet kuylamoqda")
v(468.8, 472.2, "ejNiM2XtAKU", 214.0, "in", "Ota tomosha qilmoqda")
g(472.2, 479.4, "Memorial", "'2023-yil 4-sentabr ... ko'z yumdi'", bg="jVDbRAt1IQ0", bgss=37.0)
v(479.4, 484.0, "jVDbRAt1IQ0", 53.5, "in", "'janoza namoziga minglab muxlislar' (Daryo)")
v(484.0, 489.2, "jVDbRAt1IQ0", 56.5, "out", "'so'nggi yo'lga kuzatishdi' (Daryo)")
v(489.2, 492.8, "jVDbRAt1IQ0", 20.5, "in", "'haqiqiy san'atkor hech qachon o'lmaydi'")
v(492.8, 495.2, "YBsW3p74Pgw", 90.0, "in", "'Birinchi muhabbatim'")
g(495.2, 497.4, "SongTitle", "'Atirgulim' — video yuklanmadi, nom grafikasi", text="ATIRGULIM", bg="L8L0-qTniqk", bgss=146.0)
g(497.4, 499.4, "SongTitle", "'Gulbadan'", text="GULBADAN", bg="L7FdrSglfzk", bgss=70.0)
g(499.4, 501.6, "SongTitle", "'Eski do'stlar'", text="ESKI DO'STLAR", bg="YBsW3p74Pgw", bgss=190.0)
v(501.6, 504.0, "8CkXJwFt858", 431.5, "in", "'millionlab qalblarda' — zal")
v(504.0, 508.0, "jVDbRAt1IQ0", 13.0, "in", "'o'zbek qo'shiqchiligining chinakam afsonasi'")
v(508.0, 513.3, "L8L0-qTniqk", 207.5, "out", "Yakuniy portret")
g(513.3, 535.5, "Outro", "Tomoshabinga savol va obuna chaqiruvi", bg="L8L0-qTniqk", bgss=228.0)
g(535.5, 547.0, "Credits", "VIDEO MANBALARI")

# sanity
S.sort(key=lambda s: s["t0"])
for a, b in zip(S, S[1:]):
    assert abs(a["t1"] - b["t0"]) < 0.05, (a["t0"], a["t1"], b["t0"])
for i, s in enumerate(S):
    s["id"] = f"s{i:03d}"
json.dump({"shots": S, "sources": SRC, "images": IMG}, open("storyboard.json", "w"), ensure_ascii=False, indent=1)
print(len(S), "shots;", sum(1 for s in S if s["kind"] == "video"), "video;", sum(1 for s in S if s["kind"] == "image"), "image")
