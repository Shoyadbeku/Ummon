# "Stul ovozi" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 39.1 s: 36.58 s video + logo).
# Yel tovushlari sahnadagi bulut kadrlariga sinxron (stul.py EVENTS=... json).
# sfx.py <chiqish.wav> <events.json>
# Yordamchi funksiyalar qarsak/sfx.py dan.
import sys, wave, json
import numpy as np

SR = 48000; DUR = 39.1
rng = np.random.default_rng(21)
out = np.zeros(int(SR * DUR))
EV = json.load(open(sys.argv[2]))
SHOTS = EV["shots"]; S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else EV["end"])
def T(frame): return (frame - 1) / 24.0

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
    n = len(x); e = np.ones(n); na, nb = int(a * SR), int(b * SR)
    e[:na] = np.linspace(0, 1, na); e[n - nb:] = np.linspace(1, 0, nb); return x * e
def norm(x): return x / (np.abs(x).max() + 1e-9)
def thud(f=60, d=0.8, decay=0.25):
    t = t_(d); sweep = f * (1 + 1.5 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(sweep) / SR) * env(len(t), 0.002, decay) + 0.3 * lp(noise(d), 400) * env(len(t), 0.002, 0.05)
def whoosh(d=0.7, fc=1400, peak=0.7):
    n = noise(d); t = t_(d); shape = np.exp(-((t / d - peak) ** 2) / 0.03)
    return hp(lp(n, fc, 2), fc * 0.25) * shape
def ring(d=1.5, f0=3200):
    t = t_(d); return np.sin(2 * np.pi * f0 * t) * env(len(t), 0.05, d / 2.5) * 0.25
def shimmer(d=1.6):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / (0.3 + 0.1 * k)) for k, f in enumerate((1568, 2093, 2637, 3136)))
    return x * 0.25 * np.minimum(1, t / 0.01)
def tick(f0=1200):
    t = t_(0.06); return np.sin(2 * np.pi * f0 * t) * env(len(t), 0.001, 0.015)

def ir(d=1.6, decay=0.45, lo=300, hi=5000):
    n = int(SR * d); t = np.arange(n) / SR
    h = bp(rng.standard_normal(n), lo, hi) * np.exp(-t / decay); h[0] = 0; return h / np.abs(h).sum() * 40
def reverb(x, h, wet=0.5):
    y = np.fft.irfft(np.fft.rfft(np.pad(x, (0, len(h)))) * np.fft.rfft(np.pad(h, (0, len(x)))), len(x) + len(h))
    return np.pad(x, (0, len(h))) * (1 - wet) + norm(y) * np.abs(x).max() * wet
ROOM = ir(0.7, 0.15, 250, 6000)
def clap(bright=1.0, d=0.18):
    x = np.zeros(int(SR * d))
    for k, off in enumerate((0.0, 0.006, 0.013)):
        n = int(SR * 0.09); b = bp(rng.standard_normal(n), 700 * bright, 4200 * bright) * env(n, 0.0004, 0.012 if k < 2 else 0.028)
        i = int(off * SR); x[i:i + n] += b[: len(x) - i] * (0.7 if k < 2 else 1.0)
    return norm(x)

# ---------------- yel (stul) tovushi: past chastotali "titroq" ----------------
def fart(d=0.9, f0=95, wet=True, squeak=0.0, seed=0):
    r = np.random.default_rng(seed)
    t = t_(d); n = len(t)
    # chastota: biroz ko'tarilib-tushadi, tasodifiy titrash (lab tebranishi)
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * (1.5 / d) * t) + 0.08 * np.sin(2 * np.pi * 9 * t)) * (1 + 0.04 * lp(r.standard_normal(n), 30) * 20)
    ph = 2 * np.pi * np.cumsum(f) / SR
    pulse = np.sign(np.sin(ph)) * (np.abs(np.sin(ph)) ** 0.3)          # to'rtburchakka yaqin — "bzzz"
    flutter = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 14 * t + r.uniform(0, 3)))
    x = lp(pulse, 700, 2) * flutter
    x += 0.35 * lp(r.standard_normal(n), 400) * flutter              # havo shovqini
    if squeak: x += squeak * np.sin(2 * np.pi * np.cumsum(f * 3.2) / SR) * (t > d * 0.6) * 0.4
    e = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.12) * (1 - 0.3 * t / d)
    x = norm(x * e)
    if wet: x = reverb(x, ROOM, 0.25)
    return x
def leather(d=0.35):                                     # charm stul g'ijirlashi
    t = t_(d); return bp(noise(d), 900, 3500) * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * t)) * env(len(t), 0.01, 0.12)
def dun():                                               # zarba ("Bu xato", "Mana o'sha")
    return thud(42, 1.2, 0.4) + 0.4 * lp(noise(1.2), 180) * env(int(SR * 1.2), 0.002, 0.12)
def click():
    t = t_(0.12); x = bp(noise(0.12), 1500, 7000) * env(len(t), 0.0005, 0.006)
    i = int(0.035 * SR); m = len(t) - i
    x[i:] += 0.8 * bp(rng.standard_normal(m), 1000, 5000) * env(m, 0.0005, 0.01)
    return x
def gasp():
    t = t_(0.5); return bp(noise(0.5), 600, 3000) * env(len(t), 0.06, 0.15) * 0.6
def paper(d=0.6):
    t = t_(d); return hp(noise(d), 2500) * env(len(t), 0.01, 0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
def ac(d):                                               # konditsioner / ofis fon tovushi
    return fade(norm(lp(noise(d), 600) + 0.3 * bp(noise(d), 1500, 3000)), 0.1, 0.1)

# ---------------- muhit tovushlari ----------------
def room_tone(d, lo=60, hi=500):
    x = bp(noise(d), lo, hi); return fade(norm(x), 0.05, 0.05)
def murmur(d):
    t = t_(d); x = bp(noise(d), 250, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + 1) * np.sin(2 * np.pi * 1.9 * t))
    return fade(norm(x), 0.1, 0.1)
def footstep():
    n = int(SR * 0.12); return lp(rng.standard_normal(n), 1800) * env(n, 0.002, 0.025) + 0.5 * thud(110, 0.12, 0.03)[:n]

# ---------------- voqealar ----------------
END_T = T(EV["end"] + 1)
add(0, ac(END_T), 0.035)
# kesishlarda whoosh
for f, n in SHOTS[1:]:
    if n in ("calm", "whisper"): add(T(f) - 0.25, whoosh(0.5, 900, 0.6), 0.12); continue
    add(T(f) - 0.2, whoosh(0.36, 2600, 0.55), 0.2)
# 1 hook: charm stul + kuchli yel + qog'ozlar + cho'chish
C = EV["contact"]
add(T(C) - 0.15, leather(0.3), 0.3)
add(T(C), fart(1.05, 92, squeak=0.6, seed=1), 0.95)
add(T(C), thud(70, 0.4, 0.08), 0.35)
add(T(C) + 0.05, paper(0.8), 0.25)
add(T(C) + 0.2, gasp(), 0.3)
# 2 copy: sakrab urinishlar — faqat stul g'ijirlashi (ovoz chiqmaydi)
for f in EV["bounces"]:
    add(T(f) + 0.05, leather(0.25), 0.25)
# 3 "Bu xato" zarbasi
add(T(S["xato"][0]) + 0.02, dun(), 0.8)
# 4-5 xona: past shivir
a, b = S["room"]; add(T(a), murmur(T(S["raise"][1]) - T(a)), 0.03)
# 6 face, 9 turn: har xil yellar
add(T(EV["face"]), fart(0.7, 120, seed=2), 0.75); add(T(EV["face"]) + 0.35, gasp(), 0.3)
add(T(EV["turn"]), fart(0.55, 150, squeak=0.4, seed=3), 0.7); add(T(EV["turn"]) + 0.3, gasp(), 0.3)
# 10 listen: past chastotali yel (Brian) — quloq yaqinida
add(T(EV["listen"]), fart(0.9, 70, seed=4), 0.7)
# 11 third: Joe — stul ovoziga juda o'xshash, slow-motion (sekinlashtirilgan, pastroq)
x = fart(1.05, 92, squeak=0.6, seed=1, wet=False)
x = np.interp(np.arange(int(len(x) * 1.6)) / 1.6, np.arange(len(x)), x)
add(T(EV["third"]), norm(reverb(x, ROOM, 0.45)), 0.85)
add(T(EV["third"]), thud(50, 1.4, 0.45), 0.5); add(T(EV["third"]) + 0.05, whoosh(1.6, 900, 0.3), 0.3)
# 12 eyes: zarba
add(T(S["eyes"][0]), dun(), 0.55)
# 13 point: stul g'ijirlashi (o'rnidan turadi)
add(T(S["point"][0]) + 0.6, leather(0.4), 0.3)
# 14 "Mana o'sha!" zarbasi
add(T(EV["mana"]) - 0.02, dun(), 0.9); add(T(EV["mana"]), whoosh(0.4, 3000, 0.3), 0.3)
# 15 qo'riqchilar qadamlari
a, b = S["guards"]
for k in range(int((T(b) - T(a)) / 0.27)):
    add(T(a) + k * 0.27 + rng.uniform(-0.02, 0.02), footstep(), 0.3 if k % 2 else 0.25)
    add(T(a) + 0.13 + k * 0.27 + rng.uniform(-0.02, 0.02), footstep(), 0.2)
# 16 sit
add(T(S["sit"][0]) + 0.7, leather(0.3), 0.25)
# 18 qulf
add(T(EV["lock"]) + 0.08, click(), 0.8)
# 19 pichirlash: jimlik, past "dron"
a = T(S["whisper"][0]); t = t_(END_T - a)
add(a, fade(np.sin(2 * np.pi * 55 * t) * 0.5 + 0.3 * lp(noise(len(t) / SR), 120), 0.3, 0.2), 0.12)
# logo kartasi
LT = T(EV["end"] + 1)
add(LT, thud(40, 1.4, 0.45), 1.0); add(LT, whoosh(0.7, 1200, 0.1), 0.5); add(LT + 0.25, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
