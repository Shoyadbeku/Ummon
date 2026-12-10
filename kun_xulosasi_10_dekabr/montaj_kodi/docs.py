import json
from edl import S, LT, CARDS, CREDITS, YTID, END
yt = {}
for f in ["yt_q1.txt.json", "yt_q2.txt.json"]:
    for q, lst in json.load(open(f)).items():
        for v in lst: yt[v["id"]] = v
def tc(t): return f"{int(t//60):02d}:{t%60:05.2f}"
used = []
for s in S:
    if s[1] in CREDITS and s[1] not in used: used.append(s[1])
# --- storyboard
tr = json.load(open("../tr_._fw-medium.json"))
L = ["# Kun xulosasi — 10-dekabr, 2026: montaj storyboard va timecode ro‘yxati", "",
     "Format: 1920×1080, 25 fps, H.264 + AAC, davomiyligi " + tc(END) + ".", "",
     "| # | Vaqt | Kadr / material | Manba | In-point | Effekt |", "|---|---|---|---|---|---|"]
for i, s in enumerate(S):
    t1 = S[i+1][0] if i+1 < len(S) else END
    o = s[3]; eff = []
    if o.get("blur"): eff.append("xira fon + grafik karta")
    if o.get("fill"): eff.append("vertikal/inset kadr, xira fon")
    if o.get("crop"): eff.append("kesib olingan (PiP)")
    if o.get("z", 1) > 1: eff.append(f"zoom ×{o['z']}")
    if o.get("tag"): eff.append("belgi: " + o["tag"])
    card = [c for c in CARDS if c[0] <= s[0] < c[1]]
    if card: eff.append(f"karta: {card[0][2]}")
    if s[1].startswith("MAP:"):
        src, what, inn = "Natural Earth (public domain)", "Animatsiyali xarita: " + s[1][4:], "—"
    else:
        v = yt.get(YTID[s[1]], {}); src = CREDITS[s[1]]
        what = v.get("title", s[1]).replace('|','–')[:70]; inn = tc(s[2])
    L.append(f"| {i+1} | {tc(s[0])}–{tc(t1)} | {what} | {src} | {inn} | {', '.join(eff) or 'to‘g‘ridan-to‘g‘ri kesim'} |")
L += ["", "## Ekrandagi sarlavhalar (lower third)", "", "| Vaqt | Bo‘lim | Matn |", "|---|---|---|"]
L += [f"| {tc(a)}–{tc(b)} | {g} | {t} |" for a, b, g, t in LT]
L += ["", "## Audio transkripsiya (Whisper, avtomatik — tekshirilmagan xom matn)", ""]
L += [f"- `{tc(x['start'])}` {x['text'].strip()}" for x in tr]
open("../storyboard.md", "w").write("\n".join(L) + "\n")
# --- sources
M = ["# Ishlatilgan materiallar, manbalar va litsenziyalar", "",
     "Barcha videolavhalar YouTube’dan snapyt.app orqali yuklab olindi. Ularning litsenziyasi **tasdiqlanmagan**: bular telekanallar va mualliflarning mualliflik huquqi bilan himoyalangan materiallari, videoda faqat qisqa parchalar (odatda 2–5 soniya) jurnalistik sharh uchun ishlatilgan. Fair use avtomatik ruxsat emas.", "",
     "| Manba (kanal) | Video nomi | URL | Videoda ishlatilgan vaqt | Litsenziya |", "|---|---|---|---|---|"]
for c in used:
    v = yt.get(YTID[c], {}); times = []
    for i, s in enumerate(S):
        if s[1] == c:
            t1 = S[i+1][0] if i+1 < len(S) else END; times.append(f"{tc(s[0])}–{tc(t1)}")
    M.append(f"| {CREDITS[c]} | {v.get('title','').replace('|','–')[:80]} | https://www.youtube.com/watch?v={YTID[c]} | {', '.join(times)} | Tasdiqlanmagan (mualliflik huquqi egasiga tegishli) |")
M += ["| Natural Earth | 1:50m Admin 0 Countries (xaritalar) | https://www.naturalearthdata.com/ | Xaritalar | Public domain |",
      "| Musiqa va SFX | Kod yordamida sintez qilingan original fon musiqasi, whoosh/impact | — | Butun video | Original (uchinchi tomon huquqi yo‘q) |",
      "| Shriftlar | Inter (Rasmus Andersson) | https://rsms.me/inter/ | Barcha yozuvlar | SIL Open Font License 1.1 |"]
open("../manbalar.md", "w").write("\n".join(M) + "\n")
# --- youtube description
chapters = [(0, "Kirish"), (13.9, "Kun xulosasi"), (19.3, "Isroil: Knessetdagi ishonch ovozi"), (55.6, "Fors ko‘rfazi va Hormuz"),
            (104.1, "Husiylarning Riyodga hujumi"), (128.2, "Ukraina: muzokaralar va Taganrog"), (164.2, "AQSH: budjet muammosi"),
            (177.6, "Kolumbiya: Pastodagi terakt"), (193.0, "Shaxmat: Sindarov — Gukesh"), (213.4, "Yangi tariflar"),
            (232.0, "O‘zbekiston IDA donoriga aylanadi"), (247.5, "Fed stavkani oshirdi, neft narxi"), (285.5, "Nvidia va raqamli yevro"),
            (298.7, "Sport"), (316.9, "Xulosa")]
D = ["Kun xulosasi — 10-dekabr, 2026 | Isroil, Hormuz, Fed, Sindarov", "",
     "Kunning eng muhim xabarlari qisqacha: Isroilda hukumat almashish arafasida, Fors ko‘rfazida tanglik kuchaymoqda, AQSH Federal rezerv tizimi stavkani oshirdi, Javohir Sindarov esa jahon chempionligiga bir qadam yaqin.", "",
     "BO‘LIMLAR"] + [f"{int(t//60)}:{int(t%60):02d} {n}" for t, n in chapters] + ["",
     "MANBALAR VA KREDITLAR", "Videoda yangiliklarni yoritish va sharhlash maqsadida quyidagi manbalardan qisqa parchalar ishlatilgan:"]
for c in used:
    D.append(f"• {CREDITS[c]} — https://www.youtube.com/watch?v={YTID[c]}")
D += ["• Xaritalar: Natural Earth (public domain)", "• Fon musiqasi va ovoz effektlari: original", "",
      "Barcha materiallar mualliflik huquqi egalariga tegishli. Ushbu video yangilik va sharh maqsadida tayyorlangan.", "",
      "#yangiliklar #kunxulosasi #Sindarov #Isroil #Hormuz #Fed #Ozbekiston"]
open("../youtube_tavsif.txt", "w").write("\n".join(D) + "\n")
print(len(used), "sources")
