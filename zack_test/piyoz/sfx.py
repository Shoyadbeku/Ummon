# Piyoz videosi uchun tovush effektlari (sintez, tashqi fayl kerak emas) -> sfx.wav (48 kHz, mono)
# Ishga tushirish: python3 -I zack_test/piyoz/sfx.py /tmp/claude-0/sfx_piyoz.wav
import sys, wave
import numpy as np

SR = 48000; DUR = 32.4
rng = np.random.default_rng(12)
out = np.zeros(int(SR * DUR))
def T(frame): return (frame - 1) / 24.0             # kadr -> soniya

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
    if j > i: out[i:j] += gain * x[: j - i]
def noise(d): return rng.standard_normal(int(SR * d))
def fade(x, a=0.05, b=0.2):
    n = len(x); e = np.ones(n); na, nb = int(a * SR), int(b * SR)
    e[:na] = np.linspace(0, 1, na); e[n - nb:] = np.linspace(1, 0, nb); return x * e

def thud(f=60, d=0.8, decay=0.25):
    t = t_(d); sweep = f * (1 + 1.5 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(sweep) / SR) * env(len(t), 0.002, decay) + 0.3 * lp(noise(d), 400) * env(len(t), 0.002, 0.05)
def whoosh(d=0.7, fc=1400, peak=0.7):
    n = noise(d); t = t_(d); shape = np.exp(-((t / d - peak) ** 2) / 0.03)
    return hp(lp(n, fc, 2), fc * 0.25) * shape
def riser(d=2.0):
    t = t_(d); f = 200 + 1800 * (t / d) ** 2
    return (0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) + bp(noise(d), 800, 6000) * 0.6) * (t / d) ** 2
def heartbeat():
    return np.concatenate([thud(52, 0.25, 0.06), np.zeros(int(SR * 0.12)), 0.7 * thud(48, 0.4, 0.07)])
def squelch(d=0.25, f0=500):                         # ho'l "chuv" tovushi
    t = t_(d); f = f0 * (1 + 0.8 * np.sin(2 * np.pi * 9 * t)) * np.exp(-t / 0.2)
    return (bp(noise(d), 300, 2500) * 0.7 + 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(len(t), 0.004, d / 3)
def buzz(d, f0=190, loud=None):                     # pashsha g'ing'illashi
    t = t_(d)
    f = f0 * (1 + 0.04 * np.sin(2 * np.pi * 3.1 * t) + 0.02 * rng.standard_normal(len(t)).cumsum() / np.sqrt(len(t)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 14))
    x = bp(saw, 150, 4500) * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t))
    if loud is not None: x *= np.interp(t, np.linspace(0, d, len(loud)), loud)
    return fade(x, 0.03, 0.06)
def gull(d=0.8):
    t = t_(d); f = 1500 + 700 * np.sin(np.pi * t / d) - 600 * (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
def drip(f0=1400):                                  # suv tomchisi "plop"
    t = t_(0.18); f = f0 * (1 + 1.2 * np.exp(-t / 0.02))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, 0.04)
def splash(d=0.6):
    t = t_(d); return bp(noise(d), 600, 7000) * env(len(t), 0.004, d / 4)
def bubbles(d):
    x = np.zeros(int(SR * d))
    for k in range(int(d * 14)):
        i = rng.integers(0, len(x) - int(SR * 0.1)); b = drip(rng.uniform(700, 2200)) * rng.uniform(0.2, 0.6)
        x[i:i + len(b)] += b[: len(x) - i]
    return x
def zap(d=0.5):                                     # asab signali "elektr"
    t = t_(d); f = 300 + 2500 * t / d
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return bp(sq * 0.5 + noise(d) * 0.3, 400, 6000) * env(len(t), 0.01, d / 2)
def crackle(d):
    x = np.zeros(int(SR * d))
    for k in range(int(d * 30)):
        i = rng.integers(0, len(x) - 200); x[i:i + 200] += rng.standard_normal(200) * np.exp(-np.arange(200) / 40)
    return hp(x, 1500)
def squeak(d=0.25):                                 # rezina/shisha g'ichirlashi
    t = t_(d); f = 900 + 500 * np.sin(2 * np.pi * 6 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.01, d / 2) * 0.6
def tick(f0=1200):
    t = t_(0.06); return np.sin(2 * np.pi * f0 * t) * env(len(t), 0.001, 0.015)

def ring(d=1.5, f0=3200):                           # quloq shang'illashi (og'riq)
    t = t_(d); return np.sin(2 * np.pi * f0 * t) * env(len(t), 0.05, d / 2.5) * 0.25
def tinkle(d=1.2, n=26):                           # muz parchalari jaranglashi
    x = np.zeros(int(SR * d))
    for k in range(n):
        i = int(rng.uniform(0, 0.7) * len(x)); f0 = rng.uniform(2500, 7000); tt_ = t_(0.25)
        s = np.sin(2 * np.pi * f0 * tt_) * env(len(tt_), 0.001, 0.05) * rng.uniform(0.2, 0.6)
        x[i:i + len(s)] += s[: len(x) - i]
    return x
def inhale(d=0.5):                                  # keskin havo tortish (burun tortish)
    t = t_(d); return bp(noise(d), 900, 5000) * (t / d) ** 2 * np.exp(-np.maximum(0, t - d * 0.85) / 0.02)
def creak(d=1.5):                                   # eshik g'ichirlashi
    t = t_(d); f = 160 + 60 * np.sin(2 * np.pi * 0.7 * t)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    return bp(pulses + 0.2 * noise(d), 300, 3000) * np.sin(np.pi * t / d)
def wind(d):
    t = t_(d); return fade(bp(noise(d), 200, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t)), 0.2, 0.25)
def chop(d=0.5):                                    # pichoq taxtaga urilishi: yog'och "toq" + metall
    x = thud(110, d, 0.06) * 0.8
    k = bp(noise(0.05), 1500, 8000) * env(int(SR * 0.05), 0.0005, 0.01)
    x[:len(k)] += k
    t = t_(d); x += 0.25 * np.sin(2 * np.pi * 3100 * t) * env(len(t), 0.001, 0.12)
    return x
def slice_(d=0.25):                                 # ho'l kesish "shirt"
    t = t_(d); return bp(noise(d), 2500, 9000) * env(len(t), 0.01, d / 3) * (1 + 0.5 * np.sin(2 * np.pi * 40 * t))
def pop(f0=900):                                    # hujayra yorilishi
    t = t_(0.07); return (np.sin(2 * np.pi * f0 * (1 + 2 * np.exp(-t / 0.01)) * t) + bp(noise(0.07), 1500, 7000) * 0.5) * env(len(t), 0.0005, 0.012)
def hiss(d):                                        # gaz chiqishi
    t = t_(d); return fade(bp(noise(d), 3000, 11000) * (0.5 + 0.5 * np.sin(np.pi * t / d)), 0.2, 0.3)
def fizz(d):                                        # kislota vishillashi
    x = hiss(d) * 0.5 + crackle(d) * 0.8
    for k in range(int(d * 25)):
        i = rng.integers(0, len(x) - 4000); b = pop(rng.uniform(1500, 3500)) * 0.3; x[i:i + len(b)] += b
    return x
def hum(d, f=50):                                   # muzlatkich g'uvillashi
    t = t_(d); return fade((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t)) * 0.5 + lp(noise(d), 400) * 0.3, 0.1, 0.3)
def suction(d=0.35):                                # eshik rezinasi "chup"
    t = t_(d); f = 220 * np.exp(-t / 0.1) + 80
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + bp(noise(d), 300, 3000) * 0.5) * env(len(t), 0.003, d / 3)
def chime(d=1.4):
    t = t_(d); return (np.sin(2 * np.pi * 1047 * t) + 0.6 * np.sin(2 * np.pi * 1568 * t)) * env(len(t), 0.003, 0.45)

# kadr chegaralari (shot boshlari) — whoosh
CUTS = (47, 85, 154, 206, 277, 330, 426, 495, 565, 632, 708)
tt = np.arange(len(out)) / SR
drone = sum(np.sin(2 * np.pi * f * tt) for f in (55, 82.4, 110)) / 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * tt))
out += drone * 0.018 * np.clip((32.2 - tt) / 1.2, 0, 1)
for f in CUTS:
    add(T(f) - 0.3, whoosh(0.4, 1800, 0.8), 0.22)
add(0.0, riser(T(28)), 0.1)
add(T(30), chop(), 0.9); add(T(30), slice_(), 0.5); add(T(30), whoosh(0.3, 3000, 0.5), 0.3)      # HOOK: kesish
for k in range(40):                                                                               # hujayralar yoriladi
    add(T(rng.integers(50, 84)), pop(rng.uniform(600, 1600)), rng.uniform(0.15, 0.4))
add(T(52), splash(0.5), 0.25)
add(T(85), hiss(T(153) - T(85) + 0.2), 0.3)                                                       # gaz
add(T(154), wind(T(205) - T(154)), 0.2)
for k in range(14): add(T(rng.integers(215, 276)), drip(rng.uniform(900, 1600)), 0.35)            # ko'zga qo'nadi
add(T(277), fizz(T(329) - T(277) + 0.1), 0.35)                                                    # kislota
add(T(330), inhale(0.5), 0.3); add(T(372), inhale(0.4), 0.25)                                     # yig'lash: burun tortish
for f in range(430, 494, 9): add(T(f), zap(0.35), 0.3)                                            # nerv impulslari
add(T(426), ring(2.8, 3200), 0.25)
add(T(495), heartbeat(), 0.6); add(T(513), zap(0.6), 0.5); add(T(513), whoosh(0.5, 2500, 0.3), 0.3)   # miya signali
add(T(539), chime(1.2), 0.25); add(T(530), heartbeat(), 0.4)
for f in (575, 589, 603, 612, 622): add(T(f), drip(rng.uniform(1100, 1500)), 0.45)                # ko'z yoshlari
add(T(636), suction(), 0.7); add(T(636), creak(0.6), 0.15); add(T(640), hum(T(707) - T(640)), 0.18)   # muzlatkich
add(T(680), tinkle(1.0, 18), 0.3); add(T(686), crackle(1.0), 0.2)                                  # ayoz
add(T(728), chop(), 0.9); add(T(728), slice_(), 0.4)                                               # sovuq piyoz — gaz yo'q
add(T(745), chime(1.4), 0.3)

out = out / max(1e-9, np.abs(out).max()) * 0.8
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "sfx.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(len(out) / SR, 2), "s")
