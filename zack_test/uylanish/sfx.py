# "Qachon uylanasan?" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 35.85 s: 33.29 s video + logo).
# Voqea kadrlari uylanish.py EVENTS=... json dan.
# sfx.py <chiqish.wav> <events.json>
# Yordamchi funksiyalar sovuq/sfx.py dan.
import sys, wave, json
import numpy as np

SR = 48000; DUR = 35.85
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
HALL = ir(2.2, 0.6, 250, 4500); ROOM = ir(0.6, 0.12, 300, 6000)
def room_tone(d, lo=60, hi=500):
    x = bp(noise(d), lo, hi); return fade(norm(x), 0.05, 0.05)
def murmur(d, lo=250, hi=1200, r1=0.7, r2=1.9):          # odamlar g'o'ng'ir-g'o'ng'iri (juda past)
    t = t_(d); x = bp(noise(d), lo, hi) * (0.6 + 0.4 * np.sin(2 * np.pi * r1 * t + 1) * np.sin(2 * np.pi * r2 * t))
    return fade(norm(x), 0.1, 0.1)
def clink():
    t = t_(0.5); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.08) for f in (2650, 4100, 5300)) / 3 * np.minimum(1, t / 0.001)
def sting():                                            # "Bu xato." — keskin past zarba
    return thud(45, 1.0, 0.35) + 0.4 * lp(noise(1.0), 200) * env(int(SR * 1.0), 0.002, 0.1)
def gasp(d=0.45):                                       # "hah!" — havo yutish
    t = t_(d); return bp(noise(d), 900, 3500) * np.minimum(1, t / 0.03) * np.exp(-t / 0.18)
def tick_tock(d, rate=10.0):                            # tez yurayotgan soat
    x = np.zeros(int(SR * d))
    for k in range(int(d * rate)):
        c = tick(1500 if k % 2 else 1100); i = int(k / rate * SR); x[i:i + len(c)] += c[: len(x) - i]
    return x
def music(d):                                           # to'yxona: uzoqdan eshitilayotgan ritmli musiqa (bas + baraban)
    t = t_(d); bpm = 118; beat = 60 / bpm; x = np.zeros(len(t))
    for k in range(int(d / beat) + 1):
        i = int(k * beat * SR)
        b = thud(55, 0.35, 0.1); x[i:i + len(b)] += b[: len(x) - i] * 0.8
        if k % 2:
            s_ = bp(noise(0.15), 1500, 6000) * env(int(SR * 0.15), 0.001, 0.04); x[i:i + len(s_)] += s_[: len(x) - i] * 0.5
    notes = [220, 277, 330, 247, 294, 370]
    mel = sum(np.sin(2 * np.pi * notes[int(tt / (beat * 2)) % 6] * tt) for tt in [0]) if False else None
    nn = np.array([notes[int(tt / (beat * 2)) % 6] for tt in t])
    x += 0.25 * np.sin(2 * np.pi * np.cumsum(nn) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * t / beat) ** 2)
    return fade(lp(reverb(x, HALL, 0.4)[: len(t)], 2500), 0.2, 0.2)
def rain_n(d):
    return fade(norm(bp(noise(d), 1200, 9000)) * 0.8 + 0.3 * norm(lp(noise(d), 300)), 0.3, 0.3)
def thunder(d=3.0):
    t = t_(d); crack = bp(noise(d), 800, 6000) * env(len(t), 0.002, 0.08)
    rumble = lp(noise(d), 120) * (np.minimum(1, t / 0.15) * np.exp(-t / 1.1)) * 6
    return norm(crack + rumble)

# ---------------- voqealar ----------------
DIN = (S["hook"][0], S["turkey"][1]); WED = (S["wedding"][0], S["navbat1"][1]); FUN = (S["funeral"][0], EV["end"])
add(T(DIN[0]), room_tone(T(DIN[1] + 1), 80, 900), 0.05); add(T(DIN[0]), murmur(T(DIN[1] + 1)), 0.04)
add(T(WED[0]), music(T(WED[1] + 1) - T(WED[0])), 0.22); add(T(WED[0]), murmur(T(WED[1] + 1) - T(WED[0]), 300, 1500, 1.1, 2.3), 0.07)
add(T(FUN[0]), rain_n(T(FUN[1] + 1) - T(FUN[0])), 0.09)
# kesishlarda whoosh
for f, n in SHOTS[1:]:
    add(T(f) - 0.2, whoosh(0.36, 2600, 0.55), 0.2 if n not in ("wedding", "funeral") else 0.35)
# 1 hook: crash zoom zarbasi
add(0.0, whoosh(0.9, 1800, 0.6), 0.35); add(T(28), thud(70, 0.5, 0.12), 0.45)
# 4 "Bu xato"
add(T(S["xato"][0]) + 0.02, sting(), 0.85)
# 5 vaqt o'tmoqda: tez soat
a, b = S["never"]; add(T(a), tick_tock(T(b + 1) - T(a), 9.0), 0.12)
# 9 "qancha?": havo yutish + vilka
add(T(S["shock"][0]) + 0.02, gasp(), 0.35); add(T(S["shock"][0]), thud(60, 0.5, 0.12), 0.45)
F = EV["fork"]; add(T(F + 4), clink(), 0.3); add(T(F + 10), clink(), 0.15)
# 10 uzuk qutisi ochiladi: "chiq" + yaltirash
L_ = EV["lid"]; add(T(L_), tick(900), 0.25); add(T(L_ + 9), tick(2200), 0.15); add(T(L_ + 10), shimmer(1.4), 0.3)
# 11 tizza polga tegadi
add(T(S["kneel"][0] + 22), thud(90, 0.3, 0.06), 0.4)
# 12 kurka: romantik "ding"
add(T(S["turkey"][0]) + 0.3, shimmer(1.8), 0.22)
# 13/15 turtish (yengil zarb)
add(T(548), thud(130, 0.15, 0.04), 0.3); add(T(672), thud(130, 0.15, 0.04), 0.3)
# 17 jimlik -> momaqaldiroq
TH = EV["thunder"]; add(T(TH), thunder(3.2), 0.9)
# logo kartasi
LT = T(EV["end"] + 1)
add(LT, thud(40, 1.4, 0.45), 1.0); add(LT, whoosh(0.7, 1200, 0.1), 0.5); add(LT + 0.25, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
