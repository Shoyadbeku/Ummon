# So'zma-so'z subtitr (namunaviy videodagidek): Whisper so'z vaqtlari -> ASS fayl.
# Ishga tushirish: python3 -I subtitr.py words.json chiqish.ass
# words.json: [(start, end, token), ...] (faster-whisper, language="uz", word_timestamps=True)
import json, sys
w = json.load(open(sys.argv[1]))
# (token indekslari, to'g'ri yozilgan so'z) — Whisper tokenlari o'zbekchada buzilgan, qo'lda tuzatilgan
FIX = [((0,), "Agar"), ((1, 2), "kinoteatrda"), ((3,), "bir"), ((4,), "bola"), ((5, 6), "o'rindig'ingizni"), ((7,), "tinmay"),
       ((8, 9), "tepaversa,"), ((10,), "ko'pchilik"), ((11,), "undan"), ((12, 13), "muloyimlik"), ((14,), "bilan"),
       ((15,), "to'xtashini"), ((16,), "so'raydi."), ((17,), "Lekin"), ((18,), "sizda"), ((19,), "ijtimoiy"), ((20,), "xavotir"),
       ((21,), "bor."), ((22,), "Shuning"), ((23,), "uchun,"), ((24,), "hech"), ((25,), "narsa"), ((26,), "demasdan"),
       ((27,), "butun"), ((28,), "kino"), ((29, 30), "davomida"), ((31,), "bunga"), ((32,), "chidab"), ((33,), "o'tirasiz."),
       ((34,), "Va"), ((35,), "asl"), ((36,), "aybdorlar"), ((37,), "uning"), ((38,), "ota-onasi"), ((39,), "ekaniga"),
       ((40, 41), "o'zingizni"), ((42,), "ishontirasiz."), ((43,), "Shuning"), ((44,), "uchun,"), ((45,), "kino"),
       ((46, 47), "tugagach,"), ((48,), "ularning"), ((49,), "mashinasiga"), ((50,), "chiqasiz."), ((51,), "Keyin"),
       ((52,), "esa,"), ((53, 54, 55), "uylarigacha"), ((56,), "ortidan"), ((57, 58), "ergashib"), ((59,), "borasiz."),
       ((60,), "Ular"), ((61,), "uxlab"), ((62,), "qolganidan keyin,"), ((63, 64), "ikkalasini"), ((65,), "karavotga"),
       ((66,), "mahkam"), ((67,), "bog'lab qo'yasiz,"), ((68,), "karavot"), ((69,), "tagiga"), ((70,), "kirib olasiz,"),
       ((71,), "va"), ((72,), "tun"), ((73,), "bo'yi"), ((74,), "tepishni"), ((75,), "boshlaysiz.")]
assert sorted(i for ix, _ in FIX for i in ix) == list(range(len(w))), "FIX tokenlarga 1:1 mos emas"
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,40,40,640,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
items = [(w[ix[0]][0], w[ix[-1]][1], txt) for ix, txt in FIX]
for k, (a, b, txt) in enumerate(items):
    nxt = items[k + 1][0] if k + 1 < len(items) else b + 0.4
    end = min(nxt, max(b, a + 0.25)) if nxt - b < 0.6 else b + 0.2
    # kichik "pop" animatsiya (namunadagidek)
    ev.append(f"Dialogue: 0,{ts(a)},{ts(end)},W,,0,0,0,,{{\\fscx80\\fscy80\\t(0,80,\\fscx100\\fscy100)}}{txt}")
open(sys.argv[2], "w").write(hdr + "\n".join(ev) + "\n")
print(len(ev), "so'z")
