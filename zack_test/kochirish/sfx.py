# "Kim kimdan ko'chiryapti" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 32.3 s: 29.75 s video + logo).
# Voqealar sahnadagi kadrlarga sinxron (kochirish.py EVENTS=... json).
# sfx.py <chiqish.wav> <events.json>
# Yordamchi funksiyalar qarsak/sfx.py dan.
import sys, wave, json
import numpy as np

SR = 48000; DUR = 32.3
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
def swish(d=0.22, fc=3500):                              # bosh keskin burilishi
    return whoosh(d, fc, 0.45)
def paper(d=0.6):
    t = t_(d); return hp(noise(d), 2500) * env(len(t), 0.01, 0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
def slap():                                              # qog'oz stolga zarb bilan
    n = int(SR * 0.35); x = bp(rng.standard_normal(n), 400, 6000) * env(n, 0.0008, 0.03)
    return norm(x + 0.9 * thud(90, 0.35, 0.06)[:n])
def scribble(d):                                         # qalam qog'ozda
    t = t_(d); strokes = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 4.3 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.7 * t))
    return fade(bp(noise(d), 2500, 9000) * strokes, 0.03, 0.08)
def footstep():
    n = int(SR * 0.12); return lp(rng.standard_normal(n), 1800) * env(n, 0.002, 0.025) + 0.5 * thud(110, 0.12, 0.03)[:n]
def cloth(d=0.3):                                        # qo'l ko'tarish (kiyim shitirlashi)
    t = t_(d); return bp(noise(d), 800, 4000) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
def clock_tick():
    t = t_(0.05); return bp(noise(0.05), 2000, 6000) * env(len(t), 0.0005, 0.004) + 0.4 * np.sin(2 * np.pi * 2400 * t) * env(len(t), 0.0005, 0.006)
def riser(d, f0=60, f1=140):                             # taranglik (qo'l sekin tushadi)
    t = t_(d); f = f0 + (f1 - f0) * (t / d) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    return fade(x * (t / d), 0.2, 0.15)
def sting():                                             # "hmm?" savol — ikki nota
    t = t_(0.9); a = np.sin(2 * np.pi * 523 * t) * env(len(t), 0.005, 0.25)
    b = np.zeros_like(t); i = int(0.18 * SR); b[i:] = np.sin(2 * np.pi * 622 * t[: len(t) - i]) * env(len(t) - i, 0.005, 0.35)
    return 0.5 * (a + b)
def room_tone(d):
    return fade(norm(lp(noise(d), 500) + 0.2 * bp(noise(d), 1200, 2500)), 0.1, 0.1)

# ---------------- voqealar ----------------
END_T = T(EV["end"] + 1)
add(0, room_tone(END_T), 0.03)
for k in range(int(END_T)):                              # devor soati — har soniyada tiq
    add(k + 0.5, clock_tick(), 0.22 if S["lower"][0] <= k * 24 < S["who"][0] else 0.12)
for f, n in SHOTS[1:]:                                   # kesishlarda whoosh
    if n in ("lower", "lookT"): add(T(f) - 0.25, whoosh(0.5, 900, 0.6), 0.12); continue
    add(T(f) - 0.2, whoosh(0.36, 2600, 0.55), 0.18)
add(0.0, whoosh(0.6, 1500, 0.15), 0.35)                  # hook: crash pull-out
add(0.05, scribble(1.6), 0.12)
add(T(EV["snap"]) - 0.05, swish(), 0.4); add(T(EV["snap"]), dun() * 0.5, 0.35)   # qo'lga tushdi
add(T(EV["away"]) - 0.05, swish(0.2, 4200), 0.35)
add(T(S["xato"][0]) + 0.02, dun(), 0.85)                 # "Bu xato!"
add(T(S["steps"][0]) - 0.1, whoosh(0.7, 1200, 0.5), 0.15)
a, b = EV["name"]; add(T(a), scribble(T(b) - T(a) + 0.1), 0.35)   # "Jamol" deb yozadi
a, b = EV["walk"]
for k in range(int((T(b) - T(a)) / 0.5) + 1):            # qadamlar
    add(T(a) + 0.12 + k * 0.5, footstep(), 0.28); add(T(a) + 0.37 + k * 0.5, footstep(), 0.22)
add(T(a) + 0.1, paper(0.5), 0.12)
add(T(EV["slap"]) - 0.12, paper(0.25), 0.2); add(T(EV["slap"]), slap(), 0.9)    # birinchi topshirdi
add(T(EV["call"]) - 0.1, paper(0.4), 0.15)
add(T(EV["lraise"]) - 0.3, cloth(0.35), 0.35); add(T(EV["lraise"]), whoosh(0.3, 3000, 0.4), 0.15)
add(T(EV["draise"]) - 0.3, cloth(0.35), 0.35); add(T(EV["draise"]) - 0.05, dun() * 0.4, 0.3)
add(T(EV["lj"]) - 0.05, swish(), 0.35); add(T(EV["lt"]) - 0.05, swish(0.25, 2400), 0.3)
a, b = EV["lower"]; add(T(a), riser(T(EV["dlower"][1]) - T(a), 50, 110), 0.18)
add(T(a), cloth(1.0), 0.12); add(T(EV["dlower"][0]), cloth(1.0), 0.12)
add(T(S["who"][0]) + 0.3, sting(), 0.35)
# logo kartasi
LT = T(EV["end"] + 1)
add(LT, thud(40, 1.4, 0.45), 1.0); add(LT, whoosh(0.7, 1200, 0.1), 0.5); add(LT + 0.25, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
