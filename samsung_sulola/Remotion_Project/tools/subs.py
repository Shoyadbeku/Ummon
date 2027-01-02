"""So'z vaqtlaridan (data/sentences.json) -> ../deliverables/Subtitles.srt va data/subs.ass (so'zma-so'z yonadigan).
python3 tools/subs.py ovoz16k.wav"""
import json, re, sys, wave, numpy as np
J = json.load(open('data/sentences.json')); OFF = 0.0
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768; sr = w.getframerate(); H = sr // 50
E = 20 * np.log10(np.sqrt((x[:len(x) // H * H].reshape(-1, H) ** 2).mean(1)) + 1e-5)  # 20 ms
SENT = []
for s in J:
    W = [[c.replace("'", '’') if 0 else c, a, b] for a, b, c in s['w']]
    # Diktor bu ikki gapni «ming to'qqiz yuz...» deb boshlaydi («Bir» yo'q)
    if s['i'] in (49, 58): W = W[1:]; W[0][0] = 'Ming'; W[0][1] = s['s']
    # ASR birinchi so'zni pauzaga cho'zib yuborgan bo'lsa — ovoz haqiqatan boshlangan joyga suramiz
    a, b = W[0][1], W[0][2]
    if b - a > .4:
        k0, k1 = int((a - .1) * 50), int((b - .3) * 50); k = k1
        while k > k0 and E[k - 1:k + 1].max() > -48: k -= 1
        W[0][1] = max(a, k / 50) if k > k0 else a
    SENT.append(W)
def split(s):
    """gapni <=42 belgili muvozanatli bo'laklarga bo'lish"""
    n = len(s); best = {0: (0, None)}; L = lambda i, j: len(' '.join(w[0] for w in s[i:j]))
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            l = L(i, j)
            if l > 42 and j - i > 1: break
            if i not in best: continue
            c = best[i][0] + 25 + ((l - 33) / 6) ** 2
            if j < n:
                a = s[j - 1][0]
                if a[-1] == ',': c -= 22
                elif a.lower() in ('bir', 'ikki', 'ming', 'yuz', 'bu', 'va', 'har', 'eng', 'juda', "to'qqiz", 'li', 'trillion', 'milliard', 'samsung', "yigirma", "to'qson", "o'n", 'o\'ttiz'): c += 60
                if s[j][1] - s[j - 1][2] > .35: c -= 12
            if j not in best or c < best[j][0]: best[j] = (c, i)
    o = []; j = n
    while j: i = best[j][1]; o.append(s[i:j]); j = i
    return o[::-1]
cues = [c for s in SENT for c in split(s)]; C = []
for i, c in enumerate(cues):
    nx = cues[i + 1][0][1] if i + 1 < len(cues) else 509.8
    a = max(0, c[0][1] - .04); b = min(max(c[-1][2] + .25, a + .9), nx - .05); C.append((a, b, c))
T = lambda c: ' '.join(w[0] for w in c)
f = lambda t: '%02d:%02d:%02d,%03d' % ((ms := round(t * 1000)) // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
open('../deliverables/Subtitles.srt', 'w').write('\n'.join(f"{i+1}\n{f(a)} --> {f(b)}\n{T(c)}\n" for i, (a, b, c) in enumerate(C)))
h = lambda t: '%d:%02d:%02d.%02d' % ((cs := round(t * 100)) // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Barlow Condensed,68,&H00FFFFFF,&H00D9B59A,&H00100B07,&H80000000,-1,0,0,0,100,100,0.6,0,1,4.5,2,2,60,60,112,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
for a, b, c in C:
    t = '{\\fad(70,50)\\fscx94\\fscy94\\t(0,110,\\fscx100\\fscy100)}'; p = a
    for i, (wd, s0, s1) in enumerate(c):
        n = c[i + 1][1] if i + 1 < len(c) else s1
        t += '{\\kf%d}%s%s' % (max(1, round((n - p) * 100)), wd, ' ' if i + 1 < len(c) else ''); p = n
    ev.append(f"Dialogue: 0,{h(a)},{h(b)},D,,0,0,0,,{t}\n")
open('data/subs.ass', 'w').write(head + ''.join(ev))
assert all(C[i][1] <= C[i + 1][0] + .001 for i in range(len(C) - 1)) and all(b > a for a, b, _ in C)
print(len(C), 'cue; eng uzun', max(len(T(c)) for *_, c in C), 'belgi; eng qisqa', round(min(b - a for a, b, _ in C), 2), 's; maks belgi/s', round(max(len(T(c)) / (b - a) for a, b, c in C), 1))
