"""EDL asosida storyboard (timecode, kadr, manba) va YouTube tavsifi uchun manbalar ro'yxatini yozadi."""
from edl import S, END, SOURCES

REAL = {"m5y9NGAtQpE": "-5y9NGAtQpE"}  # lokal fayl nomi "-" bilan boshlanmasligi uchun o'zgartirilgan


def yid(v):
    return REAL.get(v, v)



def tc(t):
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


rows = ["# Storyboard — sahnalar, timecode va manbalar", "",
        "| # | Video vaqti | Davom. | Manba (YouTube ID) | Manbadagi vaqt | Tur | Grafika / effekt |",
        "|---|---|---|---|---|---|---|"]
for i, s in enumerate(S):
    t1 = S[i + 1]["t"] if i + 1 < len(S) else END
    g = ", ".join(n for n, _ in s["ov"]) or "—"
    fx = ", ".join(s["fx"])
    if fx:
        g += f" · SFX: {fx}"
    if s["speed"] != 1.0:
        g += f" · slow-mo {s['speed']}x"
    rows.append(f"| {i + 1} | {tc(s['t'])}–{tc(t1)} | {t1 - s['t']:.1f}s | [{yid(s['src'])}](https://www.youtube.com/watch?v={yid(s['src'])}&t={int(s['ss'])}s) | {tc(s['ss'])} | {s['kind']} | {g} |")
open("storyboard.md", "w").write("\n".join(rows) + "\n")

used = []
for s in S:
    if s["src"] not in used:
        used.append(s["src"])
desc = ["MANBALAR VA KREDITLAR", "",
        "Videoda yangilikni yoritish, sharhlash va tahlil qilish maqsadida quyidagi materiallardan qisqa parchalar ishlatilgan. Barcha huquqlar mualliflariga tegishli.", ""]
for v in used:
    short, title, author = SOURCES[v]
    desc.append(f"• {author} — “{title}” — https://www.youtube.com/watch?v={yid(v)}")
desc += ["", "Fon musiqasi va tovush effektlari: original, ushbu video uchun sintez qilingan.",
         "Grafikalar, hisob kartalari va match trekeri: original.",
         "Faktlar: FIDE (fide.com), Chess.com, ChessBase, Kun.uz, Daryo.uz xabarlari asosida."]
open("youtube_manbalar.txt", "w").write("\n".join(desc) + "\n")
print(len(S), "sahna,", len(used), "manba")
