# "Qoshiq va orbitadagi uy" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 30.9 s: 28.4 s video + logo).
# Voqea kadrlari sahnadan olinadi (qoshiq.py EVENTS=... json). Yordamchi funksiyalar qarsak/sfx.py dan.
# sfx.py <chiqish.wav> <events.json>
import sys, wave, json
import numpy as np

SR = 48000
rng = np.random.default_rng(43)
EV = json.load(open(sys.argv[2]))
SHOTS = EV["shots"]; S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else EV["end"])
def T(frame): return (frame - 1) / 24.0
DUR = T(EV["end"] + 1) + 2.5
out = np.zeros(int(SR * DUR))

def t_(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, decay=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / decay)
def lp(x, fc, n=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 2) ** (n / 2), len(x))
def hp(x, fc): return x - lp(x, fc, 1)
def bp(x, lo, hi): return hp(lp(x, hi, 2), lo)
def add(at, x, gain=1.0):
    i = int(at * SR); j = min(len(out), i + len(x))
    if i < 0: x = x[-i:]; i = 0
    if j > i: out[i:j] += gain * x[: j - i]
def noise(d): return rng.standard_normal(int(SR * d))
def fade(x, a=0.05, b=0.2):
    n = len(x); e = np.ones(n); na, nb = min(n, int(a * SR)), min(n, int(b * SR))
    e[:na] = np.linspace(0, 1, na); e[n - nb:] = np.linspace(1, 0, nb); return x * e
def norm(x): return x / (np.abs(x).max() + 1e-9)
def thud(f=60, d=0.8, decay=0.25):
    t = t_(d); sweep = f * (1 + 1.5 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(sweep) / SR) * env(len(t), 0.002, decay) + 0.3 * lp(noise(d), 400) * env(len(t), 0.002, 0.05)
def whoosh(d=0.7, fc=1400, peak=0.7):
    n = noise(d); t = t_(d); shape = np.exp(-((t / d - peak) ** 2) / 0.03)
    return hp(lp(n, fc, 2), fc * 0.25) * shape
def shimmer(d=1.6):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / (0.3 + 0.1 * k)) for k, f in enumerate((1568, 2093, 2637, 3136)))
    return x * 0.25 * np.minimum(1, t / 0.01)
def clink():
    t = t_(0.6); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.1) for f in (1850, 3100, 4700)) / 3 * np.minimum(1, t / 0.001)

# ---------------- tovushlar ----------------
def boil(d, rate=60, gain_curve=None):
    """qaynash: past g'uvillash + tasodifiy pufak "pop"lari"""
    x = 0.4 * bp(noise(d), 80, 400)
    n = int(rate * d)
    for _ in range(n):
        i = int(rng.uniform(0, d - 0.05) * SR); m = int(SR * 0.03)
        f0 = rng.uniform(300, 1200); tt = np.arange(m) / SR
        x[i:i + m] += np.sin(2 * np.pi * f0 * (1 + 3 * tt / 0.03) * tt) * np.exp(-tt / 0.006) * rng.uniform(0.3, 1.0)
    if gain_curve is not None: x *= gain_curve(t_(d) / d)
    return fade(x, 0.05, 0.1)
def flame(d): return fade(bp(noise(d), 1500, 6000) * 0.25 + bp(noise(d), 100, 300) * 0.2, 0.05, 0.05)
def tock():
    t = t_(0.25); return (np.sin(2 * np.pi * 420 * t) * 0.7 + np.sin(2 * np.pi * 960 * t) * 0.4) * np.exp(-t / 0.035) + 0.3 * bp(noise(0.25), 800, 3000) * env(len(t), 0.001, 0.01)
def rain(d, lo=900, hi=9000):
    x = bp(noise(d), lo, hi) * 0.7 + bp(noise(d), 150, 600) * 0.4
    # alohida tomchi chirsillashi
    for _ in range(int(d * 120)):
        i = int(rng.uniform(0, d - 0.01) * SR); m = int(SR * 0.006)
        x[i:i + m] += bp(rng.standard_normal(m + 64), 2000, 8000)[:m] * rng.uniform(0.2, 0.8)
    return fade(x, 0.15, 0.15)
def thunder(d=3.0):
    t = t_(d); crack = bp(noise(d), 600, 5000) * env(len(t), 0.002, 0.12)
    rumble = lp(noise(d), 120, 3) * (np.minimum(1, t / 0.15) * np.exp(-t / 1.1)) * 12
    return norm(crack * 0.8 + rumble)
def splash(d=1.2, big=1.0):
    t = t_(d)
    x = bp(noise(d), 300, 6000) * env(len(t), 0.003, 0.25 * big) + 0.6 * lp(noise(d), 500) * env(len(t), 0.005, 0.4 * big)
    for _ in range(int(40 * big)):
        i = int(rng.uniform(0.05, d * 0.8) * SR); m = int(SR * 0.02)
        f0 = rng.uniform(600, 2000); tt = np.arange(m) / SR
        x[i:i + m] += 0.3 * np.sin(2 * np.pi * f0 * (1 + 2 * tt / 0.02) * tt) * np.exp(-tt / 0.006)
    return norm(x)
def creak(d=0.8, f0=180):
    t = t_(d); f = f0 * (1 + 0.3 * np.sin(2 * np.pi * 1.3 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * (np.sin(2 * np.pi * 37 * t) > 0.2)
    return fade(bp(x, 300, 2500) * 0.4, 0.05, 0.2)
def rumble_rise(d):
    t = t_(d); f = 40 + 50 * (t / d) ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR
    return fade(norm(np.sin(ph) * 0.6 + lp(noise(d), 250) * 0.5 + bp(noise(d), 300, 1500) * 0.15 * (t / d)), 0.3, 0.3)
def jet(d):
    t = t_(d); x = bp(noise(d), 400, 4000) * (0.2 + 0.8 * (t / d) ** 2)
    f = 220 + 160 * (t / d); x += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d)
    return fade(x, 0.2, 0.02)
def underwater(d):
    t = t_(d); x = lp(noise(d), 300, 3) * 6 + 0.3 * np.sin(2 * np.pi * 55 * t)
    for _ in range(int(d * 18)):
        i = int(rng.uniform(0, d - 0.05) * SR); m = int(SR * 0.05); tt = np.arange(m) / SR
        f0 = rng.uniform(250, 700)
        x[i:i + m] += 0.6 * np.sin(2 * np.pi * f0 * (1 + 4 * tt / 0.05) * tt) * np.exp(-tt / 0.015)
    return fade(norm(x), 0.05, 0.2)
def space_hum(d):
    t = t_(d); return fade(0.5 * np.sin(2 * np.pi * 60 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) + 0.3 * bp(noise(d), 100, 400), 0.3, 0.3)
def beep(f0=1800, n=2):
    x = np.zeros(int(SR * 0.4))
    for k in range(n):
        tt = t_(0.07); s = np.sin(2 * np.pi * f0 * tt) * np.minimum(1, tt / 0.005) * np.minimum(1, (0.07 - tt) / 0.005)
        i = int(k * 0.13 * SR); x[i:i + len(s)] += s
    return x * 0.4
def swish(d=0.4):
    t = t_(d); shape = np.exp(-((t / d - 0.45) ** 2) / 0.012)
    return bp(noise(d), 1200, 7000) * shape
def reel(d, rate=28):
    x = np.zeros(int(SR * d))
    for k in range(int(d * rate)):
        i = int(k / rate * SR); m = int(SR * 0.01); tt = np.arange(m) / SR
        x[i:i + m] += np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt / 0.002)
    return x * 0.5 + bp(noise(d), 2000, 6000) * 0.08
def ground_crack(d=2.4):
    t = t_(d)
    x = lp(noise(d), 160, 3) * 10 * (np.minimum(1, t / 0.05) * np.exp(-t / 0.9))
    for _ in range(25):                          # tuproq/yog'och sinishi
        i = int(rng.uniform(0, d * 0.7) * SR); m = int(SR * 0.04)
        x[i:i + m] += bp(rng.standard_normal(m + 64), 300, 3000)[:m] * np.exp(-np.arange(m) / SR / 0.01) * rng.uniform(0.3, 1)
    return norm(x)
def wind(d):
    t = t_(d); return fade(bp(noise(d), 200, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t)), 0.2, 0.3)

# ---------------- voqealar ----------------
# kesishlarda whoosh
for f, n in SHOTS[1:]:
    add(T(f) - 0.2, whoosh(0.36, 2600, 0.55), 0.22)
# 1-2 oshxona: qaynash (toshay deydi), gaz olovi, qoshiq "taq", ko'pik pasayadi
k0, k1 = S["boil"][0], S["spoon"][1]
dk = T(k1 + 1)
ls = T(EV["spoon_land"])
add(0, flame(dk), 0.18)
add(0, boil(dk, 90, lambda u: np.where(u < ls / dk, 0.5 + 0.7 * u / (ls / dk), np.maximum(0.35, 1.2 - 2.4 * (u - ls / dk)))), 0.42)
add(0.0, whoosh(0.5, 1800, 0.4), 0.3)                              # crash zoom
add(ls, tock(), 0.55); add(ls + 0.02, bp(noise(0.6), 2000, 8000) * env(int(SR * 0.6), 0.01, 0.2), 0.12)
# 3-6 jala (chaqmoqlar), tom ustidagi qoshiq zarbi
r0 = T(S["storm"][0]); r1 = T(S["roof"][1] + 1)
add(r0, rain(r1 - r0 + 0.2), 0.32)
for fl in EV["flashes"]:
    add(T(fl + 1), thunder(3.2 if fl < 600 else 2.0), 0.75)
rl = T(EV["roof_land"])
add(rl - 0.9, whoosh(0.95, 900, 0.9), 0.4)
add(rl, thud(38, 1.6, 0.5), 1.0); add(rl + 0.02, splash(1.0, 0.8), 0.5); add(rl + 0.3, creak(1.0, 140), 0.25)
# 6 stop: yomg'ir hovlida davom etadi, uy ustida "sirli" to'xtash
s0 = T(S["stop"][0]); st = T(EV["rain_stop"]); s1 = T(S["stop"][1] + 1)
add(s0, rain(s1 - s0), 0.26)
add(st - 0.4, shimmer(2.0), 0.35); add(st - 0.6, whoosh(1.0, 700, 0.7), 0.3)
# 7 rise: suv ustuni osmonga o'sadi (past g'uvillash)
a, b = T(S["rise"][0]), T(S["rise"][1] + 1)
add(a, rumble_rise(b - a + 0.3), 0.6); add(a, wind(b - a), 0.2)
# 8 yo'ldosh yaqinlashadi va suvga uriladi
a = T(S["sat"][0]); sh = T(EV["sat_hit"])
add(a, jet(sh - a), 0.45); add(a, wind(sh - a + 0.6), 0.15)
add(sh, splash(1.6, 1.4), 0.9); add(sh, thud(45, 1.2, 0.4), 0.8)
# 9 suv ostida cho'kish
a, b = T(S["sink"][0]), T(S["sink"][1] + 1)
add(a, underwater(b - a + 0.15), 0.6)
# 10-11 koinot: jimlik, stansiya g'uvillashi, signal; qarmoq tashlanadi + g'altak
a, b = T(S["space"][0]), T(S["cast"][1] + 1)
add(a, space_hum(b - a), 0.12); add(a + 0.25, beep(1800, 2), 0.25)
ct = T(EV["cast"])
add(ct - 0.25, swish(0.45), 0.6); add(ct + 0.1, reel(b - ct - 0.1), 0.35)
# 12 ilgak dastaga ilinadi (metall "jing") + ip tarangligi
a, b = T(S["snag"][0]), T(S["snag"][1] + 1)
add(a, rain(b - a), 0.18)
add(a, whoosh(1.2, 1500, 0.8), 0.25)
sn = T(EV["snag"]); add(sn, clink(), 0.5); add(sn + 0.15, creak(0.9, 220), 0.35)
# 13 uy yerdan uziladi
a, b = T(S["lift"][0]), T(S["lift"][1] + 1)
add(a, rain(b - a), 0.25)
add(T(EV["lift"]), ground_crack(2.2), 0.95); add(T(EV["lift"]) + 0.2, creak(1.2, 120), 0.35); add(T(EV["lift"]), wind(b - a + 0.4), 0.3)
# 14 orbita: koinot jimligi, uy g'ijirlaydi
a, b = T(S["orbit"][0]), T(S["orbit"][1] + 1)
add(a, space_hum(b - a + 0.3), 0.1); add(a + 0.3, creak(0.9, 160), 0.2)
# logo kartasi
LT = T(EV["end"] + 1)
add(LT, thud(40, 1.4, 0.45), 1.0); add(LT, whoosh(0.7, 1200, 0.1), 0.5); add(LT + 0.25, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
