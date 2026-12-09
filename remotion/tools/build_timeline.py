"""
Builds src/data/timeline.json — the single source of truth shared by the
Remotion composition (picture) and the audio scripts (score, sfx, mix).

Edit decisions (shot list, typography, chapters, music arc, sound cues) live
here, keyed to narration time, so picture and sound stay frame-accurate.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from transcript_uz import TEXT  # noqa: E402

FPS = 30
NARR_LEN = 442.42          # seconds of the original narration
HOOK_CLIP = (290.46, 296.98)  # "Hukumat esa ularni «xalq dushmani»... Xalq esa ularga mehmon deya qaradi."
HOOK_AT = 0.9              # where the hook line starts in the final video
TITLE = (7.9, 13.6)
NS = 13.8                  # narration start in the final video
END_CARD = 6.5
DURATION = round(NS + NARR_LEN + END_CARD - 0.6, 2)


def A(n):
    """narration time -> absolute video time"""
    return round(n + NS, 3)


# ----------------------------------------------------------------------------
# Shot list (narration time). img, motion, transition-in, focus, fx
# ----------------------------------------------------------------------------
S = [
    # --- Intro: the familiar mahalla ------------------------------------------------
    (0.00, "001", "pushIn", "fade", (0.55, 0.5), ["lightSweep"]),
    (2.20, "002", "pushIn", "dissolve", (0.33, 0.5), []),
    (6.98, "003", "parallax", "dissolve", (0.45, 0.5), ["dust"]),
    (11.30, "004", "panRight", "dissolve", (0.6, 0.4), []),
    (17.30, "056", "drift", "fade", (0.5, 0.5), []),
    (21.34, "005", "pullOut", "blurZoom", (0.5, 0.4), []),
    (23.36, "010", "pushIn", "dissolve", (0.5, 0.45), ["fog"]),
    (25.60, "006", "pullOut", "dissolve", (0.6, 0.4), ["fog"]),
    (28.10, "007", "panLeft", "dissolve", (0.4, 0.4), []),
    (32.12, "022", "focusPull", "flash", (0.4, 0.4), []),
    (35.78, "008", "parallax", "whip", (0.3, 0.5), []),
    (39.40, "017", "pushIn", "dissolve", (0.45, 0.5), ["godRays", "dust"]),
    (42.56, "019", "drift", "dip", (0.75, 0.45), ["fog"]),
    (44.32, "009", "pushIn", "lightLeak", (0.4, 0.45), []),
    (48.92, "026", "panLeft", "dissolve", (0.5, 0.5), []),
    (53.24, "045", "pushIn", "dissolve", (0.4, 0.5), ["godRays"]),
    (56.60, "057", "parallax", "dissolve", (0.4, 0.55), []),
    (61.32, "052", "focusPull", "fade", (0.6, 0.4), ["lightSweep"]),
    # --- I. 1937 — the Far East --------------------------------------------------------
    (67.22, "011", "pushIn", "dip", (0.5, 0.5), ["fog"]),
    (74.88, "012", "panLeft", "dissolve", (0.5, 0.6), []),
    (81.20, "013", "drift", "dissolve", (0.6, 0.4), ["fog"]),
    (85.14, "014", "focusPull", "dissolve", (0.45, 0.55), ["dust"]),
    (90.14, "042", "pushIn", "dissolve", (0.5, 0.55), ["godRays"]),
    (95.92, "015", "pushIn", "flash", (0.45, 0.5), []),
    (101.16, "026", "pullOut", "dissolve", (0.5, 0.55), []),
    (106.12, "016", "panRight", "whip", (0.7, 0.55), []),
    (111.48, "019", "pushIn", "dip", (0.85, 0.45), []),
    (112.90, "017", "parallax", "dissolve", (0.45, 0.55), ["godRays", "dust"]),
    (120.02, "018", "focusPull", "dissolve", (0.4, 0.5), ["dust"]),
    (124.64, "020", "pushIn", "dissolve", (0.6, 0.35), []),
    (131.14, "032", "pullOut", "dissolve", (0.5, 0.5), ["fog"]),
    # --- II. 1944 — Crimea -------------------------------------------------------------
    (139.72, "021", "pushIn", "dip", (0.5, 0.5), ["fog"]),
    (145.86, "007", "pullOut", "dissolve", (0.3, 0.35), []),
    (149.98, "042", "tiltUp", "dissolve", (0.5, 0.5), []),
    (155.22, "022", "pushIn", "blurZoom", (0.4, 0.4), []),
    (157.54, "023", "panRight", "whip", (0.4, 0.5), ["embers"]),
    (163.36, "024", "pushIn", "dip", (0.75, 0.45), []),
    (171.24, "025", "parallax", "dissolve", (0.4, 0.45), []),
    (176.04, "015", "panLeft", "flash", (0.5, 0.5), []),
    (179.32, "034", "pushIn", "dissolve", (0.4, 0.5), []),
    (185.94, "036", "pullOut", "dissolve", (0.6, 0.5), []),
    (189.16, "027", "panRight", "dissolve", (0.4, 0.5), ["dust"]),
    (194.92, "028", "drift", "dissolve", (0.5, 0.5), ["dust"]),
    (197.76, "029", "pushIn", "dissolve", (0.25, 0.55), []),
    (204.04, "013", "pushIn", "dissolve", (0.6, 0.35), ["fog"]),
    (208.28, "030", "pullOut", "dissolve", (0.6, 0.25), []),
    (213.08, "031", "pushIn", "dissolve", (0.45, 0.55), ["godRays"]),
    (218.94, "031", "focusPull", "dissolve", (0.38, 0.6), []),
    (223.44, "032", "pushIn", "dip", (0.5, 0.5), []),
    (226.90, "033", "panLeft", "dissolve", (0.4, 0.6), ["fog"]),
    (238.22, "021", "pullOut", "dissolve", (0.5, 0.6), []),
    (241.36, "035", "panRight", "dissolve", (0.5, 0.6), []),
    (247.06, "036", "pushIn", "dissolve", (0.75, 0.45), []),
    # --- III. Mehr — who met them -----------------------------------------------------
    (254.30, "005", "drift", "dip", (0.5, 0.5), []),
    (256.32, "040", "pushIn", "lightLeak", (0.55, 0.45), []),
    (259.74, "023", "pushIn", "dissolve", (0.5, 0.45), []),
    (263.08, "037", "parallax", "dissolve", (0.3, 0.5), []),
    (265.98, "038", "panLeft", "dissolve", (0.5, 0.6), []),
    (269.96, "039", "focusPull", "dissolve", (0.6, 0.6), ["godRays"]),
    (272.26, "046", "pushIn", "dissolve", (0.5, 0.45), ["dust"]),
    (277.42, "040", "parallax", "dissolve", (0.6, 0.5), []),
    (280.68, "043", "pushIn", "dissolve", (0.5, 0.45), []),
    (285.20, "048", "panRight", "dissolve", (0.5, 0.5), []),
    (287.90, "041", "parallax", "dissolve", (0.45, 0.55), []),
    (290.50, "029", "pushIn", "dissolve", (0.22, 0.5), []),
    (294.24, "054", "pushIn", "lightLeak", (0.5, 0.4), ["lightSweep"]),
    # --- IV. Silence ------------------------------------------------------------------
    (297.52, "044", "drift", "dip", (0.5, 0.5), ["godRays", "dust"]),
    (302.66, "045", "tiltUp", "dissolve", (0.5, 0.5), []),
    (305.94, "014", "pushIn", "dissolve", (0.5, 0.5), []),
    (311.98, "022", "focusPull", "dissolve", (0.45, 0.5), []),
    (314.26, "046", "pullOut", "dissolve", (0.4, 0.45), []),
    (317.72, "020", "pushIn", "dissolve", (0.6, 0.4), []),
    (319.78, "058", "focusPull", "dissolve", (0.5, 0.5), ["dust"]),
    (327.26, "034", "panRight", "dissolve", (0.5, 0.5), []),
    (333.80, "007", "pushIn", "dissolve", (0.5, 0.45), []),
    (335.80, "049", "panLeft", "dissolve", (0.5, 0.5), []),
    (342.46, "050", "pullOut", "dissolve", (0.5, 0.45), []),
    (346.22, "047", "parallax", "dissolve", (0.5, 0.5), []),
    (352.48, "056", "pushIn", "dissolve", (0.5, 0.5), []),
    # --- V. The monument --------------------------------------------------------------
    (356.30, "060", "pushIn", "dip", (0.6, 0.45), []),
    (360.72, "051", "panRight", "dissolve", (0.5, 0.45), []),
    (363.56, "052", "pushIn", "lightLeak", (0.62, 0.4), ["lightSweep"]),
    (369.72, "053", "parallax", "dissolve", (0.45, 0.45), []),
    (378.56, "052", "tiltUp", "dissolve", (0.6, 0.3), ["lightSweep"]),
    (387.50, "054", "pushIn", "dissolve", (0.5, 0.4), []),
    (390.96, "055", "panLeft", "dissolve", (0.5, 0.5), []),
    (394.70, "003", "pushIn", "dissolve", (0.5, 0.5), []),
        (400.42, "048", "pushIn", "lightLeak", (0.5, 0.5), []),
    # --- Call to action & farewell ----------------------------------------------------
    (406.86, "057", "drift", "dissolve", (0.5, 0.5), []),
    (411.76, "004", "pushIn", "dissolve", (0.5, 0.4), []),
    (414.58, "046", "pushIn", "dissolve", (0.6, 0.45), []),
    (418.80, "009", "parallax", "dissolve", (0.45, 0.5), []),
    (422.82, "059", "pushIn", "dissolve", (0.5, 0.55), []),
    (426.30, "045", "drift", "dissolve", (0.5, 0.5), []),
    (431.48, "050", "panRight", "dissolve", (0.5, 0.45), []),
    (435.70, "056", "drift", "dissolve", (0.5, 0.5), []),
    (439.90, "060", "pullOut", "dissolve", (0.6, 0.45), ["lightSweep"]),
]

TRANS_DUR = {"cut": 0, "fade": 1.0, "dissolve": 0.8, "blurZoom": 0.6, "whip": 0.45,
             "flash": 0.35, "dip": 1.2, "lightLeak": 1.2, "wipe": 0.8, "iris": 0.9}

# Hook (absolute time): cold open on the strongest line of the film
HOOK_SHOTS = [
    (0.00, "029", "pushIn", "fade", (0.2, 0.5), []),
    (2.45, "022", "pushIn", "flash", (0.4, 0.4), []),
    (4.55, "040", "pushIn", "lightLeak", (0.55, 0.45), []),
    (6.30, "009", "pushIn", "dissolve", (0.4, 0.45), []),
    (TITLE[0], "010", "pullOut", "dip", (0.5, 0.45), ["fog", "lightSweep"]),
]


def build_shots():
    shots = []
    for t, img, motion, trans, focus, fx in HOOK_SHOTS:
        shots.append(dict(start=t, img=f"image_{img}", motion=motion, trans=trans, focus=list(focus), fx=fx))
    for t, img, motion, trans, focus, fx in S:
        shots.append(dict(start=A(t), img=f"image_{img}", motion=motion, trans=trans, focus=list(focus), fx=fx))
    # the first narration shot comes out of the title
    for i, s in enumerate(shots):
        s["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else DURATION
        s["transDur"] = TRANS_DUR[s["trans"]]
        dur = s["end"] - s["start"]
        # long holds get a stronger move; very short shots a gentler one
        s["strength"] = round(min(1.4, max(0.6, dur / 5.0)), 2)
    return shots


# ----------------------------------------------------------------------------
# Captions: proof-read words timed from Whisper word timestamps
# ----------------------------------------------------------------------------
def align(text, wwords):
    """Map proof-read words onto Whisper's word timings by character position."""
    words = text.split()
    if not words:
        return []
    if len(words) == len(wwords):
        return [dict(w=w, s=round(x["s"], 3), e=round(x["e"], 3)) for w, x in zip(words, wwords)]
    # piecewise-linear char-fraction -> time from whisper words
    total = sum(len(x["w"].strip()) for x in wwords) or 1
    pts = [(0.0, wwords[0]["s"])]
    c = 0
    for x in wwords:
        c += len(x["w"].strip())
        pts.append((c / total, x["e"]))

    def tmap(f):
        for (f0, t0), (f1, t1) in zip(pts, pts[1:]):
            if f <= f1:
                return t0 + (t1 - t0) * ((f - f0) / (f1 - f0) if f1 > f0 else 0)
        return pts[-1][1]

    tot2 = sum(len(w) for w in words)
    out, c = [], 0
    for w in words:
        a = c / tot2
        c += len(w)
        b = c / tot2
        out.append(dict(w=w, s=round(tmap(a), 3), e=round(tmap(b), 3)))
    return out


def split_lines(words, max_chars=46):
    """Balanced caption lines: as few lines as fit, with similar lengths."""
    import math
    full = " ".join(x["w"] for x in words)
    n = max(1, math.ceil(len(full) / max_chars))
    target = len(full) / n
    lines, cur, acc = [], [], 0
    for w in words:
        cur.append(w)
        acc += len(w["w"]) + 1
        if len(lines) < n - 1 and acc >= target * (len(lines) + 1) - 3:
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    return lines


def build_captions(ws):
    segs = []
    i = 0
    while i < len(ws):
        text = TEXT[i]
        wwords = list(ws[i]["words"])
        j = i + 1
        while j < len(ws) and TEXT[j] == "":
            wwords += ws[j]["words"]
            j += 1
        segs.append((text, wwords))
        i = j
    lines = []
    for text, wwords in segs:
        words = align(text, wwords)
        for ln in split_lines(words):
            lines.append(dict(start=ln[0]["s"], end=ln[-1]["e"], words=ln))
    # shift to absolute & make lines contiguous-safe
    for ln in lines:
        ln["start"] = A(ln["start"])
        ln["end"] = A(ln["end"])
        for w in ln["words"]:
            w["s"] = A(w["s"])
            w["e"] = A(w["e"])
    for a, b in zip(lines, lines[1:]):
        a["end"] = min(a["end"], b["start"] - 0.02)
    return lines


def hook_captions(ws):
    out = []
    for idx in (81, 82):
        for ln in split_lines(align(TEXT[idx], ws[idx]["words"])):
            for w in ln:
                w["s"] = round(w["s"] - HOOK_CLIP[0] + HOOK_AT, 3)
                w["e"] = round(w["e"] - HOOK_CLIP[0] + HOOK_AT, 3)
            out.append(dict(start=ln[0]["s"], end=ln[-1]["e"], words=ln))
    return out


# ----------------------------------------------------------------------------
# Typography, chapters, lower thirds (narration time)
# ----------------------------------------------------------------------------
K = [
    # (start, end, text, style, sub)
    (17.6, 21.0, "Biz bunga o‘rganib qolganmiz", "side", None),
    (23.4, 25.5, "Qayerdan kelgan?", "big", None),
    (32.3, 35.6, "O‘z xohishi bilan emas", "side", None),
    (44.4, 48.6, "Bobolarimiz kutib olgan", "big", None),
    (69.3, 72.6, "1937", "number", "Uzoq Sharq"),
    (90.4, 94.7, "Shubhaning o‘zi yetarli edi", "quote", None),
    (97.0, 101.0, "172 000", "number", "koreys · poyezdlarga"),
    (106.4, 111.2, "6 000 km", "big", "Qozog‘iston va O‘zbekistonga"),
    (135.4, 139.6, "16 000 — 50 000", "big", "halok bo‘lganlar · tarixchilar baholari"),
    (142.1, 145.6, "1944", "number", "Qrim"),
    (155.25, 157.4, "BUTUN BIR XALQ", "stamp", None),
    (163.4, 166.3, "18-may, 1944", "big", "tong sahar"),
    (171.5, 175.4, "Bir necha daqiqa", "side", "yig‘inish uchun"),
    (176.3, 179.2, "200 000", "number", "kishi · uch kun ichida"),
    (189.4, 194.6, "150 000+", "number", "qrim-tatar · 1944-yil yozi"),
    (198.0, 201.1, "«Maxsus ko‘chmanchilar»", "side", None),
    (216.5, 222.8, "Bezgak", "side", "kasallanish va o‘limning asosiy sabablaridan biri"),
    (227.0, 233.8, "90 000+", "number", "mesxeti turklari · Gruziyadan"),
    (256.4, 259.6, "Kim kutib oldi?", "big", None),
    (269.96, 272.2, "Non — kartochka bilan", "side", None),
    (280.8, 285.0, "Bir burda non. Bir piyola qatiq.", "quote", None),
    (291.4, 294.1, "XALQ DUSHMANI", "stamp", None),
    (294.6, 297.4, "Mehmon", "big", "xalq esa shunday qaradi"),
    (299.4, 302.5, "Nega maktabda o‘qimaganmiz?", "big", None),
    (317.8, 319.6, "Chunki qo‘rqishgan", "side", None),
    (348.7, 352.3, "170 000+", "number", "koreys · bugun O‘zbekistonda"),
    (364.0, 369.4, "80 yil", "big", "ko‘chirilganiga"),
    (380.4, 387.4, "Rahmat, bizni och qoldirmadingiz", "quote", None),
    (403.9, 406.7, "O‘zbek xalqining katta yuragi", "big", None),
]
CH = [
    (67.22, 69.25, "I", "Uzoq Sharq"),
    (139.72, 142.05, "II", "Qrim"),
    (254.3, 256.25, "III", "Mehr"),
    (297.52, 299.3, "IV", "Sukut"),
    (356.3, 360.3, "V", "Yodgorlik"),
]
LT = [
    (71.1, 75.0, "Vladivostok atrofi", "Sovet Ittifoqining Uzoq Sharqi"),
    (146.0, 149.8, "Qrim yarimoroli", "Qora dengiz bo‘yi · 1944"),
    (201.4, 207.9, "Komendatura", "muntazam ro‘yxatdan o‘tish shart"),
    (234.2, 237.8, "Mesxeti turklari", "1944-yil noyabr"),
    (241.6, 246.6, "Volgabo‘yi nemislari", "Markaziy Osiyoga ko‘chirildi"),
    (360.9, 363.4, "Koreys bog‘i", "Toshkent"),
    (369.9, 377.8, "Minnatdorchilik yodgorligi", "koreys xalqidan o‘zbek xalqiga"),
]

# Music arc (narration time): mood + intensity
MUSIC = [
    (0, 35.78, "warm", 0.4), (35.78, 67.22, "dark", 0.6), (67.22, 81.2, "dark", 0.4),
    (81.2, 111.48, "tension", 0.75), (111.48, 139.72, "dark", 0.7), (139.72, 163.36, "tension", 0.7),
    (163.36, 194.92, "tension", 0.9), (194.92, 254.3, "dark", 0.6), (254.3, 272.26, "dark", 0.45),
    (272.26, 297.52, "warm", 0.7), (297.52, 327.26, "dark", 0.5), (327.26, 356.3, "warm", 0.55),
    (356.3, 390.96, "hope", 0.75), (390.96, 406.86, "hope", 0.9), (406.86, NARR_LEN + 10, "warm", 0.5),
]


def build():
    ws = json.load(open(os.path.join(HERE, "transcript_whisper.json")))
    shots = build_shots()
    caps = hook_captions(ws) + build_captions(ws)
    kin = [dict(start=2.5, end=4.5, text="XALQ DUSHMANI", style="stamp"),
           dict(start=4.75, end=7.75, text="Mehmon", style="big", sub="xalq esa shunday qaradi")]
    kin += [dict(start=A(a), end=A(b), text=t, style=st, **({"sub": sub} if sub else {})) for a, b, t, st, sub in K]
    chapters = [dict(start=A(a), end=A(b), num=n, title=t) for a, b, n, t in CH]
    lts = [dict(start=A(a), end=A(b), title=t, sub=s) for a, b, t, s in LT]

    music = [dict(start=0, end=TITLE[0], mood="tension", intensity=0.85),
             dict(start=TITLE[0], end=NS, mood="dark", intensity=0.65)]
    music += [dict(start=A(a), end=min(A(b), DURATION + 3), mood=m, intensity=i) for a, b, m, i in MUSIC]

    sfx = [dict(t=HOOK_AT - 0.1, type="riser", gain=0.35), dict(t=2.45, type="impact", gain=0.8),
           dict(t=4.55, type="swell", gain=0.35), dict(t=TITLE[0], type="boom", gain=0.9),
           dict(t=TITLE[0], type="riser", gain=0.45), dict(t=TITLE[0] + 0.9, type="shimmer", gain=0.4)]
    for s in shots:
        if s["start"] < TITLE[0] + 0.1:
            continue
        if s["trans"] == "whip":
            sfx.append(dict(t=s["start"] - 0.35, type="whoosh", gain=0.55))
        elif s["trans"] == "flash":
            sfx.append(dict(t=s["start"], type="impact", gain=0.6))
        elif s["trans"] == "blurZoom":
            sfx.append(dict(t=s["start"] - 0.3, type="whoosh", gain=0.35))
        elif s["trans"] == "lightLeak":
            sfx.append(dict(t=s["start"] - 0.4, type="swell", gain=0.3))
    for c in chapters:
        sfx += [dict(t=c["start"], type="riser", gain=0.3), dict(t=c["start"], type="boom", gain=0.75)]
    for k in kin:
        if k["style"] == "number":
            sfx.append(dict(t=k["start"], type="impact", gain=0.45))
        elif k["style"] == "stamp":
            sfx.append(dict(t=k["start"] + 0.2, type="impact", gain=0.7))
        elif k["style"] in ("big", "quote"):
            sfx.append(dict(t=k["start"], type="whoosh", gain=0.18))
    for l in lts:
        sfx.append(dict(t=l["start"] + 0.1, type="shimmer", gain=0.18))
    end_start = A(NARR_LEN) - 0.6
    sfx.append(dict(t=end_start + 0.2, type="shimmer", gain=0.35))

    tl = dict(
        fps=FPS, width=1920, height=1080, duration=DURATION, narrationStart=NS,
        audio="audio/mix.wav",
        audioPlan=dict(hookClip=list(HOOK_CLIP), hookAt=HOOK_AT),
        shots=shots, captions=caps, kinetic=kin, chapters=chapters, lowerThirds=lts,
        hook=dict(start=0, end=TITLE[0]),
        title=dict(start=TITLE[0] + 0.3, end=TITLE[1], kicker="Hujjatli film", text="Surgun va Mehr",
                   sub="O‘zbekiston bag‘riga olgan xalqlar haqida"),
        ending=dict(start=end_start, end=DURATION, text="Surgun va Mehr",
                    sub="Bobolarimizning mehri — bizning merosimiz"),
        letterbox=[dict(start=0, end=TITLE[1] + 0.4), dict(start=end_start - 1.0, end=DURATION + 1)],
        flashes=[TITLE[0] - 0.05],
        music=music, sfx=sorted(sfx, key=lambda e: e["t"]),
    )
    out = os.path.join(HERE, "..", "src", "data", "timeline.json")
    json.dump(tl, open(out, "w"), ensure_ascii=False, indent=1)
    used = sorted({s["img"] for s in shots})
    print(f"duration {DURATION}s, {len(shots)} shots, {len(used)} unique images, {len(caps)} caption lines")
    missing = [f"image_{i:03d}" for i in range(1, 61) if f"image_{i:03d}" not in used]
    print("unused:", missing)
    short = [(s['img'], round(s['end'] - s['start'], 2)) for s in shots if s['end'] - s['start'] < 1.2]
    print("very short shots:", short)


if __name__ == "__main__":
    build()
