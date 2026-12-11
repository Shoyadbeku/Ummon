"""Montaj jadvali (EDL). Har bir sahna: boshlanish vaqti (ovoz bo'yicha, soniya),
manba video, manbadagi vaqt, kesish (crop) usuli va ustiga qo'yiladigan grafikalar.
Sahna davomiyligi = keyingi sahna boshlanishi - joriy boshlanish."""

# Manbalar: YouTube ID -> (ekrandagi qisqa manba yozuvi, to'liq nom)
SOURCES = {
    "xU8O8gUykwI": ("VIDEO: Chess.com / YouTube", "THE MOMENT Javokhir Sindarov BECAME WORLD CHESS CHAMPION!", "Chess.com and Chesscom Events"),
    "jd78WAvjakI": ("VIDEO: FIDE efiri / Aditya Sur Roy, YouTube", "The moment Javokhir Sindarov became the world champion", "Aditya Sur Roy (FIDE efiridan)"),
    "2weYbhGcxrw": ("VIDEO: ChessBase India / YouTube", "Insane Celebrations after Javokhir Sindarov became the World Chess Champion!", "ChessBase India"),
    "DEofpj_3tw0": ("VIDEO: ChessBase India / YouTube", "GUKESH hugs SINDAROV after losing the WORLD CHAMPIONSHIP!", "ChessBase India"),
    "_2d-1f12nxQ": ("VIDEO: Prezident matbuot xizmati / ChessBase India", "The President of Uzbekistan calls Javokhir Sindarov after he became the World Chess Champion", "ChessBase India (manba: Oʻzbekiston Prezidenti matbuot xizmati)"),
    "m5y9NGAtQpE": ("VIDEO: ChessBase India / YouTube", "Sindarov SACRIFICES THE QUEEN on his BIRTHDAY to defeat Gukesh!", "ChessBase India"),
    "sdWebD29kYE": ("VIDEO: ChessBase India / YouTube", "The Gem of Geneva | D.Gukesh vs Javokhir Sindarov | Game 6", "ChessBase India"),
    "zX1vGgbqukY": ("VIDEO: ChessBase India / YouTube", "This 20-year-old is a GENIUS | Javokhir Sindarov vs D. Gukesh | Game 5", "ChessBase India"),
    "1krLvYR97Sg": ("VIDEO: ChessBase India / YouTube", "The Phoenix Rises | Javokhir Sindarov vs D. Gukesh | Game 11", "ChessBase India"),
    "HlmhDl_KnOY": ("ARXIV: ChessBase India / YouTube", "Final Moments of Gukesh Winning World Championship", "ChessBase India"),
    "v9ni9YS4SoE": ("VIDEO: FIDE / YouTube", "Press Conference | Game 13 | Salesforce FIDE World Championship 2026", "FIDE chess"),
    "gL5PTum0R0c": ("VIDEO: FIDE matbuot anjumani / YouTube", "Sindarov Full Interview after winning Candidates 2026", "Daily Dose of Chess Clips (FIDE efiridan)"),
    "UIo7qGf4F3M": ("ARXIV: ChessBase India / YouTube", "And they are the Champions | Team Uzbekistan is the winner of the 44th Chess Olympiad", "ChessBase India"),
    "4sdf2ZU7YgQ": ("ARXIV: ChessBase India / YouTube", "19-year-old Uzbek star creates History | FIDE World Cup Final 2025", "ChessBase India"),
    "DeJ_ilKE-mY": ("ARXIV: ChessBase India / YouTube", "12-year-old Javokhir Sindarov, the boy who will be a big challenge to Pragg and Nihal", "ChessBase India"),
}

# Kesish usullari (manba 1920x1080 pikselida): broadcaster grafikalarini kadrdan chiqarish uchun
CROPS = {
    "CBI": "1728:972:96:40",      # ChessBase India: burchakdagi logotiplar
    "CC": "1440:810:0:100",       # Chess.com: o'ngdagi doska paneli va pastki tablo
    "CCB": "1728:972:96:20",      # Chess.com: o'yindan keyingi kadrlar
    "J": "1600:900:160:150",      # FIDE efiri: 'GAME 13' belgisi
    "DE": "1600:900:160:60",      # ChessBase India: pastki izohlar
    "P": "1472:828:224:90",       # Prezident videosi: subtitr va logotiplar
    "FP": "1728:972:96:54",       # FIDE matbuot anjumani
    "S6R": "1280:720:640:80",     # 6-partiya: chapdagi doska paneli
    "S6L": "1280:720:0:80",       # 6-partiya: o'ngdagi doska paneli
    "GL": "1600:900:160:0",       # Nomzodlar turniri matbuot anjumani
    "FULL": "1920:1080:0:0",
}

# Sahna turlari:
#   clip  — video lavha (Ken Burns harakati bilan)
#   card  — xiralashtirilgan video fon + to'liq ekranli grafika
#   split — ikki kadr yonma-yon (VS kartasi)
# ov: [(png nomi, kechikish soniyasi)]
# nat: manba ovozining balandligi (0 = o'chirilgan)
# fx: 'flash' (oq chaqnash), 'impact', 'whoosh' (tovush effektlari)
S = []


def sc(t, src, ss, crop="CBI", kind="clip", ov=(), nat=0.0, fx=(), zoom="in", speed=1.0):
    S.append(dict(t=t, src=src, ss=ss, crop=crop, kind=kind, ov=list(ov), nat=nat, fx=list(fx), zoom=zoom, speed=speed))


# ---------------- HOOK ----------------
sc(0.00, "jd78WAvjakI", 87.0, "J", nat=0.35, fx=["impact"])               # Oxirgi yurish qilindi
sc(2.20, "DEofpj_3tw0", 40.5, "DE", nat=0.3)                               # Raqib qo'l uzatdi
sc(3.65, "2weYbhGcxrw", 400.0, nat=0.45, fx=["flash", "whoosh"])          # Jenevada O'zbek bayrog'i
sc(5.50, "2weYbhGcxrw", 342.0, nat=0.45)
sc(7.40, "2weYbhGcxrw", 36.0, nat=0.4)                                    # Millionlab odamlar ekran oldida
sc(9.10, "2weYbhGcxrw", 305.0, nat=0.45)
sc(10.90, "2weYbhGcxrw", 665.0, ov=[("hl_champion", 0.15)], nat=0.25, fx=["impact", "flash"], speed=0.7)  # 19-mutlaq jahon chempioni
sc(14.55, "v9ni9YS4SoE", 1600.0, "FP", ov=[("lt_sindarov_champ", 0.2)])   # Ismi Javohir Sindarov
sc(16.80, "2weYbhGcxrw", 190.0, nat=0.3)                                  # Shunchaki sport g'alabasi emas
sc(18.85, "2weYbhGcxrw", 418.0, nat=0.3, speed=0.75)                       # Eng katta kun
sc(22.00, "sdWebD29kYE", 101.0, ov=[("hl_title", 0.1)], fx=["whoosh", "impact"])  # Bugun aytib beraman
sc(25.70, "1krLvYR97Sg", 104.0)                                           # mag'lubiyat
sc(27.20, "m5y9NGAtQpE", 4.0)                                             # tug'ilgan kun sovg'asi
sc(28.75, "xU8O8gUykwI", 200.0, "CC")                                     # oxirgi partiyadagi lahzalar

# ---------------- KIM KIM BILAN ----------------
sc(32.80, "v9ni9YS4SoE", 640.0, "FP", kind="split", ov=[("vs", 0.1)], fx=["whoosh", "impact"])
sc(35.00, "v9ni9YS4SoE", 652.0, "FP", ov=[("lt_gukesh", 0.2)])            # Gukesh Dommaraju
sc(39.40, "HlmhDl_KnOY", 284.0, "FULL", ov=[("ar_singapore", 0.1), ("is_18", 0.9)])  # 18 yoshda chempion
sc(43.30, "v9ni9YS4SoE", 1545.0, "FP", ov=[("lt_sindarov", 0.2)], fx=["whoosh"])     # 21 yoshli Javohir
sc(46.60, "DeJ_ilKE-mY", 70.0, "CBI", ov=[("tl_0", 0.1)], fx=["whoosh"])  # 4,5 yosh, bobosi
sc(50.70, "DeJ_ilKE-mY", 1.0, "CBI", ov=[("ar_2018", 0.05), ("tl_1", 0.1)])           # 12 yoshda GM
sc(53.00, "UIo7qGf4F3M", 108.0, "CBI", ov=[("ar_chennai", 0.05), ("tl_2", 0.1)], nat=0.2)  # Olimpiada 2022
sc(55.50, "UIo7qGf4F3M", 135.0, "CBI", ov=[("ar_chennai", 0.0), ("tl_2", 0.0)], nat=0.2)
sc(57.80, "4sdf2ZU7YgQ", 2.0, "CBI", ov=[("ar_goa", 0.05), ("tl_3", 0.1)])  # Jahon kubogi 2025
sc(60.00, "4sdf2ZU7YgQ", 290.0, "CBI", ov=[("ar_goa", 0.0), ("tl_3", 0.0)], nat=0.25)
sc(62.70, "gL5PTum0R0c", 20.0, "GL", ov=[("tag_cand", 0.2)], fx=["whoosh"])  # Nomzodlar turniri, Kipr
sc(66.00, "gL5PTum0R0c", 60.0, "GL", kind="card", ov=[("st_cand", 0.0), ("is_record", 2.1)], fx=["impact"])
sc(70.70, "zX1vGgbqukY", 125.0)                                           # bellashish huquqi

# ---------------- MATCH ----------------
sc(74.40, "sdWebD29kYE", 26.0, ov=[("tag_geneva", 0.2)], fx=["whoosh"])   # 24-noyabr, Jeneva
sc(76.60, "zX1vGgbqukY", 110.0)
sc(77.60, "sdWebD29kYE", 140.0, kind="card", ov=[("tr_0", 0.0)])        # 14 partiya
sc(79.60, "sdWebD29kYE", 145.0, kind="card", ov=[("tr_4", 0.0)])        # 4 durang
sc(81.80, "zX1vGgbqukY", 220.0)                                           # bir-birini sinab ko'rdi
sc(83.90, "zX1vGgbqukY", 185.0, ov=[("tag_g5", 0.1)], fx=["whoosh"])     # 5-partiya
sc(86.30, "zX1vGgbqukY", 147.0)                                           # vaqt tanqisligi, Gukesh xato
sc(88.70, "zX1vGgbqukY", 1042.0)                                          # Javohir qo'ldan bermadi
sc(90.80, "sdWebD29kYE", 102.0, ov=[("tag_g6", 0.1)], fx=["whoosh"])     # 6-partiya, qora donalar
sc(93.90, "sdWebD29kYE", 128.0)                                           # sifat qurbon
sc(96.90, "sdWebD29kYE", 762.0, "S6L")                                    # Gukesh 25-yurishda taslim
sc(100.00, "sdWebD29kYE", 738.0, "S6R", kind="card", ov=[("sb_4_2", 0.0)], fx=["impact"])   # 4-2
sc(101.70, "sdWebD29kYE", 150.0, kind="card", ov=[("tr_10", 0.0)], fx=["whoosh"])           # yana 4 durang
sc(103.90, "1krLvYR97Sg", 120.0)                                          # ustunlik saqlanardi
sc(105.50, "1krLvYR97Sg", 128.0, ov=[("tag_g11", 0.1)], fx=["whoosh"])   # 11-partiya
sc(108.10, "1krLvYR97Sg", 1216.0)                                         # Gukesh endshpil
sc(111.00, "1krLvYR97Sg", 1240.0)                                         # Javohir yutqazdi
sc(112.30, "1krLvYR97Sg", 1250.0, kind="card", ov=[("sb_6_5", 0.0)], fx=["impact"])  # 6-5
sc(114.50, "1krLvYR97Sg", 1225.0)                                         # hayajon
sc(117.00, "xU8O8gUykwI", 125.0, "CC")                                    # tashabbus Gukeshga o'tadimi?
sc(119.00, "m5y9NGAtQpE", 6.0)                                            # Javob ertasi kuni
sc(121.00, "m5y9NGAtQpE", 9.0, ov=[("tag_g12", 0.1)], fx=["whoosh"])     # 8-dekabr, 21 yosh
sc(124.60, "m5y9NGAtQpE", 13.0)                                           # qora donalar
sc(127.00, "m5y9NGAtQpE", 20.0)                                           # farzin yurishi
sc(129.70, "m5y9NGAtQpE", 24.5)                                           # Gukesh darhol taslim
sc(131.70, "m5y9NGAtQpE", 62.0)                                           # tug'ilgan kun sovg'asi
sc(135.70, "m5y9NGAtQpE", 2.0, kind="card", ov=[("sb_7_5", 0.0)], fx=["impact"])  # 7-5
sc(137.90, "xU8O8gUykwI", 2.0, "CC", ov=[("tag_g13", 0.1)], fx=["whoosh"])  # 13-partiya, durang yetarli
sc(141.00, "xU8O8gUykwI", 78.0, "CC")                                     # eng og'ir partiya
sc(144.90, "xU8O8gUykwI", 178.0, "CC")                                    # FIDE: Gukesh g'alabaga yaqin
sc(148.10, "xU8O8gUykwI", 214.0, "CC", ov=[("clock40", 0.4)], fx=["tick"])  # 40 daqiqa
sc(154.00, "xU8O8gUykwI", 302.0, "CC")                                    # sovuqqonlik bilan himoya
sc(156.55, "xU8O8gUykwI", 355.0, "CC")                                    # otini qurbon qildi
sc(158.30, "jd78WAvjakI", 58.0, "J")                                      # 5 soatdan oshgan kurash
sc(161.40, "xU8O8gUykwI", 548.0, "CCB", ov=[("is_68", 0.2)])             # 68-yurish
sc(163.90, "xU8O8gUykwI", 560.0, "CCB", kind="card", ov=[("sb_final", 0.0)], fx=["impact", "flash"])  # 7,5-5,5

# ---------------- RAQAMLAR ----------------
sc(166.50, "jd78WAvjakI", 100.0, "J", kind="card", ov=[("tr_13", 0.0)], fx=["whoosh"])
sc(168.00, "jd78WAvjakI", 103.0, "J", kind="card", ov=[("st_wdl", 0.0)])   # 3 g'alaba, 9 durang, 1 mag'lubiyat
sc(171.00, "jd78WAvjakI", 108.0, "J", kind="card", ov=[("st_age", 0.0)], fx=["impact"])  # 21 yosh 2 kun
sc(173.30, "jd78WAvjakI", 99.5, "J", ov=[("is_second", 0.3)])           # ikkinchi eng yosh
sc(178.70, "DEofpj_3tw0", 52.0, "DE")                                    # mukofot jamg'armasi
sc(183.00, "2weYbhGcxrw", 22.0, fx=["whoosh"], nat=0.25)                  # ahamiyati haqida
sc(185.40, "2weYbhGcxrw", 362.0, nat=0.45)                                # muxlislar hayqiriq
sc(188.30, "2weYbhGcxrw", 420.0, nat=0.45)
sc(191.00, "v9ni9YS4SoE", 106.0, "FP", ov=[("tag_press", 0.2)])          # matbuot anjumani, Gukesh
sc(194.50, "DEofpj_3tw0", 47.0, "DE", speed=0.8)                          # sportchilik odobi
sc(198.70, "v9ni9YS4SoE", 1760.0, "FP")                                   # Javohir minnatdorlik
sc(202.60, "_2d-1f12nxQ", 10.5, "P", ov=[("lt_president", 0.3)], fx=["whoosh"])  # Prezident qo'ng'iroq
sc(207.00, "_2d-1f12nxQ", 16.0, "P", ov=[("is_order", 0.3)])            # orden
sc(210.90, "gL5PTum0R0c", 100.0, "GL", ov=[("ar_cand", 0.1)], fx=["whoosh"])  # nomzodlar turniridan keyin va'da
sc(216.70, "2weYbhGcxrw", 668.0, nat=0.2, speed=0.75)                    # va'dasini bajardi
sc(219.10, "m5y9NGAtQpE", 152.0)                                          # medal ham pul ham emas
sc(222.50, "UIo7qGf4F3M", 19.0, ov=[("ar_chennai", 0.1)])                # bir necha yil oldin
sc(226.70, "2weYbhGcxrw", 404.0, ov=[("hl_crown", 0.2)], nat=0.3, fx=["impact"])  # jahon toji O'zbekistonda
sc(230.90, "DeJ_ilKE-mY", 3.0, "CBI", ov=[("ar_2018", 0.05)])           # minglab bolalarga signal
sc(233.40, "4sdf2ZU7YgQ", 388.0)
sc(235.00, "UIo7qGf4F3M", 145.0, nat=0.15)                               # to'g'ri tizim, sabr, mehnat
sc(239.00, "sdWebD29kYE", 52.0, ov=[("is_closing", 0.2)], fx=["whoosh"])  # 12-dekabr marosim
sc(243.20, "2weYbhGcxrw", 741.0, nat=0.3)                                 # vatanga qaytish bayram
sc(248.80, "2weYbhGcxrw", 345.0, kind="card", ov=[("q_card", 0.0)], fx=["whoosh", "impact"])  # savol
sc(250.80, "zX1vGgbqukY", 1042.0, ov=[("poll_1", 0.1)])                  # 5-partiya g'alabasi
sc(253.30, "m5y9NGAtQpE", 20.0, ov=[("poll_2", 0.1)], fx=["whoosh"])     # tug'ilgan kun zarbasi
sc(256.90, "xU8O8gUykwI", 302.0, "CC", ov=[("poll_3", 0.1)], fx=["whoosh"])  # temirdek himoya
sc(258.60, "2weYbhGcxrw", 395.0, ov=[("cm_card", 0.1)], nat=0.25)       # izohlarda yozing
sc(260.40, "2weYbhGcxrw", 680.0, kind="card", ov=[("end_card", 0.2)], fx=["whoosh"], nat=0.15)
END = 272.0
