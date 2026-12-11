"""Barcha grafikalarni PNG qilib chiqaradi: python3 make_gfx.py <papka>"""
import os
import sys
import gfx as g
from edl import SOURCES

out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def save(name, im):
    im.save(os.path.join(out, name + ".png"))


GOLD, WHITE, RED = g.GOLD, g.WHITE, g.RED
items = {
    "bug": g.bug(),
    "hl_champion": g.headline(["19-MUTLAQ", "JAHON CHEMPIONI"], "OʻZBEKISTONLIK", size=120),
    "hl_title": g.headline(["JENEVA 2026:", "TOJ SARI YOʻL"], "24-noyabr — 10-dekabr · 13 partiya", size=118),
    "hl_crown": g.headline(["JAHON TOJI —", "OʻZBEKISTONDA"], size=120),
    "lt_sindarov_champ": g.lower_third("JAVOHIR SINDAROV", "19-mutlaq jahon chempioni · Oʻzbekiston", g.GOLD),
    "lt_sindarov": g.lower_third("JAVOHIR SINDAROV", "Daʼvogar · Oʻzbekiston · 21 yosh"),
    "lt_gukesh": g.lower_third("GUKESH DOMMARAJU", "Amaldagi jahon chempioni · Hindiston"),
    "lt_president": g.lower_third("SHAVKAT MIRZIYOYEV", "Oʻzbekiston Respublikasi Prezidenti"),
    "vs": g.vs_card(),
    "ar_singapore": g.archive("Singapur, 2024 · Gukesh jahon chempioni boʻlgan lahza"),
    "ar_2018": g.archive("2018 · 12 yoshli Javohir Sindarov"),
    "ar_chennai": g.archive("Chennay, 2022 · 44-Shaxmat olimpiadasi"),
    "ar_goa": g.archive("Goa, 2025 · Jahon kubogi finali"),
    "ar_cand": g.archive("Kipr, aprel 2026 · Nomzodlar turniri"),
    "is_18": g.info_strip("18 YOSHDA CHEMPION", "Tarixdagi eng yosh mutlaq jahon chempioni"),
    "is_record": g.info_strip("REKORD NATIJA", "Hozirgi format boʻyicha"),
    "is_68": g.info_strip("68-YURISH · DURANG", "5 soatdan ortiq davom etgan partiya"),
    "is_second": g.info_strip("TARIXDAGI 2-ENG YOSH", "mutlaq jahon chempioni (Gukeshdan keyin)"),
    "is_order": g.info_strip("“BUYUK XIZMATLARI UCHUN”", "ordeni bilan mukofotlandi"),
    "is_closing": g.info_strip("12-DEKABR · JENEVA", "Yakuniy rasmiy marosim"),
    "tl_0": g.timeline_card("4,5 YOSH", "Bobosi Komil Sindarov shaxmatni oʻrgatadi", 0),
    "tl_1": g.timeline_card("2018", "12 yoshida grossmeyster", 1),
    "tl_2": g.timeline_card("2022", "Terma jamoa bilan Olimpiada oltini", 2),
    "tl_3": g.timeline_card("2025", "Tarixdagi eng yosh Jahon kubogi gʻolibi", 3),
    "tag_cand": g.tag("NOMZODLAR TURNIRI", "Kipr · aprel 2026"),
    "st_cand": g.stat_card([("10", "OCHKO", GOLD), ("14", "PARTIYADAN", (190, 198, 212))]),
    "tag_geneva": g.tag("JENEVA", "Match boshlandi · 24-noyabr 2026"),
    "tag_g5": g.tag("5-PARTIYA", "Birinchi gʻalaba"),
    "tag_g6": g.tag("6-PARTIYA", "Qora donalar · sifat qurbonligi"),
    "tag_g11": g.tag("11-PARTIYA", "Chempion javob qaytardi"),
    "tag_g12": g.tag("12-PARTIYA", "8-dekabr · Javohirning tugʻilgan kuni"),
    "tag_g13": g.tag("13-PARTIYA", "Durang yetarli edi"),
    "tag_press": g.tag("MATBUOT ANJUMANI", "Gukesh avval raqibini tabrikladi"),
    "tr_0": g.tracker(0, "MATCH: 14 PARTIYA REJALASHTIRILGAN"),
    "tr_4": g.tracker(4, "DASTLABKI 4 PARTIYA — DURANG"),
    "tr_10": g.tracker(10, "7–10-PARTIYALAR — YANA DURANG"),
    "tr_13": g.tracker(13, "MATCH YAKUNLANDI · 13 PARTIYA", highlight=13),
    "sb_4_2": g.scoreboard(4, 2, "6-PARTIYADAN KEYIN"),
    "sb_6_5": g.scoreboard(6, 5, "11-PARTIYADAN KEYIN"),
    "sb_7_5": g.scoreboard(7, 5, "12-PARTIYADAN KEYIN"),
    "sb_final": g.scoreboard("7½", "5½", "YAKUNIY HISOB", final=True),
    "st_wdl": g.stat_card([("3", "GʻALABA", (40, 190, 90)), ("9", "DURANG", (190, 198, 212)), ("1", "MAGʻLUBIYAT", (235, 60, 60))]),
    "st_age": g.stat_card([("21", "YOSH", GOLD), ("2", "KUN", GOLD)]),
    "clock40": g.think_clock(),
    "q_card": g.question_card(),
    "poll_1": g.poll_option("1", "5-PARTIYA", "Birinchi gʻalaba"),
    "poll_2": g.poll_option("2", "12-PARTIYA", "Tugʻilgan kundagi zarba"),
    "poll_3": g.poll_option("3", "13-PARTIYA", "Soʻnggi partiyadagi temirdek himoya"),
    "cm_card": g.comment_card(),
    "end_card": g.end_card(),
}
for k, im in items.items():
    save(k, im)
for vid, (txt, _, _) in SOURCES.items():
    save("cr_" + vid, g.credit(txt))
print(len(items) + len(SOURCES), "PNG")
