# "Qo'l silkitish" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 35.1 s: 32.54 s video + logo).
# Voqealar silkitish.py EVENTS=... json dan.
# sfx.py <chiqish.wav> <events.json>
# Yordamchi funksiyalar qarsak/sfx.py dan.
import sys, wave, json
import numpy as np

SR = 48000; DUR = 35.1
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


def dun():                                               # zarba ("Bu xato")
    return thud(42, 1.2, 0.4) + 0.4 * lp(noise(1.2), 180) * env(int(SR * 1.2), 0.002, 0.12)
def street(d):                                           # kunduzgi ko'cha: uzoq mashinalar + shamol
    t = t_(d); x = lp(noise(d), 350) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t)) + 0.25 * bp(noise(d), 800, 2500) * 0.3
    return fade(norm(x), 0.05, 0.05)
def bird(f0=3200):
    t = t_(0.18); f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 18 * t)) * (1 - 0.3 * t / 0.18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.01, 0.06)
def crickets(d):
    t = t_(d); x = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    x2 = np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 31 * t + 1) > 0.4) * (np.sin(2 * np.pi * 0.7 * t + 2) > 0)
    return fade((x + 0.7 * x2) * 0.5, 0.1, 0.1)
def rub(d=0.3):                                          # ustunga ishqalanish (metall)
    t = t_(d); return bp(noise(d), 1500, 6000) * env(len(t), 0.02, 0.1) + 0.3 * np.sin(2 * np.pi * 900 * t) * env(len(t), 0.01, 0.05)
def knock():
    x = np.zeros(int(SR * 0.4))
    for k in range(2):
        n = int(SR * 0.12); i = int(k * 0.14 * SR); x[i:i + n] += thud(180, 0.12, 0.02)[:n] + 0.4 * bp(rng.standard_normal(n), 400, 2500) * env(n, 0.001, 0.015)
    return x
def tv(d):
    t = t_(d); return fade(bp(noise(d), 300, 3000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3 * t))), 0.05, 0.05)
def organ(d=2.0, notes=(130.8, 164.8, 196.0, 261.6)):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t) for f in notes)
    return x * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.5) / len(notes)
def gasp():
    t = t_(0.5); return bp(noise(0.5), 600, 3000) * env(len(t), 0.06, 0.15) * 0.6
def murmur(d):
    t = t_(d); x = bp(noise(d), 250, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + 1) * np.sin(2 * np.pi * 1.9 * t))
    return fade(norm(x), 0.1, 0.1)
def footstep():
    n = int(SR * 0.12); return lp(rng.standard_normal(n), 1800) * env(n, 0.002, 0.025) + 0.5 * thud(110, 0.12, 0.03)[:n]
def swish(d=0.12):                                       # qo'l silkitish havosi
    t = t_(d); return bp(noise(d), 500, 2500) * np.sin(np.pi * t / d) ** 2

END_T = T(EV["end"] + 1)
# muhit
a, b = T(S["hook"][0]), T(S["top"][1] + 1)
add(a, street(b - a), 0.05)
for k in range(9): add(rng.uniform(a, b - 0.3), bird(rng.uniform(2800, 4200)), 0.05)
a, b = T(S["follow"][0]), T(S["follow"][1] + 1); add(a, crickets(b - a), 0.05)
a, b = T(S["windows"][0]), T(S["windows"][1] + 1); add(a, crickets(b - a), 0.03); add(a, tv(b - a), 0.025)
a, b = T(S["wedding"][0]), T(S["answer"][1] + 1); add(a, murmur(T(S["priest"][0]) - a), 0.03)
# kesishlarda whoosh
for f, n in SHOTS[1:]:
    if n in ("answer",): continue
    add(T(f) - 0.2, whoosh(0.36, 2600, 0.55), 0.22 if n not in ("xato", "windows") else 0.12)
# hook: crash zoom urg'usi
add(0.0, whoosh(0.5, 1800, 0.2), 0.25); add(0.25, thud(70, 0.4, 0.1), 0.25)
# "Bu xato" zarbasi
add(T(S["xato"][0]) + 0.02, dun(), 0.8)
# liar: o'tkinchilar hayratda
add(T(S["liar"][0]) + 0.3, gasp(), 0.25)
# "uch bosqich": uchta tik-tik
for k in range(3): add(T(S["three"][0]) + 0.3 + k * 0.22, thud(160 + 40 * k, 0.15, 0.03), 0.35)
# wave: to'xtovsiz qo'l silkitish havosi
f0, f1 = S["wave"]
for k in range(int((T(f1) - T(f0)) / 0.21)): add(T(f0) + k * 0.21, swish(), 0.12)
# climb: ishqalanish
f0, f1 = S["climb"]
for k in range(int((T(f1) - T(f0)) / 0.28)): add(T(f0) + k * 0.28 + rng.uniform(0, 0.05), rub(), 0.18)
# top: ikki qo'llab silkitish havosi + shamol
f0, f1 = S["top"]; add(T(f0), fade(lp(noise(T(f1) - T(f0)), 500), 0.1, 0.2), 0.06)
for k in range(int((T(f1) - T(f0)) / 0.3)): add(T(f0) + k * 0.3, swish(0.16), 0.1)
# follow: yashirin qadamlar
f0, f1 = S["follow"]
for k in range(int((T(f1) - T(f0)) / 0.32)): add(T(f0) + k * 0.32, footstep(), 0.08)
# windows: har derazada taqillatish + "tink"
for f in EV["pops"]: add(T(f) + 0.02, knock(), 0.35); add(T(f) + 0.3, gasp(), 0.12)
# to'y: organ akkordi, keyin jimlik
add(T(S["wedding"][0]), organ(T(S["priest"][0]) - T(S["wedding"][0]) + 0.4), 0.12)
# stand: o'rnidan turish (yog'och g'ichirlashi) + mehmonlar hayratda
add(T(EV["stand"]) + 0.1, bp(noise(0.35), 700, 2500) * env(int(SR * 0.35), 0.02, 0.12), 0.2)
add(T(EV["stand_done"]), dun(), 0.4); add(T(EV["stand_done"]) + 0.2, murmur(1.2), 0.08)
# answer: noqulay jimlik, oxirida yengil "ding"
add(T(S["answer"][0]) + 0.6, shimmer(1.2), 0.12)
# logo kartasi
LT = T(EV["end"] + 1)
add(LT, thud(40, 1.4, 0.45), 1.0); add(LT, whoosh(0.7, 1200, 0.1), 0.5); add(LT + 0.25, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
