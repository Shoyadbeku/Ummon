"""
Storyboard for "Yulduz Usmonova — 10 fakt" documentary.
Every scene is tied to an audio timestamp. Clip scenes reference a verified YouTube source
(downloaded through snapyt.app) and a short segment of it.

Run:  python3 scripts/storyboard.py [--cut]
  writes src/data/timeline.json, ../Storyboard.csv, ../YouTube_Footage_Sources.csv,
  ../Authentic_Media_Sources.csv, ../YouTube_Description_Sources.txt
  --cut  extracts each clip segment (muted, 1920x1080, 30fps) into public/media/
"""
import csv, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.dirname(PROJ)
DL = os.environ.get("DL_DIR", "/tmp/yulduz_work/dl")
CUES = os.environ.get("CUES", "/tmp/yulduz_work/work/cues.json")
AUDIO_END = 581.35
CREDITS_END = 596.0

# ---------------------------------------------------------------- sources
# crop: ffmpeg crop expression applied before fitting (removes baked pillarbox / burned-in foreign subtitles)
S = {
 "j2MkkxTmid4": dict(ch="Вячеслав Степанов", title="1963 Margilan. Silk weaving mill, Uzbekistan", label="Arxiv: Net-Film / YouTube", date="1963", who="Marg‘ilon ipak kombinati (to‘quv sexi)", crop="960:720:160:0", fit="contain", auth="Sovet kinoxronikasi, net-film.ru suv belgisi; sarlavha va kadrdagi to‘quv sexi Marg‘ilonga tegishli"),
 "Kka8a_TI_8E": dict(ch="Вячеслав Степанов", title="1954. Margilan. Silk factory. Fergana region. Uzbekistan", label="Arxiv: Net-Film / YouTube", date="1954", who="Marg‘ilon davlat ipak kombinati", crop="960:720:160:0", fit="contain", auth="Kadrda «Маргиланский государственный шелковый комбинат» yozuvi bor"),
 "o6X0VU1eo7c": dict(ch="Yulduz Kemasi", title="Yulduz Usmonovani ilk sahnadagi chiqishlari 1980 yillar.", label="Arxiv: Yulduz Kemasi / YouTube", date="1980-yillar", who="Yosh Yulduz Usmonova", auth="Muxlislar arxivi; yosh Yulduz Usmonova yuzi keyingi tasdiqlangan kadrlar bilan mos"),
 "7WG0Fkn77wg": dict(ch="Murodjon Samarxo’jayev", title="Yulduz Usmonova—Yor Yor (1990)", label="Arxiv: Murodjon Samarxo’jayev / YouTube", date="1990", who="Yulduz Usmonova", crop="960:720:159:0", fit="contain", auth="TV arxiv yozuvi; kadrda «Юлдуз Усмонова» yozuvi bor"),
 "sfhYjqu3NM8": dict(ch="ZOHID MAMASOLIYEV", title="Yulduz Usmonova Ko'nglim guli 1992 yil", label="Arxiv: Zohid Mamasoliyev / YouTube", date="1992", who="Yulduz Usmonova", fit="contain", auth="Jonli ijro arxivi"),
 "I5biIB7rHaA": dict(ch="Murodjon Samarxo’jayev", title="Yulduz Usmonova—To’kilma jonim (1991)", label="Albom muqovasi: «To‘kilma jonim» / YouTube", date="1991", who="Yulduz Usmonova (albom muqovasi)", crop="ih*1.0:ih:iw-ih:0", fit="contain", auth="Albom muqovasidagi rasm"),
 "vWo-B2DX5o4": dict(ch="Murodjon Samarxo’jayev", title="Yulduz Usmonova—Uyqudagi qiz (1993)", label="Albom muqovasi: «Uyqudagi qiz» / YouTube", date="1993", who="Yulduz Usmonova (muqova)", crop="ih*0.75:ih:iw-ih*0.75:0", fit="contain", auth="Muqova rasmi"),
 "VxmF7Mu_jAc": dict(ch="Uzbekistan Marg'ilon", title="Margilon ( Маргилан )", label="Marg‘ilon · YouTube: Uzbekistan Marg'ilon", who="Marg‘ilon shahri", auth="Shahar ko‘chalari, sarlavha va kanal Marg‘ilonga tegishli"),
 "IXMeCyezwEY": dict(ch="AKKOS MEDIA", title="Marg'ilon 4K: Shaharning yangi qiyofasi!", label="Marg‘ilon · YouTube: AKKOS MEDIA", who="Marg‘ilon shahri (bugun)", auth="Videoning o‘zida «Marg'ilon City» yozuvi"),
 "ltEXw63IuK4": dict(ch="Mr.Dilshod Malikov", title="Yulduz Usmonova ustozi Gavhar Rahimova haqida nmalar didi", label="Arxiv: Niderlandiya TV hujjatli filmi · YouTube: Mr.Dilshod Malikov", date="1990-yillar", who="Yulduz Usmonova va Gavhar Rahimova", crop="iw:ih*0.78:0:0", auth="Gollandcha subtitrli TV hujjatli film: Rahimova nomi, Marg‘ilon va konservatoriya tilga olinadi"),
 "n-khVepfSdE": dict(ch="Абдужаббор Вахобов", title="СССР Халк артисти Саодат Кобулова 1959 йил", label="Arxiv film (1959) · YouTube: Абдужаббор Вахобов", date="1959", who="Saodat Qobulova", crop="iw:ih*0.86:0:0", auth="Kadrda «SAODAT QOBULOVA» yozuvi"),
 "cajRNa-LJ6o": dict(ch="Par si, par la", title="Tamara Khanum filmée après sa participation au « London Folk Dance Festival » en 1935", label="Arxiv (1935) · YouTube: Par si, par la", date="1935", who="Tamaraxonim", fit="contain", auth="1935-yilgi kinoxronika"),
 "KSkCuG7-vbs": dict(ch="State conservatory of Uzbekistan", title="O'zbekiston davlat konservatoriyasi haqida", label="O‘zbekiston davlat konservatoriyasi (rasmiy) / YouTube", who="Konservatoriya binosi", auth="Rasmiy kanal"),
 "QkzAwQzMrVg": dict(ch="Muhammad Yusuf", title="Muhammad Yusuf | Noyob kadrlar | Toshpo‘lat Matkarimov konsertida...", label="Muhammad Yusuf (rasmiy kanal) / YouTube", date="arxiv", who="Shoir Muhammad Yusuf", fit="contain", auth="Shoir nomidagi fond kanali, noyob kadrlar"),
 "YFcPmuSKANI": dict(ch="Yulduz Usmanova", title="Юлдуз Усмонова - Азия даусы (1991) | Yulduz Usmonova - Voice of Asia (1991)", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="«Osiyo ovozi»", who="Yulduz Usmonova, «Osiyo ovozi» festivali", fit="contain", auth="Rasmiy kanal; festival logotipi va sahna"),
 "oWh13PqMQA8": dict(ch="Tv and radio cis", title="Для тех кто помнит \"Азия дауысы\"", label="«Азия дауысы» festivali logotipi · YouTube", who="«Osiyo ovozi» festivali", fit="contain", auth="Festivalning TV zastavkasi"),
 "1_xLfe4Cbik": dict(ch="TarasikhaT", title="Yulduz Usmonova-Qizil olma jonli ijro(Aziya Dousi 1991)", label="Arxiv: «Osiyo ovozi» · YouTube: TarasikhaT", date="«Qizil olma»", who="Yulduz Usmonova", fit="contain", auth="Jonli ijro, festival sahnasi"),
 "mPBOG0D4lEo": dict(ch="Michel Holla", title="Yulduz Usmanova - Live Mundial Festival Tilburg 1995", label="Mundial Festival, Tilburg · YouTube: Michel Holla", date="1995", who="Yulduz Usmonova, Niderlandiya", fit="contain", auth="Kadrda «Yulduz Usmanova Mundial Festival Tilburg 1995» yozuvi"),
 "K8X8TdHaMIM": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova Intervyu", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="1990-yillar", who="Yulduz Usmonova", fit="contain", auth="Rasmiy kanaldagi xalqaro hujjatli lavha"),
 "txEzgXt-kP0": dict(ch="Amerika Ovozi", title="Юлдуз Усмонова б-н суҳбат (тўлиқ) - Yulduz Usmonova @AmerikaOvozi", label="Amerika Ovozi / YouTube", date="Nyu-York", who="Yulduz Usmonova", auth="Rasmiy VOA kanali, titrda «Yulduz Usmonova»"),
 "NOQMBl5qxoM": dict(ch="Old School_video", title="Yulduz Usmonova - Hech Kimga Bermaymiz Seni O'zbekiston (1998)", label="Arxiv: Old School_video / YouTube", date="1998", who="Yulduz Usmonova", fit="contain", auth="Kadrda «Юлдуз Усмонова — Ҳеч кимга бермаймиз сени Ўзбекистон» titri"),
 "YUDlWMCNUgQ": dict(ch="Mirazim Khaydarov", title="Yulduz Usmonova - O'zingdan qo'ymasin xalqim (Navro'z 1999)", label="Arxiv: Navro‘z 1999 · YouTube: Mirazim Khaydarov", date="1999", who="Yulduz Usmonova", fit="contain", auth="Navro‘z bayrami tele-yozuvi"),
 "SIy7NXWVs9c": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova - Ey yor (Official video)", label="Yulduz Usmanova (rasmiy kanal) / YouTube", who="Yulduz Usmonova", auth="Rasmiy klip"),
 "SRWVxNfViHc": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova - Bebaho (Premyera) 2021", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="2021", who="Yulduz Usmonova", auth="Rasmiy klip"),
 "PP2sy7bc5qo": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova - Onamga aytmang (official video)", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="2025", who="Yulduz Usmonova", auth="Rasmiy klip"),
 "pFD5OYYDGFs": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova - Ey aziz inson (2017)", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="«Ey aziz inson», 2017", who="Yulduz Usmonova", auth="Rasmiy kanal; kadrda «Ey aziz inson» yozuvi"),
 "2OOWlugU_G8": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova - Ertaga (Ey aziz inson 2017)", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="«Ey aziz inson», 2017", who="Yulduz Usmonova konserti", auth="Rasmiy kanal"),
 "GseuRsuExYE": dict(ch="Yulduz Usmanova", title="Yulduz Usmonova - Yo Mansur, Giriftor (Albom taqdimoti 2015)", label="Yulduz Usmanova (rasmiy kanal) / YouTube", date="2015", who="Yulduz Usmonova", fit="contain", auth="Rasmiy kanal"),
 "gngZW2ljwEY": dict(ch="Yenikapı Müzik", title="Yıldız Usmonova & Serdar Ortaç - Diyemem (Official Video)", label="Yenikapı Müzik / YouTube", who="Yulduz Usmonova va Serdar Ortaç", fit="contain", auth="Rasmiy leybl klipi"),
 "tI6H-P5aKV0": dict(ch="ŞAFAK KARAMAN MÜZİK", title="Görmesem Olmaz-Yıldız Usmonova feat.Fatih Erkoç (Official Video)", label="Şafak Karaman Müzik / YouTube", who="Yulduz Usmonova va Fatih Erkoç", auth="Rasmiy leybl klipi"),
 "uWWS_Tp-94w": dict(ch="Yenikapı Müzik", title="Yıldız Usmanova - Bir Şans Ver (Official Video)", label="Albom: «Bir Şans Ver» · Yenikapı Müzik / YouTube", who="«Bir Şans Ver» albomi", auth="Leybl videosi, albom treklar ro‘yxati"),
 "wNO2BbfWFoA": dict(ch="D_O_R", title="Yildiz Usmanova - Inadim", label="«İnadım» · YouTube: D_O_R", who="Yulduz Usmonova (rasm)", fit="contain", auth="Qo‘shiq videosidagi rasm"),
 "AfwGgCq-0zI": dict(ch="intervyuTV", title="Men o‘ynash emasman! Yulduz Usmonovani eri, prodyuseri Mansur Agaliyev bilan eksklyuziv intervyu", label="intervyuTV / YouTube", who="Mansur Ag‘aliyev", auth="Intervyu sarlavhasi; suhbatdosh — Mansur Ag‘aliyev"),
 "tBCntA3c2SU": dict(ch="Halim Drummer", title="YULDUZ USMONOVA VA HALIM DRUMMER TO'YLARDAGI SUPER IJRO", label="To‘yda jonli ijro · YouTube: Halim Drummer", who="Yulduz Usmonova", auth="To‘ydagi jonli ijro yozuvi"),
 "URwEDT4H1FQ": dict(ch="KHUSHBAKHT MEDIA", title="Yulduz Usmonovа Wedding Isfara 2024", label="To‘y, Isfara 2024 · YouTube: KHUSHBAKHT MEDIA", date="2024", who="Yulduz Usmonova", auth="To‘ydagi jonli ijro"),
 "xJkcpm9egeU": dict(ch="Yulduz Usmanova", title="Yulduz Usmanova - Temir erkak (film trayler)", label="«Temir erkak» (1991) · Yulduz Usmanova (rasmiy kanal) / YouTube", date="1991", who="Yulduz Usmonova, «Temir erkak» filmi", fit="contain", auth="Rasmiy kanaldagi film lavhalari"),
 "b6bEd-Rs7-4": dict(ch="Abbosjon Kamol", title="O‘zbekiston xalq artisti Yulduz Usmonova Tojikiston xalq hofizi faxriy unvoni bilan taqdirlandi", label="YouTube: Abbosjon Kamol", date="2024", who="Yulduz Usmonova", auth="Taqdirlash haqidagi reportaj, ko‘krakda medal"),
 "Aggtih5EdSI": dict(ch="Yulduz Usmonova fan club", title="'Hamdo'stlik Yulduzlari' ordeni bilan taqdirlandi", label="«Звезды Содружества» · YouTube: Yulduz Usmonova fan club", who="Yulduz Usmonova", auth="Kadrda «Звезды Содружества» yozuvi"),
 "7n3aqDD4-0U": dict(ch="Nilufar Usmonova", title="Nilufar Usmonova va Yulduz Usmanova - Qirolichaman (Sevimli TV)", label="Nilufar Usmonova (rasmiy kanal) / YouTube", who="Yulduz va Nilufar Usmonova", auth="Nilufar Usmonovaning rasmiy kanali"),
}

# ---------------------------------------------------------------- scenes
# (start, end, kind, payload) ; kind: clip | photo-clip(still from video) | title | stat | map | quote | split | timeline | credits
sc = []
def clip(a, b, vid, frm, move="in", note="", lower=None, fit=None, bw=False):
    sc.append(dict(start=a, end=b, type="clip", vid=vid, frm=frm, move=move, note=note, fit=fit, bw=bw))
    if lower: LOW.append(dict(start=a + 0.3, end=min(b, a + 4.5), name=lower[0], role=lower[1]))
def g(a, b, **kw): sc.append(dict(start=a, end=b, **kw))
LOW = []
CH = []
def chapter(a, b, n, t): CH.append(dict(start=a, end=b, n=n, title=t))

# HOOK
clip(0.0, 3.7, "pFD5OYYDGFs", 61, "in", "Katta sahna — «O‘zbekiston sahnasi»")
clip(3.7, 7.5, "2OOWlugU_G8", 148, "out", "To‘la zal — «eng ko‘p sevilgan»")
clip(7.5, 10.0, "pFD5OYYDGFs", 198, "in", "Yaqin plan — savol")
g(10.0, 13.1, type="title", kicker="O‘ZBEK ESTRADASI PRIMADONNASI", title="Yulduz Usmonova", sub="Ko‘pchilik bilmaydigan 10 ta fakt", bgvid="pFD5OYYDGFs", bgfrm=290, note="Ism tilga olinganda sarlavha")
clip(13.1, 15.1, "7WG0Fkn77wg", 60, "in", "«Butun bir davr» — 1990")
clip(15.1, 17.1, "mPBOG0D4lEo", 70, "in", "1995")
clip(17.1, 18.6, "PP2sy7bc5qo", 22, "in", "Bugun")
clip(18.6, 20.6, "NOQMBl5qxoM", 30, "in", "Televizor")
clip(20.6, 22.6, "2OOWlugU_G8", 60, "in", "Katta sahnalar")
clip(22.6, 26.3, "SRWVxNfViHc", 21, "right", "Qo‘shiqlari har xonadonda")
clip(26.3, 30.6, "ltEXw63IuK4", 0.5, "in", "Sahna ortidagi hayot — arxiv suhbat")
clip(30.6, 35.1, "K8X8TdHaMIM", 264, "in", "Kam ma’lum arxiv")
clip(35.1, 40.8, "SIy7NXWVs9c", 87, "in", "Sahnada")
clip(40.8, 45.5, "YFcPmuSKANI", 343, "in", "«Eng yorqin yulduz»")
clip(45.5, 49.0, "1_xLfe4Cbik", 34, "in", "Hayot yo‘li")
clip(49.0, 52.6, "vWo-B2DX5o4", 5, "in", "Boshladik", fit="contain")

# 1-FAKT
chapter(52.6, 138.5, "1-FAKT", "Bolaligi")
g(52.6, 57.1, type="title", kicker="1-FAKT", title="Bolaligi va kutilmagan laqab", bgvid="VxmF7Mu_jAc", bgfrm=48)
clip(57.1, 62.0, "VxmF7Mu_jAc", 50, "right", "Marg‘ilon ko‘chalari")
clip(62.0, 66.1, "VxmF7Mu_jAc", 82, "left", "Marg‘ilon")
g(66.1, 72.1, type="map", caption="MARG‘ILON · 1963-YIL 12-DEKABR", pins=[dict(name="Marg‘ilon", lon=71.72, lat=40.47, main=True), dict(name="Toshkent", lon=69.24, lat=41.31)], note="Tug‘ilgan joy xaritada")
g(72.1, 79.2, type="stat", value=8, suffix="farzand", label="Oltinchi farzand bo‘lib dunyoga kelgan", sub="O‘raymaxon Usmonov va Rahimaxon Akbarova oilasi", bgvid="VxmF7Mu_jAc", bgfrm=115)
g(79.2, 82.9, type="stat", value=52, suffix="yil", label="Otasi — Marg‘ilon ipak kombinatida", bgvid="Kka8a_TI_8E", bgfrm=18, source="Kka8a_TI_8E")
g(82.9, 86.1, type="stat", value=41, suffix="yil", label="Onasi — oddiy ishchi bo‘lib", bgvid="j2MkkxTmid4", bgfrm=8, source="j2MkkxTmid4")
clip(86.1, 90.2, "Kka8a_TI_8E", 0.2, "in", "Kombinat yozuvi — zavod ishchisi")
clip(90.2, 93.9, "j2MkkxTmid4", 0.5, "out", "Kombinat sexi")
g(93.9, 101.7, type="quote", text="«Boyning qizi»", who="Kichkina Yulduzning mahalladagi laqabi", bgvid="I5biIB7rHaA", bgfrm=5)
g(101.7, 107.2, type="title", kicker="OTASI", title="Halol mehnat va mohir yog‘och ustasi", bgvid="Kka8a_TI_8E", bgfrm=26, source="Kka8a_TI_8E")
clip(107.2, 114.2, "IXMeCyezwEY", 27, "in", "Marg‘ilon hunarmandlar maskani (bugun)")
clip(114.2, 118.0, "VxmF7Mu_jAc", 140, "right", "Marg‘ilon")
g(118.0, 123.5, type="quote", text="Puli yetmagan xaridorga — deyarli tekinga", who="Otasi haqida", bgvid="VxmF7Mu_jAc", bgfrm=150)
clip(123.5, 127.6, "ltEXw63IuK4", 0.5, "in", "Yulduz o‘zi haqida (arxiv)", lower=("Yulduz Usmonova", "1990-yillar, arxiv suhbat"))
g(127.6, 132.0, type="stat", value=8, suffix="bola", label="Ularni tarbiyalagan qat’iyatli ona", bgvid="o6X0VU1eo7c", bgfrm=40, source="o6X0VU1eo7c")
clip(132.0, 138.5, "o6X0VU1eo7c", 42, "in", "Yosh Yulduz — mehnat qadri")

# 2-FAKT
chapter(138.5, 197.8, "2-FAKT", "Taqdirli uchrashuv")
g(138.5, 142.7, type="title", kicker="2-FAKT", title="Taqdirni o‘zgartirgan uchrashuv", bgvid="o6X0VU1eo7c", bgfrm=100, source="o6X0VU1eo7c")
clip(142.7, 150.4, "o6X0VU1eo7c", 20, "in", "«Birgina sahna»")
clip(150.4, 156.5, "VxmF7Mu_jAc", 7, "in", "Marg‘ilon")
clip(156.5, 160.6, "o6X0VU1eo7c", 160, "in", "Yosh Yulduz kuylamoqda")
clip(160.6, 165.4, "cajRNa-LJ6o", 9, "in", "Tamaraxonim — mashhur raqqosa", lower=("Tamaraxonim", "Mashhur raqqosa · 1935-yil arxivi"))
clip(165.4, 169.2, "ltEXw63IuK4", 30.5, "in", "Gavhar Rahimova", lower=("Gavhar Rahimova", "Yulduz Usmonovaning ilk ustozi"))
clip(169.2, 173.7, "ltEXw63IuK4", 47, "in", "Gavhar Rahimova suhbatda")
clip(173.7, 178.5, "ltEXw63IuK4", 10.5, "right", "Toshkent ko‘chasi (arxiv)")
clip(178.5, 182.3, "ltEXw63IuK4", 57, "in", "Gavhar Rahimova")
clip(182.3, 187.2, "n-khVepfSdE", 71, "in", "Saodat Qobulova", lower=("Saodat Qobulova", "Atoqli ustoz · 1959-yil arxivi"))
clip(187.2, 191.4, "KSkCuG7-vbs", 15, "in", "Konservatoriya binosi")
clip(191.4, 193.8, "KSkCuG7-vbs", 24, "in", "Konservatoriya")
g(193.8, 197.8, type="timeline", items=[dict(year="1963", text="Marg‘ilon"), dict(year="1988", text="Konservatoriyani tamomladi")], highlight=1)

# 3-FAKT
chapter(197.8, 252.9, "3-FAKT", "Mahsuldorlik")
g(197.8, 202.1, type="title", kicker="3-FAKT", title="Aql bovar qilmas mahsuldorlik", bgvid="SIy7NXWVs9c", bgfrm=150)
g(202.1, 210.0, type="stat", value=3, prefix="2–", suffix="qo‘shiq", label="Bir yilda — ko‘plab zamonaviy xonandalar")
g(210.0, 214.9, type="stat", value=1800, suffix="+", label="qo‘shiq kuylagan", bgvid="pFD5OYYDGFs", bgfrm=230, source="pFD5OYYDGFs")
g(214.9, 217.7, type="stat", value=70, prefix="~", suffix="albom", label="70 ga yaqin albom", bgvid="GseuRsuExYE", bgfrm=25, source="GseuRsuExYE")
clip(217.7, 220.4, "GseuRsuExYE", 50, "in", "Albom taqdimoti")
clip(220.4, 224.5, "PP2sy7bc5qo", 100, "in", "Ijod jarayoni")
clip(224.5, 231.3, "SIy7NXWVs9c", 195, "in", "So‘z va musiqa muallifi")
clip(231.3, 235.0, "QkzAwQzMrVg", 41, "in", "Muhammad Yusuf", lower=("Muhammad Yusuf", "Xalq shoiri"))
clip(235.0, 240.1, "QkzAwQzMrVg", 121, "in", "Muhammad Yusuf")
clip(240.1, 242.8, "NOQMBl5qxoM", 30, "in", "«Hech kimga bermaymiz seni, O‘zbekiston»")
clip(242.8, 246.5, "YUDlWMCNUgQ", 38, "in", "«O‘zingdan qo‘ymasin, xalqim» (Navro‘z 1999)")
clip(246.5, 250.6, "1_xLfe4Cbik", 34, "in", "«Qizil olma» jonli")
clip(250.6, 252.9, "NOQMBl5qxoM", 192, "in", "Avlodlar yuragida")

# 4-FAKT
chapter(252.9, 309.9, "4-FAKT", "Yevropa")
g(252.9, 258.4, type="title", kicker="4-FAKT", title="Yevropani zabt etgan ovoz", bgvid="mPBOG0D4lEo", bgfrm=150, source="mPBOG0D4lEo")
clip(258.4, 261.8, "o6X0VU1eo7c", 220, "in", "1980-yillar oxiri — Vatanda tanildi")
clip(261.8, 264.2, "oWh13PqMQA8", 9, "none", "«Osiyo ovozi» logotipi")
g(264.2, 266.6, type="map", caption="OLMAOTA · 1990 · «OSIYO OVOZI»", pins=[dict(name="Olmaota", lon=76.95, lat=43.24, main=True), dict(name="Toshkent", lon=69.24, lat=41.31)])
clip(266.6, 269.7, "YFcPmuSKANI", 200, "in", "Festival sahnasida")
clip(269.7, 272.8, "YFcPmuSKANI", 28, "out", "Festival zali")
clip(272.8, 275.5, "K8X8TdHaMIM", 628, "in", "Xalqaro e’tirof")
clip(275.5, 279.0, "K8X8TdHaMIM", 661, "in", "Xalqaro sahna")
g(279.0, 284.2, type="stat", value=10, prefix="TOP ", suffix="", label="«Alma-Alma» — Yevropa jahon musiqasi reytingida", sub="AQSh va Germaniyadagi kompaniyalar orqali chop etilgan")
clip(284.2, 288.0, "mPBOG0D4lEo", 62, "in", "Yevropa sahnasi")
clip(288.0, 291.0, "mPBOG0D4lEo", 140, "out", "Yevropa tomoshabinlari")
g(291.0, 295.9, type="title", kicker="1999 · NIDERLANDIYA", title="Qirolicha Beatriks ishtirokidagi festival", bgvid="mPBOG0D4lEo", bgfrm=0.5, source="mPBOG0D4lEo")
clip(295.9, 302.0, "mPBOG0D4lEo", 155.5, "in", "Niderlandiyadagi festival (Tilburg, 1995)")
clip(302.0, 306.3, "txEzgXt-kP0", 6, "in", "Amerika — Nyu-York")
clip(306.3, 309.9, "K8X8TdHaMIM", 99, "in", "Dunyo sahnalari")

# 5-FAKT
chapter(309.9, 342.7, "5-FAKT", "Tillar")
g(309.9, 313.8, type="title", kicker="5-FAKT", title="O‘nga yaqin tilda", bgvid="gngZW2ljwEY", bgfrm=10, source="gngZW2ljwEY")
clip(313.8, 316.2, "NOQMBl5qxoM", 140, "in", "O‘zbek tilida")
g(316.2, 322.4, type="title", kicker="KUYLAGAN TILLARI", title="turk · rus · tojik · qozoq · uyg‘ur · arab · hind · tatar", bgvid="YFcPmuSKANI", bgfrm=320, source="YFcPmuSKANI")
clip(322.4, 326.5, "b6bEd-Rs7-4", 8, "in", "Tojikistonda tojikcha kuylamoqda")
clip(326.5, 331.6, "tI6H-P5aKV0", 103, "in", "Turkcha qo‘shiq")  # cut manually at 0.74x speed (103–107.1 s) to avoid dancer frames
g(331.6, 336.6, type="quote", text="«Sharq qo‘shiqlari malikasi»", who="Turkiya, 2002", bgvid="gngZW2ljwEY", bgfrm=191, source="gngZW2ljwEY")
g(336.6, 342.7, type="quote", text="«O‘rta Osiyo san’ati malikasi»", who="2002", bgvid="YFcPmuSKANI", bgfrm=343, source="YFcPmuSKANI")

# 6-FAKT
chapter(342.7, 375.6, "6-FAKT", "Siyosat")
g(342.7, 346.2, type="title", kicker="6-FAKT", title="Sahnadan parlament minbarigacha", bgvid="NOQMBl5qxoM", bgfrm=200, source="NOQMBl5qxoM")
clip(346.2, 354.1, "YUDlWMCNUgQ", 78, "in", "Deputatlik yillaridagi chiqish (Navro‘z 1999)")
g(354.1, 363.2, type="timeline", items=[dict(year="1995", text="Oliy Majlis deputati"), dict(year="2000", text="Vakolat yakuni")], highlight=0)
g(363.2, 371.0, type="title", kicker="1995–2000", title="Xalq san’atkori va xalq deputati", bgvid="NOQMBl5qxoM", bgfrm=60, source="NOQMBl5qxoM")
clip(371.0, 375.6, "YUDlWMCNUgQ", 233, "in", "1999")

# 7-FAKT
chapter(375.6, 418.8, "7-FAKT", "Turkiya")
g(375.6, 379.6, type="title", kicker="7-FAKT", title="Turkiya davri va oilaviy tayanch", bgvid="gngZW2ljwEY", bgfrm=11, source="gngZW2ljwEY")
clip(379.6, 384.4, "tI6H-P5aKV0", 0.5, "in", "Turkiyada suratga olingan klip")
clip(384.4, 390.5, "gngZW2ljwEY", 10, "in", "Turk shou-biznesi")
g(390.5, 394.8, type="split", items=[dict(vid="uWWS_Tp-94w", frm=10, caption="«Bir Şans Ver»"), dict(vid="wNO2BbfWFoA", frm=10, caption="«İnadım»")])
clip(394.8, 397.0, "gngZW2ljwEY", 91, "in", "Serdar Ortaç", lower=("Serdar Ortaç", "Duet: «Diyemem»"))
clip(397.0, 399.3, "tI6H-P5aKV0", 156, "in", "Fatih Erkoç", lower=("Fatih Erkoç", "Duet: «Görmesem Olmaz»"))
clip(399.3, 400.4, "gngZW2ljwEY", 132, "in", "Duet")
clip(400.4, 408.6, "AfwGgCq-0zI", 78, "in", "Mansur Ag‘aliyev", lower=("Mansur Ag‘aliyev", "Turmush o‘rtog‘i va prodyuseri"))
clip(408.6, 414.7, "AfwGgCq-0zI", 309, "in", "Mansur Ag‘aliyev")
clip(414.7, 418.8, "GseuRsuExYE", 145, "in", "Katta loyihalar")

# 8-FAKT
chapter(418.8, 458.8, "8-FAKT", "Qaytish")
g(418.8, 425.6, type="title", kicker="8-FAKT", title="11 yildan keyingi shov-shuvli qaytish", bgvid="pFD5OYYDGFs", bgfrm=31, source="pFD5OYYDGFs")
g(425.6, 434.5, type="stat", value=11, suffix="yil", label="Toshkentdagi bosh konsert saroyida yakkaxon konsertsiz", bgvid="2OOWlugU_G8", bgfrm=12, source="2OOWlugU_G8")
clip(434.5, 438.1, "pFD5OYYDGFs", 100, "in", "Kutish")
clip(438.1, 443.4, "pFD5OYYDGFs", 0.3, "in", "«Ey aziz inson» 2017")
clip(443.4, 445.8, "pFD5OYYDGFs", 188, "in", "Sahnaga qaytish")
clip(445.8, 451.6, "pFD5OYYDGFs", 276, "in", "Muxlislar qarsaklari")
clip(451.6, 455.0, "2OOWlugU_G8", 145, "out", "To‘la zal")
clip(455.0, 458.8, "pFD5OYYDGFs", 292, "in", "Unutilmas voqea")

# 9-FAKT
chapter(458.8, 505.8, "9-FAKT", "To‘y va kino")
g(458.8, 464.5, type="title", kicker="9-FAKT", title="To‘ylardagi qat’iy qoida va kino", bgvid="URwEDT4H1FQ", bgfrm=52, source="URwEDT4H1FQ")
g(464.5, 471.7, type="stat", value=10, suffix="daqiqa", label="«Bir zarb»: ikki qo‘shiq, fonogramma")
clip(471.7, 479.2, "tBCntA3c2SU", 22, "in", "To‘yda jonli ijro")
g(479.2, 482.4, type="stat", value=30, prefix="", suffix="daqiqa", label="Kamida yarim soat — faqat jonli ijro", bgvid="tBCntA3c2SU", bgfrm=74, source="tBCntA3c2SU")
clip(482.4, 486.2, "URwEDT4H1FQ", 52, "in", "Jonli ijro, to‘y")
clip(486.2, 488.4, "tBCntA3c2SU", 75, "in", "Barchani raqsga tushiradi")
clip(488.4, 492.5, "xJkcpm9egeU", 0.3, "none", "«Фильмда:» — film")
clip(492.5, 496.3, "xJkcpm9egeU", 259, "in", "«Temir erkak» (1991)", lower=("«Temir erkak»", "1991-yil, film"))
g(496.3, 505.8, type="title", kicker="FILMLARI", title="«Tohir va Zuhra. Yangi talqin» · «Muhabbat sinovlari 2» · «Sarvinoz»", bgvid="xJkcpm9egeU", bgfrm=410, source="xJkcpm9egeU")

# 10-FAKT
chapter(505.8, 542.6, "10-FAKT", "E’tirof")
g(505.8, 511.1, type="title", kicker="10-FAKT", title="Xalqaro e’tirof va davomchi", bgvid="Aggtih5EdSI", bgfrm=33, source="Aggtih5EdSI")
clip(511.1, 517.8, "b6bEd-Rs7-4", 0.3, "in", "Faxriy unvon medali bilan")
g(517.8, 526.6, type="title", kicker="XALQ ARTISTI", title="O‘zbekiston · Qoraqalpog‘iston", sub="+ Qozog‘iston, Turkmaniston va Tojikistonning faxriy unvonlari", bgvid="SIy7NXWVs9c", bgfrm=280)
clip(526.6, 529.0, "b6bEd-Rs7-4", 15, "in", "Tojikiston, 2024")
clip(529.0, 533.2, "Aggtih5EdSI", 30, "in", "«Hamdo‘stlik yulduzlari»", lower=("«Hamdo‘stlik yulduzlari»", "Xalqaro mukofot"))
clip(533.2, 537.5, "7n3aqDD4-0U", 17, "in", "Yulduz va Nilufar")
clip(537.5, 542.6, "7n3aqDD4-0U", 21.8, "in", "Nilufar Usmonova", lower=("Nilufar Usmonova", "Qizi, xonanda"))

# OUTRO
clip(542.6, 546.3, "pFD5OYYDGFs", 300, "in", "Primadonna")
clip(546.3, 550.3, "mPBOG0D4lEo", 70, "in", "Yakun")
g(550.3, 554.8, type="title", kicker="SIZ-CHI?", title="Qaysi fakt sizni eng ko‘p ajablantirdi?")
g(554.8, 562.2, type="split", items=[dict(vid="YUDlWMCNUgQ", frm=233, caption="Deputat"), dict(vid="mPBOG0D4lEo", frm=62, caption="Yevropa sahnasi"), dict(vid="I5biIB7rHaA", frm=5, caption="«Boyning qizi»")])
g(562.2, 569.3, type="title", kicker="IZOHLARDA", title="Fikringizni yozib qoldiring", sub="Keyingi «10 fakt» qaysi san’atkor haqida bo‘lsin?", bgvid="SRWVxNfViHc", bgfrm=180)
g(569.3, AUDIO_END, type="title", kicker="OBUNA BO‘LING", title="Ko‘rishguncha, xayr!", bgvid="PP2sy7bc5qo", bgfrm=200)
g(AUDIO_END, CREDITS_END, type="credits")

# ---------------------------------------------------------------- build
def label_of(vid):
    s = S[vid]; return dict(label=s["label"], date=s.get("date"))

def media_name(i): return f"media/s{i:03d}.mp4"

def cut(src_vid, frm, dur, out, fit, crop):
    """Extract a short muted segment, fitted to 1920x1080@30 (contain => blurred-background fill)."""
    src = os.path.join(DL, src_vid + ".mp4")
    pre = f"crop={crop}," if crop else ""
    if fit == "contain":
        vf = (f"[0:v]{pre}split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:3,eq=brightness=-0.18[bg];"
              f"[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=30,format=yuv420p[v]")
    else:
        vf = f"[0:v]{pre}scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p[v]"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{frm:.2f}", "-t", f"{dur + 0.6:.2f}", "-i", src,
           "-filter_complex", vf, "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", out]
    subprocess.run(cmd, check=True)

def main(do_cut):
    os.makedirs(os.path.join(PROJ, "public/media"), exist_ok=True)
    scenes_out, rows, yt_rows, used = [], [], [], {}
    XF = 8 / 30
    for i, s in enumerate(sc):
        a, b = s["start"], s["end"]; dur = b - a + XF
        o = dict(start=a, end=b, note=s.get("note", ""))
        if s["type"] == "clip":
            v = s["vid"]; meta = S[v]
            o.update(type="clip", src=media_name(i), from_=0, move=s.get("move", "in"))
            o["source"] = label_of(v)
            if do_cut: cut(v, s["frm"], dur, os.path.join(PROJ, "public", media_name(i)), s.get("fit") or meta.get("fit", "cover"), meta.get("crop"))
            used.setdefault(v, []).append((s["frm"], s["frm"] + dur, a, b))
            yt_rows.append([f"https://www.youtube.com/watch?v={v}", meta["ch"], meta["title"], f"{s['frm']:.1f}–{s['frm'] + dur:.1f}s",
                            f"{a:.1f}–{b:.1f}s", f"{b - a:.1f}s", "Tekshirildi: " + meta["auth"], "Fair Use bahosi: Fair_Use_Assessment.md", "snapyt.app", meta["label"]])
        else:
            o.update({k: v for k, v in s.items() if k not in ("start", "end", "bgvid", "bgfrm", "source", "items", "note")})
            if s.get("bgvid"):
                bv = s["bgvid"]; nm = media_name(i)
                if do_cut: cut(bv, s["bgfrm"], dur, os.path.join(PROJ, "public", nm), S[bv].get("fit", "cover"), S[bv].get("crop"))
                o["bg"] = nm; o["bgFrom"] = 0; o["bgType"] = "clip"
                o["source"] = label_of(bv)
                used.setdefault(bv, []).append((s["bgfrm"], s["bgfrm"] + dur, a, b))
                yt_rows.append([f"https://www.youtube.com/watch?v={bv}", S[bv]["ch"], S[bv]["title"], f"{s['bgfrm']:.1f}–{s['bgfrm'] + dur:.1f}s",
                                f"{a:.1f}–{b:.1f}s", f"{b - a:.1f}s", "Tekshirildi: " + S[bv]["auth"], "Fair Use bahosi: Fair_Use_Assessment.md", "snapyt.app", S[bv]["label"] + " (fon, xiralashtirilgan)"])
            if s["type"] == "split":
                items = []
                for k, it in enumerate(s["items"]):
                    nm = f"media/s{i:03d}_{k}.mp4"
                    if do_cut: cut(it["vid"], it["frm"], dur, os.path.join(PROJ, "public", nm), S[it["vid"]].get("fit", "cover"), S[it["vid"]].get("crop"))
                    items.append(dict(src=nm, from_=0, kind="clip", caption=it["caption"], source=S[it["vid"]]["label"].split(" · ")[-1].replace(" / YouTube", "")))
                    used.setdefault(it["vid"], []).append((it["frm"], it["frm"] + dur, a, b))
                    yt_rows.append([f"https://www.youtube.com/watch?v={it['vid']}", S[it["vid"]]["ch"], S[it["vid"]]["title"], f"{it['frm']:.1f}–{it['frm'] + dur:.1f}s",
                                    f"{a:.1f}–{b:.1f}s", f"{b - a:.1f}s", "Tekshirildi: " + S[it["vid"]]["auth"], "Fair Use bahosi: Fair_Use_Assessment.md", "snapyt.app", S[it["vid"]]["label"]])
                o["items"] = items
            if s["type"] == "timeline":
                o["items"] = s["items"]
            if s["type"] == "credits":
                o["lines"] = credits_lines()
        scenes_out.append(o)
        rows.append([i, f"{a:.2f}", f"{b:.2f}", transcript_between(a, b), s["type"], s.get("vid") or s.get("bgvid") or "",
                     S.get(s.get("vid") or s.get("bgvid") or "", {}).get("label", "Original grafika"), s.get("note", "") or s.get("title", "") or s.get("label", "")])
    tl = dict(duration=CREDITS_END, scenes=[fix_keys(x) for x in scenes_out], lowers=LOW, cues=json.load(open(CUES)), chapters=CH)
    json.dump(tl, open(os.path.join(PROJ, "src/data/timeline.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "Storyboard.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["#", "start_s", "end_s", "original_speech", "visual_type", "youtube_id", "on_screen_source", "visual_note / graphic"]); w.writerows(rows)
    with open(os.path.join(OUT, "YouTube_Footage_Sources.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["original_url", "channel", "video_title", "original_timestamp", "final_video_timestamp", "duration", "authenticity", "license_fair_use", "download_method", "on_screen_label"]); w.writerows(yt_rows)
    with open(os.path.join(OUT, "Authentic_Media_Sources.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["person_or_event", "original_url", "media_type", "authenticity_evidence", "license_or_right", "used_in_final_video"])
        for v, segs in used.items():
            w.writerow([S[v]["who"], f"https://www.youtube.com/watch?v={v}", "video (YouTube)", S[v]["auth"], "Standart YouTube litsenziyasi — ruxsat yo‘q; Fair Use asosida (qarang Fair_Use_Assessment.md)",
                        "; ".join(f"{a:.1f}–{b:.1f}s" for _, _, a, b in segs)])
        w.writerow(["Markaziy Osiyo xaritasi", "https://www.naturalearthdata.com/", "vektor xarita", "Natural Earth 1:50m", "Public domain", "66.1–72.1s; 264.2–266.6s"])
    with open(os.path.join(OUT, "YouTube_Description_Sources.txt"), "w", encoding="utf-8") as f:
        f.write("📌 VIDEO MANBALARI / FOOTAGE SOURCES\nUshbu videoda quyidagi materiallardan qisqa parchalar sharh va hujjatli tahlil maqsadida foydalanildi. Barcha huquqlar mualliflarga tegishli.\n\n")
        for v in used:
            f.write(f"• {S[v]['title']} — {S[v]['ch']}\n  https://www.youtube.com/watch?v={v}\n")
        f.write("\n• Xarita ma’lumotlari: Natural Earth (public domain) — https://www.naturalearthdata.com/\n• Fon musiqasi va ovoz effektlari: original, ushbu video uchun yaratilgan.\n")
    print(len(scenes_out), "scenes;", len(used), "sources used; lowers", len(LOW))

def fix_keys(o):
    o = dict(o)
    if "from_" in o: o["from"] = o.pop("from_")
    if "items" in o: o["items"] = [{("from" if k == "from_" else k): v for k, v in it.items()} for it in o["items"]]
    return o

_cues = None
def transcript_between(a, b):
    global _cues
    if _cues is None: _cues = json.load(open(CUES))
    return " ".join(w["w"] for c in _cues for w in c["words"] if a - 0.05 <= w["s"] < b - 0.05)

def credits_lines():
    used, seen = [], set()
    for s in sc:
        for v in [s.get("vid"), s.get("bgvid")] + [it.get("vid") for it in s.get("items", [])]:
            if v and v not in seen: seen.add(v); used.append(v)
    by = {}
    for v in used: by.setdefault(S[v]["ch"], []).append(S[v]["title"])
    lines = ["# YouTube kanallari va arxivlar"]
    for ch, titles in by.items():
        lines.append(f"# {ch}")
        for t in titles: lines.append(t if len(t) < 90 else t[:87] + "…")
    lines += ["# Arxiv tashkilotlari", "Net-Film (kinoxronika arxivi) · Niderlandiya TV hujjatli filmi · Amerika Ovozi",
              "# Xarita", "Natural Earth — public domain", "# Ovoz", "Asl hikoya ovozi — muallif · Musiqa va SFX — original",
              "# Eslatma", "Barcha parchalar sharh va hujjatli tahlil maqsadida qisqa shaklda ishlatildi.", "To‘liq havolalar video tavsifida."]
    return lines

if __name__ == "__main__":
    main("--cut" in sys.argv)
