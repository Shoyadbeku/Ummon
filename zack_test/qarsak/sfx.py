# "Yolg'iz qarsak" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 41.95 s: 39.45 s video + logo).
# Qarsak tovushlari sahna animatsiyasidan hisoblangan kadrlarga sinxron (qarsak.py EVENTS=... json).
# sfx.py <chiqish.wav> <events.json>
# Yordamchi funksiyalar sovuq/sfx.py dan.
import sys, wave, json
import numpy as np

SR = 48000; DUR = 41.95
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

# ---------------- qarsak ----------------
def clap(bright=1.0, d=0.18):
    """qo'l qarsagi: 3 ta juda yaqin shovqin portlashi + kaft "tanasi" (~1 kHz)"""
    x = np.zeros(int(SR * d))
    for k, off in enumerate((0.0, 0.006, 0.013)):
        n = int(SR * 0.09); b = bp(rng.standard_normal(n), 700 * bright, 4200 * bright) * env(n, 0.0004, 0.012 if k < 2 else 0.028)
        i = int(off * SR); x[i:i + n] += b[: len(x) - i] * (0.7 if k < 2 else 1.0)
    t = t_(d); x += 0.35 * np.sin(2 * np.pi * rng.uniform(900, 1200) * t) * env(len(t), 0.0005, 0.01)
    return norm(x)
def ir(d=1.6, decay=0.45, lo=300, hi=5000):
    n = int(SR * d); t = np.arange(n) / SR
    h = bp(rng.standard_normal(n), lo, hi) * np.exp(-t / decay); h[0] = 0; return h / np.abs(h).sum() * 40
def reverb(x, h, wet=0.5):
    y = np.fft.irfft(np.fft.rfft(np.pad(x, (0, len(h)))) * np.fft.rfft(np.pad(h, (0, len(x)))), len(x) + len(h))
    return np.pad(x, (0, len(h))) * (1 - wet) + norm(y) * np.abs(x).max() * wet
HALL = ir(2.2, 0.6, 250, 4500); ROOM = ir(0.6, 0.12, 300, 6000); STREET_IR = ir(1.0, 0.25, 400, 5000)
def clap_in(space, gain=1.0, bright=1.0):
    c = clap(bright); h = {"hall": HALL, "room": ROOM, "street": STREET_IR}[space]
    return reverb(c, h, {"hall": 0.55, "room": 0.3, "street": 0.35}[space]) * gain

# ---------------- muhit tovushlari ----------------
def room_tone(d, lo=60, hi=500):
    x = bp(noise(d), lo, hi); return fade(norm(x), 0.05, 0.05)
def murmur(d):                                          # zal shivir-shivirlari (juda past)
    t = t_(d); x = bp(noise(d), 250, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + 1) * np.sin(2 * np.pi * 1.9 * t))
    return fade(norm(x), 0.1, 0.1)
def crickets(d):
    t = t_(d); x = np.zeros(len(t))
    for f0, rate, ph in ((4300, 3.1, 0), (4700, 2.6, 1.3), (5100, 3.7, 2.1)):
        gate = (np.sin(2 * np.pi * rate * t + ph) > 0.55) * (np.sin(2 * np.pi * 28 * t) > 0)
        x += np.sin(2 * np.pi * f0 * t) * gate
    return fade(lp(x, 7000) * 0.5, 0.1, 0.1)
def traffic(d):
    t = t_(d); return fade(norm(lp(noise(d), 300)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.15 * t)), 0.2, 0.2)
def footstep():
    n = int(SR * 0.12); return lp(rng.standard_normal(n), 1800) * env(n, 0.002, 0.025) + 0.5 * thud(110, 0.12, 0.03)[:n]
def engine(d, f0=48):
    t = t_(d); f = f0 * (1.4 - 0.4 * np.minimum(1, t / d))
    x = 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.4 * lp(noise(d), 350)
    return fade(x * (1 - 0.6 * (t / d) ** 2), 0.05, 0.25)
def tires(d=0.6):
    t = t_(d); return bp(noise(d), 500, 2500) * env(len(t), 0.05, 0.25) * 0.5
def rub(d):                                             # kaftlar ishqalanishi
    t = t_(d); m = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 4.0 * t))
    return fade(bp(noise(d), 1500, 7000) * m, 0.08, 0.15)
def clink():
    t = t_(0.5); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.08) for f in (2650, 4100, 5300)) / 3 * np.minimum(1, t / 0.001)
def sting():                                            # "Bu xato." — keskin past zarba
    return thud(45, 1.0, 0.35) + 0.4 * lp(noise(1.0), 200) * env(int(SR * 1.0), 0.002, 0.1)

# ---------------- voqealar ----------------
CIN = (S["hook"][0], S["stare"][1])
add(T(CIN[0]), room_tone(T(CIN[1] + 1)), 0.05); add(T(CIN[0]), murmur(T(CIN[1] + 1)), 0.035)
for n in ("follow", "every", "park"):
    a, b = S[n]; add(T(a), crickets(T(b + 1) - T(a)), 0.05); add(T(a), traffic(T(b + 1) - T(a)), 0.07)
a, b = S["eat"]; add(T(a), room_tone(T(b + 1) - T(a), 80, 900), 0.04)
for n in ("sleep", "night"):
    a, b = S[n]; add(T(a), crickets(T(b + 1) - T(a)), 0.02)
# kesishlarda whoosh
for f, n in SHOTS[1:]:
    if n in ("wait",): continue
    add(T(f) - 0.2, whoosh(0.36, 2600, 0.55), 0.2)
# 1 hook: o'rindiq "taq" + qarsaklar (zal aks-sadosi), birinchi qarsak kuchli
add(T(10), thud(150, 0.2, 0.05), 0.25)
GAIN = {"hook": 0.9, "alone": 0.8, "rub": 0.6, "three": 0.7, "step1": 0.9, "eyes": 0.55, "stare": 0.55,
        "follow": 0.55, "every": 0.6, "park": 0.5, "eat": 0.65, "sleep": 0.6, "answer": 0.7}
SPACE = {"follow": "street", "every": "street", "park": "street", "eat": "room", "sleep": "room", "answer": "room"}
for n, fr in EV["meg"].items():
    if n in ("wave", "ear"): continue
    for k, f in enumerate(fr):
        g = GAIN.get(n, 0.6) * (1.25 if (n == "hook" and k == 0) else 1.0)
        add(T(f), clap_in(SPACE.get(n, "hall"), g, rng.uniform(0.9, 1.1)))
# 3-4 qarsak sekinlashib, kaftlar ishqalanishiga o'tadi
a, b = S["rubhands"]; add(T(a + 3), rub(T(S["xato"][0]) - T(a + 3)), 0.22)
# 5 "Bu xato"
add(T(S["xato"][0]) + 0.02, sting(), 0.85)
# 6 slow-motion qarsak + zarb to'lqini
for k, f in enumerate(EV["meg"]["wave"]):
    c = clap(0.5, 0.4); c = np.interp(np.arange(len(c) * 3) / 3.0, np.arange(len(c)), c); c = lp(c, 1800)
    add(T(f), norm(reverb(c, HALL, 0.6)), 0.9 if k == 0 else 0.5)
    add(T(f), thud(50, 1.4, 0.4), 0.7 if k == 0 else 0.35)
    add(T(f) + 0.05, whoosh(1.6, 900, 0.3), 0.45 if k == 0 else 0.25)
# 11 ko'chada qadamlar
a, b = S["follow"]
for k in range(int((T(b) - T(a)) / 0.27)):
    add(T(a) + k * 0.27 + rng.uniform(-0.02, 0.02), footstep(), 0.22 if k % 2 else 0.18)
# 13 mashina to'xtaydi
a, b = S["park"]; add(T(a) - 0.3, engine(T(b + 1) - T(a) + 0.3), 0.35); add(T(a) + 0.55, tires(0.7), 0.3)
# 14 vilka taqillashi
for f in (662, 678): add(T(f), clink(), 0.18)
# 16 tun: soat taqillashi
for k in range(int((T(S["wait"][1]) - T(S["night"][0])) / 1.0)):
    add(T(S["night"][0]) + k * 1.0, tick(1500), 0.06)
# 17 quloq oldida bitta qarsak: kuchli, quruq + zarba + quloq shang'illashi
E = EV["ear"]
add(T(E) - 0.9, whoosh(0.95, 1200, 0.85), 0.35)
add(T(E), clap_in("room", 1.3, 1.05)); add(T(E), thud(55, 1.0, 0.3), 0.8); add(T(E) + 0.08, ring(2.6, 3500), 0.35)
# 18 "Kuting": jimlik (faqat soat va ring so'nishi)
# 19 javob: Brian'ning qarsaklari
for f in EV["brian"]:
    add(T(f), clap_in("room", 0.95, 0.85))
add(T(EV["brian"][0]) - 0.05, thud(60, 0.6, 0.15), 0.5)
# logo kartasi
LT = T(EV["end"] + 1)
add(LT, thud(40, 1.4, 0.45), 1.0); add(LT, whoosh(0.7, 1200, 0.1), 0.5); add(LT + 0.25, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
