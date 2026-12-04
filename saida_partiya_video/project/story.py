# Storyboard: every scene is tied to the narrator's timecodes (seconds).
from gfx import *

C = {  # on-screen credits
 "t529": "VIDEO: Ozodlik radiosi (RFE/RL) · Almaty TV / YouTube (2016)", "MCx": "VIDEO: UZREPORT TV / YouTube (2016)",
 "SCC": "VIDEO: BUXORO BUGUN / YouTube", "IV1": "VIDEO: BUXORO BUGUN / YouTube", "VAQT": "VIDEO: Vaqt Uz / YouTube",
 "TGP": "FOTO: «Yangi O‘zbekiston» partiyasi / Telegram", "TGS": "FOTO: Prezident matbuot kotibi / Telegram",
 "AFP": "VIDEO: AFP / YouTube", "mw5": "VIDEO: Khalid Taimur Akram / YouTube (2024)", "GAZ": "VIDEO: Gazeta.uz / YouTube",
 "DAR": "VIDEO: Daryo / YouTube", "DARG": "VIDEO: Daryo Global / YouTube", "24KZ": "VIDEO: 24KZ telekanali / YouTube",
 "PARTY": "VIDEO: «Yangi O‘zbekiston» partiyasi / YouTube", "UZRW": "VIDEO: UZREPORT WORLD / YouTube (2023)",
 "EUN": "VIDEO: Euronews / YouTube (2023)", "QAL": "VIDEO: Qalampir UZ / YouTube",
 "GFX": "GRAFIKA: tahririyat", "MAP": "XARITA: Natural Earth · GRAFIKA: tahririyat",
}
def V(id, t_in, mode="fill", **k): return ("clip", id, t_in, mode, k)
def P_(f, kb=(1.0, 1.12, (0.5, 0.5), (0.5, 0.5)), **k): return ("photo", f, kb, k)
BG = ("bg",)
def BGP(id, t_in, mode="fill"): return ("bgpanel", id, t_in, mode)
def BLC(id, t_in): return ("clip", id, t_in, "blur", {"push": 0})
def BLP(f): return ("photo", f, (1.05, 1.15, (0.5, 0.5), (0.5, 0.5)), {"blur": 16, "dim": 0.5})

def O(f, **k): return (f, k)
S = []
def sc(t1, base, ovs=(), credit="", tick=True, trans="x", sfx=None):
    t0 = S[-1]["t1"] if S else 0.0
    S.append(dict(t0=t0, t1=t1, base=base, ovs=list(ovs), credit=credit, tick=tick, trans=trans, sfx=sfx))

# ---------------- HOOK ----------------
sc(1.9, V("t529oksKWY0", 157.8), [O(flash), O(darken, bottom=True), O(kinetic, lines=["4-DEKABR, 2016"], y=760, size=110, t_in=0.05, t_out=3.0)], C["t529"], tick=False, trans="cut", sfx="impact")
sc(3.6, V("t529oksKWY0", 85.3), [O(darken, bottom=True), O(kinetic, lines=["PREZIDENTLIK SAYLOVI"], y=780, size=84, t_in=0.0)], C["t529"], tick=False, trans="cut")
sc(7.5, V("MCxUvXvEJZE", 31.0, push=0.08), [O(darken, bottom=True), O(lower_third, title="Shavkat Mirziyoyev", sub="2016-yil: O‘zbekiston Prezidenti etib saylandi", t_in=0.4)], C["MCx"], tick=False, trans="cut", sfx="whoosh")
sc(8.6, BG, [O(year_counter)], C["GFX"], tick=False, trans="flash", sfx="impact")
sc(11.6, V("SCCDNqGaXzM", 0.0, "vertical"), [O(lower_third, title="Saida Mirziyoyeva", sub="Partiya raisi etib saylandi · 4-dekabr, 2026", t_in=0.5, t_out=2.85)], C["SCC"], tick=False, trans="flash", sfx="whoosh")
sc(14.2, P_("uzlidep_40467_6.jpg", (1.05, 1.2, (0.5, 0.42), (0.5, 0.38))), [O(darken, bottom=True), O(kinetic, lines=["MAMLAKATDAGI ENG YIRIK", "PARTIYA RAISI"], y=690, size=80, colors=[WHITE, GOLD])], C["TGP"], tick=False)
sc(18.9, BG, [O(split, left=(YT_FRAME := ROOT + "/work/frames/mcx31.jpg", None, "2016", "Ota — Prezident"), right=(TG + "Press_Secretary_Uz_8348_2.jpg", (0.15, 0, 0.85, 1), "2026", "Qizi — partiya raisi"))], "FOTO: UZREPORT TV; Prezident matbuot kotibi / Telegram", tick=False, sfx="whoosh")
sc(21.2, V("yoyFpFC7YZ8", 46.2), [O(darken, bottom=True), O(kinetic, lines=["Oddiy fuqaro uchun", "bu nimani anglatadi?"], y=700, size=74)], C["PARTY"], tick=False, sfx="riser")
sc(25.4, BG, [O(title_card)], "", tick=False, trans="flash", sfx="impact")
# ---------------- CONGRESS ----------------
sc(27.6, BG, [O(map_tashkent)], C["MAP"], sfx="whoosh")
sc(30.35, P_("uzlidep_40439_0.jpg", (1.0, 1.15, (0.5, 0.5), (0.5, 0.45))), [O(lower_third, title="O‘zLiDeP II Kongressi", sub="Toshkent · 4-dekabr, 2026", t_in=0.2)], C["TGP"])
sc(33.0, P_("uzlidep_40441_0.jpg", (1.18, 1.0, (0.5, 0.5), (0.5, 0.5))), [O(darken, amount=0.5), O(counter, v0=0, v1=1500, label="DELEGAT (TAXMINAN)", t_run=1.5, suffix="")], C["TGP"], sfx="tick")
sc(36.5, V("2_NrXhyWv_4", 15.0, "vertical"), [O(caption_box, text="1-qaror: partiyaning nomi", t_in=0.4)], C["VAQT"])
sc(39.4, V("mtV1RbWVmaA", 13.0, push=0.06), [O(tag, text="2003-yildan: O‘zLiDeP", t_in=0.2)], C["AFP"] + " (2021)", sfx="whoosh")
sc(42.5, P_("uzlidep_40460_1.jpg", (1.0, 1.1, (0.5, 0.5), (0.5, 0.5))), [O(flash), O(tag, text="ENDI: «YANGI O‘ZBEKISTON»", t_in=0.15, color=BLUE)], C["TGP"], trans="flash", sfx="impact")
sc(44.7, V("IV1nX8JL3fY", 1.5, "vertical"), [O(caption_box, text="Rais saylovi", t_in=0.3)], C["IV1"])
sc(50.6, V("IV1nX8JL3fY", 6.0, "vertical"), [O(lower_third, title="Abdulla Aripov", sub="Bosh vazir · nomzodni ilgari surdi", t_in=0.5)], C["IV1"])
sc(53.5, V("SCCDNqGaXzM", 4.2, "vertical"), [O(caption_box, text="«Har tomonlama eng munosib nomzod»", t_in=0.2)], C["SCC"])
sc(56.8, P_("uzlidep_40458_0.jpg", (1.0, 1.18, (0.5, 0.5), (0.5, 0.4))), [O(darken, bottom=True), O(kinetic, lines=["BIR OVOZDAN"], y=760, size=120, colors=[GOLD])], C["TGP"], sfx="impact")
sc(60.4, BG, [O(two_facts)], C["GFX"], sfx="whoosh")
# ---------------- FACT 1: presidential nominations ----------------
YS = dict(years=[2016, 2021, 2023], active_times=[0.0, 0.0, 0.0])
def ys(times): return O(year_strip, years=[2016, 2021, 2023], active_times=times)
sc(62.8, V("mtV1RbWVmaA", 0.2, push=0.05), [ys([99, 99, 99])], C["AFP"] + " (2021)")
sc(64.8, V("MCxUvXvEJZE", 15.5), [ys([0.0, 99, 99])], C["MCx"])
sc(65.6, V("8MyAP-jmK1M", 6.0), [ys([-9, 0.0, 99])], C["AFP"] + " (2021)")
sc(70.0, V("OkbzXnnsOFs", 3.0), [ys([-9, -9, 0.1])], C["AFP"] + " (2023)")
# ---------------- FACT 2: parliament ----------------
sc(73.9, V("mw5FanK-52k", 60.0), [O(tag, text="27-OKTABR, 2024 · PARLAMENT SAYLOVI", t_in=0.2)], C["mw5"])
sc(81.0, BG, [O(parliament)], "MANBA: MSK · GRAFIKA: tahririyat", sfx="whoosh")
# ---------------- her words ----------------
sc(86.5, P_("Press_Secretary_Uz_8348_2.jpg", (1.0, 1.15, (0.55, 0.4), (0.6, 0.35))), [O(darken, amount=0.2), O(quote, text="Sharafli, mas’uliyatli va o‘ta jiddiy vazifa", author="Saida Mirziyoyeva, kongress minbaridan", t_in=0.6, size=60, maxw=1150)], C["TGS"])
sc(89.5, V("2_NrXhyWv_4", 4.0, "vertical"), [], C["VAQT"])
sc(92.8, P_("uzlidep_40467_2.jpg", (1.05, 1.18, (0.5, 0.4), (0.5, 0.35))), [O(darken, bottom=True), O(kinetic, lines=["Partiya — Prezident g‘oyalarini", "amalga oshirishda yetakchi"], y=740, size=64)], C["TGP"])
sc(100.0, BG, [O(tg_post)], "MANBA: Telegram · FOTO: «Yangi O‘zbekiston» partiyasi", sfx="whoosh")
sc(104.0, P_("uzlidep_40467_4.jpg", (1.0, 1.12, (0.5, 0.5), (0.4, 0.6))), [O(darken, bottom=True), O(kinetic, lines=["«O‘zi bir, so‘zi bir, ishi bir»"], y=800, size=72, colors=[GOLD])], C["TGP"])
sc(108.1, P_("uzlidep_40467_7.jpg", (1.0, 1.12, (0.5, 0.45), (0.5, 0.4))), [O(darken, bottom=True), O(kinetic, lines=["Asosiy mezon — xalq ishonchi"], y=800, size=68)], C["TGP"])
# ---------------- president ----------------
sc(114.0, P_("uzlidep_40465_0.jpg", (1.0, 1.1, (0.5, 0.5), (0.35, 0.5))), [O(lower_third, title="Prezident murojaati", sub="Kongress ishtirokchilariga tabrik · Kun.uz", t_in=0.5)], C["TGP"])
sc(121.3, BG, [O(pres_quote)], "FOTO: «Yangi O‘zbekiston» partiyasi / Telegram", sfx="whoosh")
sc(127.6, V("yoyFpFC7YZ8", 34.6), [O(darken, bottom=True), O(chips, items=["Mulkdorlar", "O‘rta sinf", "Kam ta’minlanganlar", "Ziyolilar"], times=[0.1, 2.0, 2.8, 4.0], y=820)], C["PARTY"])
sc(131.6, V("yoyFpFC7YZ8", 52.0), [O(darken, bottom=True), O(kinetic, lines=["«Xalqchil va xalqparvar", "siyosiy kuch»"], y=700, size=78, t_in=0.1, colors=[WHITE, GOLD])], C["PARTY"])
# ---------------- career ----------------
sc(135.4, V("46RKqsGaOxs", 62.0), [O(lower_third, title="Saida Mirziyoyeva", sub="BMT Bosh Assambleyasi minbarida", t_in=0.4)], C["GAZ"])
sc(139.6, V("VM_IGHJq5Q4", 33.6), [O(darken, bottom=True), O(kinetic, lines=["Jamoatchilik ko‘z o‘ngida", "tez kechgan yo‘l"], y=720, size=70)], C["DAR"])
sc(146.0, BGP("VM_IGHJq5Q4", 12.0), [O(career, active=0)], C["DAR"], sfx="whoosh")
sc(152.4, BGP("7NVbXusm-wc", 2.0), [O(career, active=1)], C["QAL"], trans="cut", sfx="tick")
sc(157.6, BGP("46RKqsGaOxs", 250.0), [O(career, active=2)], C["GAZ"], trans="cut", sfx="tick")
sc(165.6, BGP("M4DUqzj5Zpc", 20.0), [O(career, active=3)], C["24KZ"], trans="cut", sfx="tick")
# ---------------- law ----------------
sc(174.0, BG, [O(law_doc)], "MANBA: The Times of Central Asia · GRAFIKA: tahririyat", sfx="whoosh")
sc(182.3, BLC("VM_IGHJq5Q4", 60.0), [O(bullets, title="QONUNGA KO‘RA, ADMINISTRATSIYA RAHBARI:", items=["Davlat organlariga majburiy topshiriqlar bera oladi", "Xavfsizlik kengashi raisining o‘rinbosari hisoblanadi"], times=[0.4, 4.2])], C["DAR"])
sc(189.4, V("46RKqsGaOxs", 250.0), [O(darken, amount=0.3), O(tag, text="42 YOSH", t_in=1.0), O(quote, text="Mamlakat siyosiy iyerarxiyasidagi ikkinchi raqamli shaxs", author="Reuters agentligi bahosi", t_in=1.4, size=56, maxw=1200)], C["GAZ"])
sc(192.9, V("0Sq7TGeSHq0", 13.0), [O(lower_third, title="Moskva, Kreml", sub="Rossiya Prezidenti bilan uchrashuv · dekabr, 2026", t_in=0.3)], C["DARG"])
sc(196.3, V("M4DUqzj5Zpc", 14.6), [O(lower_third, title="Xorijda vakillik", sub="Qozog‘iston Prezidenti qabulida", t_in=0.3)], C["24KZ"])
# ---------------- why important ----------------
sc(199.9, BG, [O(big_question, l1="BU NEGA MUHIM?", l2="Uchta jihat")], "", trans="flash", sfx="impact")
sc(206.7, V("yoyFpFC7YZ8", 17.3), [O(number_badge, num="1", title="PARTIYANING O‘ZI O‘ZGARMOQDA")], C["PARTY"], sfx="whoosh")
sc(213.0, BG, [O(circles)], C["GFX"])
sc(217.3, BG, [O(spectrum)], "MANBA: Gazeta.uz · GRAFIKA: tahririyat")
sc(230.5, BLP("uzlidep_40439_0.jpg"), [O(bullets, title="YANGI DASTUR (Kun.uz)", items=["Bilim va ko‘nikma — taraqqiyotning asosiy kapitali", "Mahalla, ta’lim va sog‘liqni saqlashni rivojlantirish", "Mulkdorlar huquqlarini himoya qilish"], times=[1.8, 6.7, 9.9], y=300)], C["TGP"])
sc(236.9, V("yoyFpFC7YZ8", 40.4), [O(parliament, small=True, t_fill=0.0), O(darken, bottom=True), O(kinetic, lines=["Eng katta fraksiya ustuvorliklari →", "kelgusi qonunlarga ta’sir"], y=780, size=56, align="left", x=110)], C["PARTY"])
sc(242.4, V("2_NrXhyWv_4", 32.8, "vertical"), [O(caption_box, text="Dastur hozircha — va’dalar to‘plami", t_in=0.3), O(stamp, text="NATIJANI AMALIYOT KO‘RSATADI", t_in=2.9, y=170)], C["VAQT"])
sc(255.1, BG, [O(number_badge, num="2", title="TA’SIR DOIRASI", t_in=0.1), O(power_diagram)], "FOTO: «Yangi O‘zbekiston» partiyasi · GRAFIKA: tahririyat", sfx="whoosh")
sc(260.5, V("VM_IGHJq5Q4", 67.0), [O(caption_box, text="Administratsiya rahbari lavozimini tark etishi haqida xabar yo‘q", size=36, t_in=0.3)], C["DAR"])
sc(273.5, BG, [O(world), O(number_badge, num="3", title="XALQARO QIZIQISH", t_in=0.1)], "MANBA: Interfax, Trend, APA, Fergana · XARITA: Natural Earth", sfx="whoosh")
# ---------------- the big question ----------------
sc(279.4, P_("uzlidep_40467_4.jpg", (1.0, 1.3, (0.5, 0.5), (0.18, 0.62))), [O(darken, amount=0.35), O(kinetic, lines=["Hokimiyatni topshirishga", "tayyorgarlikmi?"], y=380, size=92, t_in=2.6, colors=[WHITE, GOLD])], C["TGP"], sfx="riser")
sc(283.3, V("GOIxOT9jToQ", 8.0), [O(tag, text="FAKTLAR", t_in=0.1, pos="tl"), O(tag, text="SHAVKAT MIRZIYOYEV · 69 YOSH", t_in=1.3)], C["UZRW"], trans="flash", sfx="impact")
sc(287.1, V("OkbzXnnsOFs", 14.0), [O(tag, text="VAKOLAT MUDDATI: 2030-YILGACHA", t_in=0.2)], C["AFP"] + " (2023)")
sc(294.3, BG, [O(term_line)], C["GFX"], sfx="whoosh")
sc(298.4, V("GT44BMWW094", 5.0), [O(darken, amount=0.25), O(stamp, text="RASMIY BAYONOT YO‘Q", t_in=0.5, y=540)], C["EUN"])
sc(313.7, BG, [O(constitution)], C["GFX"], sfx="whoosh")
sc(329.0, BG, [O(quote, text="Avgustdagi qonun kelajakdagi vorislikka tayyorgarlik bo‘lishi ehtimoli bor", author="International IDEA · Democracy Tracker, avgust 2026", t_in=0.5, size=58, maxw=1450, y=330),
               O(stamp, text="TAHLILIY BAHO — RASMIY POZITSIYA EMAS", t_in=11.6, y=860)], "MANBA: International IDEA · GRAFIKA: tahririyat")
# ---------------- 2029 ----------------
sc(335.6, V("mw5FanK-52k", 178.0), [O(tag, text="KEYINGI PARLAMENT SAYLOVI: 2029", t_in=0.3)], C["mw5"])
sc(342.7, P_("uzlidep_40467_5.jpg", (1.0, 1.15, (0.5, 0.45), (0.5, 0.45))), [O(darken, bottom=True), O(kinetic, lines=["Yangi rais uchun", "birinchi katta sinov"], y=730, size=78, colors=[WHITE, GOLD])], C["TGP"])
# ---------------- conclusion ----------------
sc(346.2, P_("uzlidep_40441_1.jpg", (1.15, 1.0, (0.5, 0.5), (0.5, 0.5))), [O(darken, amount=0.3), O(big_question, l1="XULOSA")], C["TGP"], sfx="whoosh")
sc(350.1, V("20hqmIZT_CU", 26.2, "vertical"), [O(kinetic, lines=["YANGI NOM", "YANGI DASTUR", "YANGI RAHBAR"], size=88, t_in=0.0, stagger=1.0, box=True)], C["VAQT"])
sc(355.9, P_("uzlidep_40449_0.jpg", (1.0, 1.12, (0.6, 0.4), (0.6, 0.35))), [O(lower_third, title="Saida Mirziyoyeva", sub="Eng nufuzli siyosatchilardan biri · Prezidentning qizi", t_in=0.4)], C["TGP"])
sc(361.7, P_("uzlidep_40467_8.jpg", (1.25, 1.0, (0.5, 0.5), (0.5, 0.5))), [O(darken, bottom=True), O(kinetic, lines=["Oqibatlarni vaqt va", "amaliy natijalar ko‘rsatadi"], y=760, size=66)], C["TGP"])
sc(369.0, V("yoyFpFC7YZ8", 48.0), [O(darken, bottom=True), O(kinetic, lines=["Oddiy odamlar hayotida", "haqiqiy o‘zgarish bo‘ladimi?"], y=740, size=72, colors=[WHITE, GOLD])], C["PARTY"])
sc(378.0, BG, [O(endcard)], "", tick=False, sfx="whoosh")
END = 378.0
