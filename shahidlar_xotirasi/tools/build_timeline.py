"""Builds scene_timeline.json + subtitles.json from the narration analysis.
All times are seconds in the original narration. Strings "@<sec>" inside props are
converted to frames relative to the scene start."""
import json, sys, os

DUR = 394.104
FPS = 30
OUT = sys.argv[1]

# ---------------- Subtitles (corrected Uzbek, aligned to Whisper segment times) ----------------
SUBS = [
 (0.00, 1.98, "Toshkent teleminorasini hamma biladi."),
 (2.10, 5.44, "Uni ko‘rmagan, uning yonidan o‘tmagan odam kam."),
 (6.34, 9.84, "Uning yonida, Bo‘zsuv kanali bo‘yida chiroyli bir bog‘ bor."),
 (10.04, 15.36, "Unda archalar, qarag‘aylar, oq qayinlar va kichkina ko‘prik bor."),
 (15.62, 18.40, "Odamlar u yerda sayr qilib, suratga tushadi."),
 (19.28, 23.50, "Lekin bu bog‘ ostida nima topilganini hamma ham bilmaydi."),
 (24.66, 28.96, "1990-yillarning oxirida shu yerda qurilish ishlari olib borilayotgan edi."),
 (28.96, 33.56, "Ishchilar yer qazishayotganda inson suyaklariga duch kelishdi."),
 (33.74, 35.00, "Bitta emas."),
 (35.18, 35.92, "Ko‘p."),
 (36.96, 42.08, "Ma’lum bo‘lishicha, bu joy bir paytlar hech kimga aytilmagan maxfiy qabriston bo‘lgan."),
 (42.46, 48.36, "Bu yerda 1930-yillarda odamlar otilgan va yashirincha ko‘mib yuborilgan."),
 (48.90, 53.54, "Bu videoda o‘sha yillarda nima bo‘lganini, qanday qilib bir kechada"),
 (53.60, 57.28, "minglab o‘zbek oilalari otasiz, akasiz qolganini"),
 (57.28, 62.88, "va nima uchun bobolarimiz bu haqda butun umr shivirlab gapirganini aytib beraman."),
 (63.38, 67.06, "Oxirida esa bugun har bir oila o‘z bobolari haqida"),
 (67.18, 70.04, "qanday ma’lumot topishi mumkinligi haqida gapiraman."),
 (70.86, 74.00, "Avval o‘sha yillarning manzarasini ko‘z oldingizga keltiring."),
 (74.86, 76.22, "1937-yil."),
 (76.96, 79.36, "Qishloqda yoki mahallada tun. Hamma uxlagan."),
 (79.60, 82.08, "Birdan ko‘chada mashina tovushi eshitiladi."),
 (82.50, 85.06, "O‘sha paytda qishloqda mashina juda kam edi."),
 (85.22, 88.74, "Shuning uchun mashina ovozi eshitilsa, hamma uyg‘onib ketardi"),
 (88.96, 90.78, "va yuragi orqaga tortib ketardi."),
 (91.42, 94.08, "Mashina kimningdir darvozasi oldida to‘xtaydi."),
 (94.96, 95.68, "Eshik taqillaydi."),
 (96.22, 97.82, "Bir necha kishi ichkari kiradi."),
 (98.12, 101.96, "Uyni tintuv qilishadi, kitoblarini, qog‘ozlarini olib ketishadi."),
 (102.96, 105.00, "Keyin uy egasini olib chiqib ketishadi."),
 (105.62, 108.06, "Xotini va bolalari eshik oldida qoladi."),
 (108.96, 111.36, "Ular uni boshqa hech qachon ko‘rishmaydi."),
 (111.76, 116.44, "Bu mashinani xalq «qora mashina» yoki «qora quzg‘un» deb atagan."),
 (116.70, 120.84, "Uning nomini eshitganda, ko‘plar hozir ham jim bo‘lib qolishadi."),
 (121.08, 122.68, "Xo‘sh, bu nima edi?"),
 (123.32, 131.04, "1937–1938-yillarda Sovet Ittifoqida «Katta terror» deb atalgan kampaniya o‘tkazildi."),
 (131.22, 136.50, "Stalin buyrug‘i bilan butun mamlakat bo‘ylab «xalq dushmanlari»ni qidirish boshlandi."),
 (136.94, 140.22, "Har bir respublikaga, har bir viloyatga reja berildi:"),
 (140.96, 143.60, "shuncha odam hibsga olinishi, shunchasi otilishi kerak."),
 (144.62, 148.48, "To‘g‘ri eshitdingiz, odam otish ham reja asosida bajarilgan."),
 (149.16, 155.18, "O‘rta Osiyo respublikalarida bu operatsiya 1937-yilning 10-avgustida boshlandi."),
 (155.30, 160.38, "Faqat bir necha oy ichida, ya’ni 1938-yilning 1-yanvarigacha,"),
 (160.56, 163.76, "O‘zbekistonda 10 700 kishi hibsga olindi."),
 (164.18, 167.62, "Ularning yarmidan ko‘pi «sobiq quloq» deb ayblandi."),
 (168.14, 174.18, "Rasmiy ma’lumotlarga ko‘ra, faqat 1937–1938-yillarning o‘zida"),
 (174.96, 177.52, "O‘zbekistonda 7 000 ga yaqin yurtdoshimiz otib tashlangan."),
 (178.96, 183.92, "1937-yildan 1953-yilgacha 100 000 kishi qatag‘on qilingan,"),
 (184.02, 186.34, "ulardan 13 000 kishi otilgan."),
 (186.74, 188.48, "Bu odamlar kimlar edi?"),
 (188.80, 192.64, "Ular orasida mullalar, o‘qituvchilar, shoirlar,"),
 (192.74, 196.92, "kolxoz raislari, partiya xodimlari, oddiy dehqonlar va hunarmandlar bor edi."),
 (197.52, 200.56, "Ba’zilari Stalinni tanqid qilgan edi."),
 (200.56, 202.78, "Lekin ko‘pchiligi hech qanday ayb qilmagan edi."),
 (202.98, 208.28, "Ularni kimdir yozib bergan yoki ularning nomi ro‘yxatda chiqib qolgan edi, xolos."),
 (208.68, 211.16, "Endi eng og‘ir qismga keldik."),
 (211.82, 217.60, "1938-yil oktabr oyida Toshkentga SSSR Oliy sudining Harbiy kollegiyasi keldi."),
 (217.62, 221.54, "U bir necha kun ichida yuzlab odamlarni otishga hukm qildi."),
 (222.18, 223.94, "Hukm chiqarilishi bilanoq ijro etilardi."),
 (224.36, 227.34, "Ko‘pincha sud bir necha daqiqa davom etardi."),
 (228.08, 232.30, "Shu kunlarda, 1938-yilning 4–5-oktabr kechasi"),
 (232.30, 237.74, "o‘zbek adabiyotining eng buyuk vakillari — «O‘tkan kunlar» romanini yozgan Abdulla Qodiriy,"),
 (237.92, 241.84, "shoir Cho‘lpon va olim Abdurauf Fitrat otib tashlandi."),
 (241.86, 243.42, "Ularni qayerda otishgan?"),
 (244.40, 249.02, "Aynan o‘sha joyda — bugun siz sayr qiladigan Shahidlar xotirasi xiyobonida."),
 (249.38, 256.62, "Prezident matbuot xizmati buni tasdiqlab, qatllar hozirgi xiyobon joylashgan maydonda amalga oshirilganini ta’kidlagan."),
 (257.04, 258.40, "Endi o‘ylab ko‘ring."),
 (258.60, 262.22, "«O‘tkan kunlar»ni o‘qib yig‘lagan bo‘lsangiz, uning muallifi"),
 (262.22, 266.44, "aynan siz sayr qiladigan bog‘da kechasi nomsiz qabrga ko‘mib yuborilgan."),
 (266.44, 269.82, "Oilalar-chi? Ular ham jazolandi."),
 (269.92, 275.30, "«Xalq dushmanining xotini» va «xalq dushmanining farzandi» degan tamg‘a bilan yashashga majbur bo‘ldi."),
 (275.30, 277.72, "Ko‘plari ishdan haydaldi. O‘qishga qabul qilinmadi."),
 (278.12, 282.30, "Ba’zi oilalar boshqa joyga ko‘chib ketdi. Ba’zilari familiyasini o‘zgartirdi."),
 (282.56, 286.44, "Mana shuning uchun bobo-buvilaringiz bu haqda deyarli gapirmagan."),
 (286.64, 289.92, "Ular qo‘rqqan. Qo‘rquv avloddan avlodga o‘tgan."),
 (290.06, 294.98, "«Ko‘p gapirma», «Siyosatga aralashma», «Tilingni tiy» kabi gaplar o‘sha yillardan qolgan."),
 (295.16, 298.02, "Endi videoning boshida va’da qilgan narsaga keldik."),
 (298.46, 302.30, "Mustaqillikdan keyin bu tarix ochila boshladi."),
 (302.30, 306.16, "2000-yilda o‘sha qabrlar topilgan joyda «Shahidlar xotirasi» yodgorlik majmuasi ochildi."),
 (306.22, 311.20, "2002-yilda esa u yerda Qatag‘on qurbonlari xotirasi muzeyi tashkil etildi."),
 (311.20, 316.06, "Har yili 31-avgust Qatag‘on qurbonlarini yod etish kuni sifatida nishonlanadi."),
 (316.50, 322.70, "Bugungi kunda olimlar arxivlardan qatag‘on qilinganlarning nomlarini tiklab, ularni oqlash ishlarini davom ettirmoqda."),
 (322.82, 327.00, "Qatag‘on qurbonlari yashagan uylarga xotira lavhalari o‘rnatila boshlandi."),
 (327.00, 332.54, "Agar oilangizda 1930-yillarda olib ketilgan va qaytib kelmagan bobo bo‘lsa,"),
 (332.66, 336.00, "uning taqdiri haqida ma’lumot topish mumkin."),
 (336.00, 339.64, "Buning uchun Qatag‘on qurbonlari xotirasi muzeyiga va arxivlarga murojaat qilishingiz kerak."),
 (339.84, 346.20, "Ko‘p oilalar shu yo‘l bilan bobolari qachon, nima uchun hukm qilingani va keyinchalik oqlanganini bilib oldi."),
 (346.24, 353.56, "Keyingi safar teleminora yonidan o‘tganingizda yoki o‘sha bog‘da sayr qilganingizda, bir lahza to‘xtang."),
 (354.04, 360.26, "Oyog‘ingiz ostidagi yer hech qachon uyiga qaytmagan minglab otalarning so‘nggi manzili bo‘lgan."),
 (360.84, 366.34, "Izohlarda yozing: oilangizda 1930-yillarda olib ketilgan bobolar bormi?"),
 (366.48, 370.00, "Ular haqida oilangizda nima deyishadi?"),
 (370.02, 374.00, "Ehtimol, qora mashina haqidagi hikoyalarni bobo-buvingizdan eshitgandirsiz."),
 (374.20, 377.58, "Bu xotiralarni yozib qoldiring, har birini o‘qiymiz."),
 (378.30, 383.88, "Agar ota-bobolarimiz tarixidagi yashirib kelingan haqiqatlarni bilishni istasangiz,"),
 (383.88, 387.50, "hoziroq kanalga obuna bo‘ling va qo‘ng‘iroqchani bosing."),
 (388.30, 393.94, "Bu videoni oilangizdagi eng keksa odamga ko‘rsating va undan so‘rang. Ko‘rishguncha!"),
]

TASH = [69.2797, 41.3111]
TOWER = [69.2856, 41.3459]  # Tashkent TV tower / Shahidlar xotirasi area
MOSCOW = [37.6173, 55.7558]
CA = ["Uzbekistan", "Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan"]

def S(start, kind, props=None, **kw):
    d = {"start": start, "kind": kind, "props": props or {}}
    d.update(kw)
    return d

def W(t, typ):
    return {"type": typ, "at": t}

scenes = [
 # ---- HOOK -----------------------------------------------------------------
 S(0.00, "map", {
    "cams": [{"f": 0, "lon": 22, "lat": 28, "scale": 360}, {"f": 34, "lon": 62, "lat": 41, "scale": 1250},
             {"f": 58, "lon": 69.0, "lat": 41.2, "scale": 7200}],
    "highlight": [{"names": ["Uzbekistan"], "at": 18}],
    "labels": [{"lon": 63.6, "lat": 41.9, "text": "O‘zbekiston", "at": 26, "size": 30}],
    "markers": [{"lon": TASH[0], "lat": TASH[1], "label": "Toshkent", "sub": "41.31° N · 69.28° E", "at": 40, "big": True}]},
   id="hook_map", sfx=[W(0.0, "whoosh"), W(0.9, "riser")]),
 S(1.95, "icon", {"img": "01_toshkent_teleminorasi", "kicker": "Toshkent", "title": ["Teleminora"],
                  "body": "Shaharning eng taniqli belgisi", "move": "pushIn", "layout": "right"},
   id="tower", tin="zoom", hud={"label": "TOSHKENT", "right": "41.35° N · 69.29° E"}, sfx=[W(1.9, "impact")]),
 S(3.75, "icon", {"img": "02_shahar_odamlari", "move": "panL", "layout": "center"}, id="people", tin="wipeL", sfx=[W(3.7, "whoosh")]),
 S(6.34, "icon", {"img": "03_bozsuv_kanali", "kicker": "Bo‘zsuv kanali bo‘yida", "title": ["Chiroyli", "bir bog‘"], "move": "rise", "layout": "left"},
   id="canal", tin="slideL", sfx=[W(6.2, "whoosh")]),
 S(10.04, "split", {"a": {"img": "04_bog_daraxtlari", "label": "Archalar · qarag‘aylar · oq qayinlar"},
                     "b": {"img": "05_kichkina_koprik", "label": "Kichkina ko‘prik", "at": "@13.9"}},
   id="garden", tin="wipeUp", sfx=[W(10.0, "whoosh"), W(13.9, "whoosh_down")]),
 S(15.62, "icon", {"img": "06_sayr_va_surat", "move": "drift", "layout": "center"}, id="walk", tin="blur"),
 S(19.28, "title", {"img": "07_yer_ostidagi_sir"}, id="title", tin="flash", sfx=[W(17.6, "riser"), W(19.28, "impact")]),
 # ---- I: the discovery -------------------------------------------------------
 S(24.66, "icon", {"img": "08_1990_qurilish", "kicker": "1990-yillar oxiri", "title": ["Qurilish", "ishlari"], "move": "panR", "layout": "right"},
   id="construction", tin="wipeUp", hud={"label": "TOSHKENT · 1990-YILLAR"}, sfx=[W(24.6, "whoosh")]),
 S(28.96, "spot", {"img": "09_yer_qazish_topilma", "caption": "Inson suyaklari"}, id="bones", tin="iris", sfx=[W(31.5, "impact")]),
 S(33.74, "statement", {"text": "Bitta emas. Ko‘p.", "img": "10_kop_qabrlar", "serif": False, "size": 190, "center": True,
                        "wordAt": ["@33.8", "@34.3", "@35.18"]}, id="many", tin="cut", sfx=[W(35.18, "impact")]),
 S(36.96, "icon", {"img": "11_maxfiy_qabriston", "kicker": "Ma’lum bo‘lishicha", "title": ["Maxfiy", "qabriston"],
                   "body": "Hech kimga aytilmagan joy", "move": "pushIn", "layout": "left"}, id="secret", tin="fade", sfx=[W(36.9, "whoosh_down")]),
 S(42.46, "date", {"text": "1930", "kicker": "Bu yerda", "sub": "-yillarda odamlar otilgan", "img": "12_1930_yillar_qatllar"},
   id="d1930", tin="zoom", sfx=[W(42.46, "impact")]),
 S(46.30, "icon", {"img": "13_yashirin_dafn", "move": "tiltIn", "layout": "center"}, id="burial", tin="blur"),
 S(48.90, "icon", {"img": "14_otasiz_qolgan_oilalar", "kicker": "Bu videoda", "title": ["Bir kechada", "minglab oilalar"],
                   "body": "otasiz, akasiz qolgan o‘zbek xonadonlari", "move": "pushIn", "layout": "right"}, id="families", tin="slideL", sfx=[W(48.8, "whoosh")]),
 S(57.28, "icon", {"img": "15_shivirlab_gapirish", "kicker": "Va nega", "title": ["Butun umr", "shivirlab", "gapirishgan"], "move": "drift", "layout": "left"},
   id="whisper", tin="wipeL", sfx=[W(57.2, "whoosh")]),
 S(63.38, "icon", {"img": "16_arxiv_qidirish", "kicker": "Oxirida", "title": ["Bobolaringiz", "izidan"],
                   "body": "Bugun har bir oila qanday ma’lumot topishi mumkin", "move": "pushIn", "layout": "right"}, id="archive_tease", tin="slideUp", sfx=[W(63.3, "whoosh")]),
 # ---- II: 1937 night -----------------------------------------------------------
 S(70.86, "statement", {"text": "Avval o‘sha yillarning manzarasini ko‘z oldingizga keltiring.", "kicker": "Tasavvur qiling", "size": 80,
                        "sync": [70.9, 73.9]}, id="imagine", tin="blur", sfx=[W(70.8, "whoosh_down")]),
 S(74.86, "date", {"text": "1937", "sub": "Tun", "img": "17_1937_qishloq_tuni"}, id="d1937", tin="flash",
   chapter={"num": "I", "text": "1937-yil tuni"}, sfx=[W(74.86, "impact")]),
 S(76.96, "icon", {"img": "18_uxlayotgan_mahalla", "kicker": "Qishloq yoki mahalla", "title": ["Hamma", "uxlagan"], "move": "pushIn", "layout": "left"},
   id="sleep", tin="fade"),
 S(79.60, "icon", {"img": "19_mashina_tovushi", "kicker": "Birdan", "title": ["Mashina", "tovushi"],
                   "body": "O‘sha paytda qishloqda mashina juda kam edi.", "move": "pushIn", "layout": "right"},
   id="car_sound", tin="cut", sfx=[W(79.4, "engine")]),
 S(85.22, "icon", {"img": "20_qorquv_yurak", "kicker": "Hamma uyg‘onib ketardi", "title": ["Yurak", "orqaga", "tortardi"], "move": "pushIn", "layout": "left"},
   id="fear", tin="zoom", sfx=[W(88.9, "heartbeat"), W(89.9, "heartbeat"), W(90.9, "heartbeat")]),
 S(91.42, "icon", {"img": "21_qora_mashina_darvoza", "move": "panR", "layout": "center"}, id="car_gate", tin="wipeL", sfx=[W(91.3, "engine")]),
 S(94.96, "icon", {"img": "22_eshik_taqillashi", "move": "pushIn", "layout": "center"}, id="knock", tin="cut", sfx=[W(94.96, "knock")]),
 S(96.22, "icon", {"img": "23_uyni_tintuv_qilish", "kicker": "Tintuv", "title": ["Kitoblar,", "qog‘ozlar"], "move": "panL", "layout": "right"},
   id="search", tin="slideL", sfx=[W(96.1, "whoosh")]),
 S(102.96, "icon", {"img": "24_uy_egasini_olib_ketish", "move": "panL", "layout": "center"}, id="taken", tin="wipeR", sfx=[W(102.9, "whoosh_down")]),
 S(105.62, "spot", {"img": "25_eshik_oldida_oila", "caption": "Boshqa hech qachon ko‘rishmaydi"}, id="left_behind", tin="iris"),
 S(111.76, "icon", {"img": "26_qora_quzgun", "kicker": "Xalq uni shunday atagan", "title": ["«Qora", "quzg‘un»"], "move": "pullOut", "layout": "right"},
   id="raven", tin="zoom", sfx=[W(114.42, "impact")]),
 S(121.08, "statement", {"text": "Xo‘sh, bu nima edi?", "serif": False, "size": 150, "center": True, "sync": [121.1, 122.6]}, id="what", tin="blur"),
 # ---- III: Great Terror -----------------------------------------------------------
 S(123.32, "date", {"text": "1937–1938", "size": 300, "kicker": "Sovet Ittifoqi", "sub": "«Katta terror»", "img": "27_katta_terror_1937"},
   id="terror", tin="flash", chapter={"num": "II", "text": "Katta terror"}, sfx=[W(123.32, "impact")]),
 S(131.22, "icon", {"img": "28_stalin_buyrugi", "kicker": "Kreml", "title": ["Stalin", "buyrug‘i"],
                    "body": "Butun mamlakat bo‘ylab qidiruv boshlandi", "move": "pushIn", "layout": "left"}, id="order", tin="slideUp", sfx=[W(131.1, "whoosh")]),
 S(134.24, "icon", {"img": "29_xalq_dushmani_tamgasi", "kicker": "Qidiruv", "title": ["«Xalq", "dushmanlari»"], "move": "tiltIn", "layout": "right"},
   id="enemy", tin="wipeL", sfx=[W(134.9, "stamp")]),
 S(136.94, "map", {
    "cams": [{"f": 0, "lon": 52, "lat": 48, "scale": 900}, {"f": 40, "lon": 54, "lat": 47, "scale": 960},
             {"f": 72, "lon": 64.2, "lat": 41.3, "scale": 3500}],
    "highlight": [{"names": CA, "at": 6, "color": "#c0392b"}, {"names": ["Uzbekistan"], "at": 44}],
    "dim": True,
    "markers": [{"lon": MOSCOW[0], "lat": MOSCOW[1], "label": "Moskva", "at": 0, "side": "l"}],
    "routes": [{"from": MOSCOW, "to": [69.28, 41.31], "at": 4}, {"from": MOSCOW, "to": [76.9, 43.25], "at": 7},
               {"from": MOSCOW, "to": [74.6, 42.87], "at": 10}, {"from": MOSCOW, "to": [68.78, 38.56], "at": 13},
               {"from": MOSCOW, "to": [58.38, 37.95], "at": 16}, {"from": MOSCOW, "to": [44.8, 41.7], "at": 19},
               {"from": MOSCOW, "to": [49.87, 40.41], "at": 22}, {"from": MOSCOW, "to": [30.52, 50.45], "at": 8},
               {"from": MOSCOW, "to": [27.56, 53.9], "at": 12}],
    "regions": {"at": 56, "seq": True, "every": 3},
    "labels": [{"lon": 64.5, "lat": 44.6, "text": "Har bir viloyatga reja", "at": 60, "size": 34, "color": "#f2c230"}]},
   id="plan_map", tin="fade", hud={"label": "SSSR · 1937", "right": "REJA"}, sfx=[W(136.9, "whoosh"), W(138.3, "whoosh_down")]),
 S(140.96, "statement", {"text": "Shuncha odam hibsga olinishi, shunchasi otilishi kerak.", "img": "30_viloyatlar_rejasi", "serif": False, "size": 92,
                         "kicker": "Reja", "sync": [141.0, 143.6]}, id="quota", tin="cut", sfx=[W(141.0, "type")]),
 S(144.62, "icon", {"img": "31_reja_asosida_otish", "kicker": "To‘g‘ri eshitdingiz", "title": ["Otish ham", "reja asosida"], "move": "pushIn", "layout": "right"},
   id="shoot_plan", tin="zoom", sfx=[W(146.6, "impact")]),
 S(149.16, "map", {
    "cams": [{"f": 0, "lon": 66, "lat": 43.5, "scale": 1500}, {"f": 130, "lon": 65, "lat": 42, "scale": 1900}],
    "highlight": [{"names": CA, "at": 4}],
    "labels": [{"lon": 67.5, "lat": 48.2, "text": "Qozog‘iston", "at": 10}, {"lon": 63.8, "lat": 41.6, "text": "O‘zbekiston", "at": 13},
               {"lon": 59.0, "lat": 39.2, "text": "Turkmaniston", "at": 16}, {"lon": 74.6, "lat": 41.6, "text": "Qirg‘iziston", "at": 19},
               {"lon": 71.0, "lat": 38.7, "text": "Tojikiston", "at": 22}],
    "markers": [{"lon": TASH[0], "lat": TASH[1], "label": "Toshkent", "at": 30}]},
   id="ca_map", tin="blur", hud={"label": "O‘RTA OSIYO", "right": "1937-YIL 10-AVGUST"}, sfx=[W(149.1, "whoosh")]),
 S(153.48, "timeline", {"kicker": "Operatsiya", "img": "32_orta_osiyo_xaritasi",
                        "items": [{"year": "10.08.1937", "label": "Operatsiya boshlandi", "at": 6},
                                  {"year": "1.01.1938", "label": "Bir necha oy ichida", "at": "@159.0"}]},
   id="op_timeline", tin="slideUp", sfx=[W(153.4, "whoosh"), W(159.0, "tick")]),
 S(160.56, "counter", {"value": 10700, "kicker": "O‘zbekistonda", "label": "kishi hibsga olindi",
                       "sub": "1937-yil 10-avgust — 1938-yil 1-yanvar", "img": "33_ozbekiston_hibslar", "at": 4},
   id="c10700", tin="flash", chapter={"num": "III", "text": "Raqamlar"}, sfx=[W(160.56, "impact")]),
 S(164.18, "icon", {"img": "34_sobiq_quloq", "kicker": "Yarmidan ko‘pi", "title": ["«Sobiq", "quloq»"], "body": "deb ayblandi", "move": "pushIn", "layout": "left"},
   id="kulak", tin="wipeL", sfx=[W(164.1, "stamp")]),
 S(168.14, "counter", {"value": 7000, "prefix": "~", "kicker": "Rasmiy ma’lumotlar · 1937–1938", "label": "yurtdoshimiz otib tashlangan",
                       "sub": "Faqat ikki yil ichida, O‘zbekistonda", "img": "35_yetti_ming_qurbon", "at": "@174.9"},
   id="c7000", tin="slideUp", sfx=[W(174.9, "impact")]),
 S(178.96, "counter", {"value": 100000, "kicker": "1937 — 1953", "label": "kishi qatag‘on qilingan",
                       "sub": "Ulardan 13 000 kishi otilgan", "img": "36_yuz_ming_qatagon", "at": "@181.0", "color": "#f3f1ea"},
   id="c100000", tin="zoom", sfx=[W(182.3, "impact")]),
 S(186.74, "list", {"kicker": "Ular kimlar edi?", "img": "37_ziyolilar_va_dehqonlar",
                    "items": [{"text": "Mullalar", "at": "@188.9"}, {"text": "O‘qituvchilar", "at": "@191.0"},
                              {"text": "Shoirlar", "at": "@191.9"}, {"text": "Kolxoz raislari", "at": "@192.8"},
                              {"text": "Partiya xodimlari", "at": "@193.9"}, {"text": "Dehqonlar va hunarmandlar", "at": "@195.0"}]},
   id="victims", tin="wipeUp", sfx=[W(186.7, "whoosh")]),
 S(197.52, "statement", {"text": "Ba’zilari Stalinni tanqid qilgan edi. Lekin ko‘pchiligi hech qanday ayb qilmagan edi.", "size": 72,
                         "sync": [197.6, 202.6]}, id="innocent", tin="blur"),
 S(202.98, "icon", {"img": "38_chaqimchilik_royxat", "kicker": "Chaqimchilik", "title": ["Kimdir", "yozib bergan"],
                    "body": "yoki ularning nomi ro‘yxatda chiqib qolgan edi, xolos.", "move": "panR", "layout": "right"},
   id="denounce", tin="slideL", sfx=[W(202.9, "type")]),
 # ---- IV: October 1938 ---------------------------------------------------------
 S(208.68, "statement", {"text": "Endi eng og‘ir qismga keldik.", "serif": False, "size": 120, "center": True, "sync": [208.7, 211.1]},
   id="hardest", tin="blur", sfx=[W(208.6, "whoosh_down")]),
 S(211.82, "icon", {"img": "39_harbiy_kollegiya", "kicker": "1938-yil oktabr · Toshkent", "title": ["SSSR Oliy sudi", "Harbiy kollegiyasi"],
                    "titleSize": 74, "move": "pushIn", "layout": "left"}, id="court", tin="flash",
   chapter={"num": "IV", "text": "1938-yil oktabr"}, sfx=[W(211.82, "impact")]),
 S(217.62, "statement", {"text": "Bir necha kun ichida yuzlab odamlarni otishga hukm qildi.", "serif": False, "size": 96,
                         "sync": [217.7, 221.5]}, id="hundreds", tin="cut", sfx=[W(219.0, "stamp"), W(220.4, "stamp")]),
 S(222.18, "icon", {"img": "40_bir_necha_daqiqalik_sud", "kicker": "Hukm darhol ijro etilardi", "title": ["Sud bir necha", "daqiqa davom", "etardi"],
                    "move": "pushIn", "layout": "right"}, id="minutes", tin="slideUp",
   sfx=[W(224.4 + i, "tick") for i in range(4)]),
 S(228.08, "date", {"text": "4–5 OKTABR", "size": 230, "kicker": "1938-yil", "sub": "kechasi", "img": "44_uch_buyuk_adib"},
   id="oct45", tin="flash", sfx=[W(228.08, "impact")]),
 S(234.40, "panels", {"kicker": "O‘zbek adabiyotining eng buyuk vakillari",
                      "items": [{"img": "41_abdulla_qodiriy", "name": "Abdulla Qodiriy", "role": "«O‘tkan kunlar» muallifi", "at": "@234.6"},
                                {"img": "42_cholpon", "name": "Cho‘lpon", "role": "Shoir", "at": "@238.0"},
                                {"img": "43_abdurauf_fitrat", "name": "Abdurauf Fitrat", "role": "Olim", "at": "@239.0"}]},
   id="writers", tin="fade", sfx=[W(234.5, "whoosh"), W(238.0, "whoosh"), W(239.0, "whoosh"), W(240.6, "impact")]),
 S(241.86, "statement", {"text": "Ularni qayerda otishgan?", "serif": False, "size": 130, "center": True, "sync": [241.9, 243.3]}, id="where", tin="blur"),
 S(244.40, "map", {
    "cams": [{"f": 0, "lon": 66, "lat": 41.5, "scale": 3000}, {"f": 70, "lon": 69.29, "lat": 41.34, "scale": 26000}],
    "highlight": [{"names": ["Uzbekistan"], "at": 0}],
    "regions": {"at": 0},
    "markers": [{"lon": TOWER[0], "lat": TOWER[1], "label": "Shahidlar xotirasi", "sub": "Teleminora yonida · Bo‘zsuv bo‘yi", "at": 66, "big": True}]},
   id="site_map", tin="iris", hud={"label": "TOSHKENT", "right": "41.35° N · 69.29° E"}, sfx=[W(244.3, "whoosh"), W(246.6, "impact")]),
 S(249.38, "icon", {"img": "45_shahidlar_xotirasi_joyi", "kicker": "Prezident matbuot xizmati tasdiqlagan", "title": ["Qatl joyi —", "bugungi xiyobon"],
                    "move": "pushIn", "layout": "left", "titleSize": 84}, id="confirmed", tin="slideL", sfx=[W(249.3, "whoosh")]),
 S(257.04, "icon", {"img": "47_otkan_kunlar_kozyosh", "kicker": "O‘ylab ko‘ring", "title": ["«O‘tkan", "kunlar»"], "body": "Uni o‘qib yig‘lagan bo‘lsangiz…",
                    "move": "drift", "layout": "right"}, id="novel", tin="blur", sfx=[W(257.0, "shimmer")]),
 S(262.22, "spot", {"img": "46_nomsiz_qabr", "caption": "Nomsiz qabr"}, id="unmarked", tin="iris"),
 # ---- V: families -------------------------------------------------------------
 S(266.44, "icon", {"img": "48_oilaga_tamga", "kicker": "Oilalar-chi?", "title": ["Ular ham", "jazolandi"], "move": "pushIn", "layout": "left"},
   id="families_punished", tin="wipeL", chapter={"num": "V", "text": "Oilalar"}, sfx=[W(266.4, "whoosh"), W(268.8, "stamp")]),
 S(269.92, "statement", {"text": "«Xalq dushmanining xotini» va «xalq dushmanining farzandi» degan tamg‘a bilan yashashga majbur bo‘ldi.",
                         "size": 64, "img": "29_xalq_dushmani_tamgasi", "sync": [270.0, 275.2]}, id="stigma", tin="fade"),
 S(275.30, "icon", {"img": "49_ishdan_va_oqishdan_haydalish", "kicker": "Ko‘plari", "title": ["Ishdan haydaldi", "O‘qishga olinmadi"], "titleSize": 80,
                    "move": "pushIn", "layout": "right"}, id="expelled", tin="slideUp", sfx=[W(275.2, "whoosh")]),
 S(278.12, "icon", {"img": "50_kochib_ketish_va_familiya", "kicker": "Ba’zi oilalar", "title": ["Boshqa joyga", "ko‘chib ketdi"],
                    "body": "Ba’zilari familiyasini o‘zgartirdi.", "move": "panR", "layout": "left"}, id="moved", tin="wipeR", sfx=[W(278.0, "whoosh")]),
 S(282.56, "icon", {"img": "51_qorquv_avloddan_avlodga", "kicker": "Mana shuning uchun", "title": ["Qo‘rquv", "avloddan", "avlodga"], "move": "pushIn", "layout": "right"},
   id="fear_gen", tin="blur"),
 S(290.06, "statement", {"text": "«Ko‘p gapirma.» «Siyosatga aralashma.» «Tilingni tiy.»", "img": "52_tilingni_tiy", "kicker": "O‘sha yillardan qolgan gaplar",
                         "size": 84, "wordAt": ["@290.1", "@290.5", "@291.3", "@291.7", "@292.4", "@292.8"]}, id="silence", tin="zoom"),
 # ---- VI: memory --------------------------------------------------------------
 S(295.16, "statement", {"text": "Endi videoning boshida va’da qilgan narsaga keldik.", "serif": False, "size": 92, "center": True, "sync": [295.2, 298.0]},
   id="promise", tin="blur", sfx=[W(295.1, "whoosh_down")]),
 S(298.46, "icon", {"img": "53_mustaqillik_tarix_ochilishi", "kicker": "Mustaqillikdan keyin", "title": ["Tarix", "ochila", "boshladi"], "move": "rise", "layout": "left"},
   id="independence", tin="iris", chapter={"num": "VI", "text": "Xotira"}, sfx=[W(298.4, "shimmer")]),
 S(302.30, "icon", {"img": "54_shahidlar_xotirasi_majmuasi", "kicker": "2000-yil", "title": ["«Shahidlar xotirasi»", "yodgorlik majmuasi"], "titleSize": 72,
                    "body": "Qabrlar topilgan joyda ochildi", "move": "pushIn", "layout": "right"}, id="memorial", tin="slideL", sfx=[W(302.2, "whoosh")]),
 S(306.22, "icon", {"img": "55_qatagon_qurbonlari_muzeyi", "kicker": "2002-yil", "title": ["Qatag‘on qurbonlari", "xotirasi muzeyi"], "titleSize": 72,
                    "move": "pushIn", "layout": "left"}, id="museum", tin="wipeL", sfx=[W(306.1, "whoosh")]),
 S(311.20, "date", {"text": "31 AVGUST", "size": 240, "kicker": "Har yili", "sub": "Qatag‘on qurbonlarini yod etish kuni", "img": "56_31_avgust_xotira"},
   id="aug31", tin="flash", sfx=[W(311.2, "impact")]),
 S(316.50, "icon", {"img": "57_arxiv_va_oqlash", "kicker": "Bugungi kunda", "title": ["Nomlar", "tiklanmoqda"],
                    "body": "Olimlar arxivlardan nomlarni tiklab, oqlash ishlarini davom ettirmoqda.", "move": "pushIn", "layout": "right"},
   id="rehab", tin="slideUp", sfx=[W(316.4, "whoosh")]),
 S(322.82, "icon", {"img": "58_xotira_lavhasi", "kicker": "Qurbonlar yashagan uylarga", "title": ["Xotira", "lavhalari"], "move": "drift", "layout": "left"},
   id="plaques", tin="wipeR"),
 S(327.00, "icon", {"img": "59_boboni_izlash", "kicker": "Agar oilangizda", "title": ["Qaytib kelmagan", "bobo bo‘lsa"],
                    "body": "Uning taqdiri haqida ma’lumot topish mumkin.", "titleSize": 84, "move": "pushIn", "layout": "right"},
   id="search_grandpa", tin="zoom", sfx=[W(326.9, "whoosh")]),
 S(336.00, "split", {"kicker": "Murojaat qiling", "a": {"img": "55_qatagon_qurbonlari_muzeyi", "label": "Qatag‘on qurbonlari xotirasi muzeyi"},
                     "b": {"img": "57_arxiv_va_oqlash", "label": "Arxivlar", "at": "@338.0"}}, id="where_to", tin="wipeUp",
   sfx=[W(335.9, "whoosh"), W(338.0, "whoosh_down")]),
 S(339.84, "statement", {"text": "Ko‘p oilalar shu yo‘l bilan bobolari qachon, nima uchun hukm qilingani va keyinchalik oqlanganini bilib oldi.",
                         "size": 66, "img": "16_arxiv_qidirish", "sync": [339.9, 346.1]}, id="found", tin="blur"),
 S(346.24, "icon", {"img": "60_toxtang_va_eslang", "kicker": "Keyingi safar", "title": ["Bir lahza", "to‘xtang"], "move": "pushIn", "layout": "right"},
   id="pause", tin="fade", sfx=[W(346.2, "shimmer")]),
 S(354.04, "statement", {"text": "Oyog‘ingiz ostidagi yer hech qachon uyiga qaytmagan minglab otalarning so‘nggi manzili bo‘lgan.",
                         "size": 70, "img": "10_kop_qabrlar", "sync": [354.1, 360.2]}, id="ground", tin="blur"),
 # ---- outro / CTA -------------------------------------------------------------
 S(360.84, "statement", {"text": "Oilangizda 1930-yillarda olib ketilgan bobolar bormi?", "kicker": "Izohlarda yozing", "size": 80,
                         "sync": [362.2, 366.3]}, id="comment", tin="slideUp", sfx=[W(360.8, "whoosh")]),
 S(366.48, "icon", {"img": "21_qora_mashina_darvoza", "kicker": "Bobo-buvingizdan eshitgandirsiz", "title": ["Qora mashina", "haqidagi", "hikoyalar"],
                    "move": "panL", "layout": "left"}, id="stories", tin="wipeL"),
 S(374.20, "statement", {"text": "Bu xotiralarni yozib qoldiring — har birini o‘qiymiz.", "serif": False, "size": 96, "center": True, "sync": [374.2, 377.5]},
   id="write", tin="blur", sfx=[W(374.1, "type")]),
 S(378.30, "cta", {"img": "53_mustaqillik_tarix_ochilishi", "bellAt": "@385.6"}, id="cta", tin="zoom", sfx=[W(378.2, "whoosh"), W(380.3, "tick"), W(385.6, "shimmer")]),
 S(388.30, "icon", {"img": "15_shivirlab_gapirish", "kicker": "Undan so‘rang", "title": ["Eng keksa", "odamga", "ko‘rsating"], "move": "pullOut", "layout": "right"},
   id="outro", tin="fade", sfx=[W(392.6, "shimmer")]),
]

def conv(v, start):
    if isinstance(v, str) and v.startswith("@"):
        return round((float(v[1:]) - start) * FPS)
    if isinstance(v, dict):
        return {k: conv(x, start) for k, x in v.items()}
    if isinstance(v, list):
        return [conv(x, start) for x in v]
    return v

for sc in scenes:
    st = sc["start"]
    p = sc["props"]
    if "sync" in p:  # spread word reveals across the spoken span
        a, b = p.pop("sync")
        words = p["text"].split(" ")
        n = len(words)
        p["wordAt"] = [round((a - st + (b - a) * i / max(1, n)) * FPS) for i in range(n)]
    sc["props"] = conv(p, st)

assert all(scenes[i]["start"] < scenes[i + 1]["start"] for i in range(len(scenes) - 1))
used = sorted({sc["props"].get("img") for sc in scenes if sc["props"].get("img")} |
              {x["img"] for sc in scenes for x in sc["props"].get("items", []) if isinstance(x, dict) and "img" in x} |
              {sc["props"][k]["img"] for sc in scenes for k in ("a", "b") if k in sc["props"]})
tl = {"title": "Shahidlar xotirasi (1937–1938)", "fps": FPS, "width": 1920, "height": 1080, "duration": DUR,
      "audio": "narration (original, untouched) + ambient music + sfx", "subtitles": False, "scenes": scenes}
os.makedirs(OUT, exist_ok=True)
json.dump(tl, open(os.path.join(OUT, "scene_timeline.json"), "w"), ensure_ascii=False, indent=1)
json.dump([{"s": s, "e": e, "t": t} for s, e, t in SUBS], open(os.path.join(OUT, "subtitles.json"), "w"), ensure_ascii=False, indent=1)
print(len(scenes), "scenes;", len(used), "unique images used")
allimgs = sorted(f[:-4] for f in os.listdir(sys.argv[2]) if f.endswith(".png"))
print("unused:", [i for i in allimgs if i not in used])
