# "Avtobusga ulgurmaslik" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 35.1 s: 32.5 s video + logo)
# python3 -I zack_test/avtobus/sfx.py /tmp/claude-0/audio/sfx_avtobus.wav
import sys, wave
import numpy as np
SR = 48000; DUR = 35.1
rng = np.random.default_rng(42)
out = np.zeros(int(SR * DUR))
def T(frame): return (frame - 1) / 24.0
def t_(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, decay=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / decay)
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
def whoosh(d=0.5, fc=1400, peak=0.7):
    n = noise(d); t = t_(d); shape = np.exp(-((t / d - peak) ** 2) / 0.03)
    return hp(lp(n, fc, 2), fc * 0.25) * shape
def step(hard=1.0):
    d = 0.09; return (lp(noise(d), 900) * 0.8 + thud(90, d, 0.02) * 0.5) * env(int(SR * d), 0.001, 0.025) * hard
def engine(d, rpm0=1.0, rpm1=1.0):
    t = t_(d); f = 32 * np.interp(t, [0, d], [rpm0, rpm1])
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9)) + 0.6 * lp(noise(d), 300)
    return fade(lp(x, 900) * 0.25, 0.15, 0.3)
def pssh(d=0.8):
    t = t_(d); return bp(noise(d), 1500, 9000) * env(len(t), 0.01, d / 3) * 0.5
def ding(f=1320, d=0.9):
    t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t)) * env(len(t), 0.002, 0.25) * 0.25

# shahar fon shovqini (butun video)
amb = lp(noise(32.6), 500) * 0.05 + bp(noise(32.6), 800, 3000) * 0.008
add(0, fade(amb, 0.3, 0.6))
# qadamlar: sprint (0.2 s), sekin yugurish (0.33 s)
def steps(t0, t1, dt, g):
    t = t0
    while t < t1: add(t + rng.uniform(-0.01, 0.01), step(), g); t += dt
steps(0.05, 3.7, 0.2, 0.45); steps(3.7, 4.6, 0.25, 0.4); steps(4.6, 9.2, 0.34, 0.3)
steps(T(320), T(330), 0.34, 0.3); steps(T(332), T(470), 0.2, 0.45)
steps(T(694), 32.5, 0.34, 0.3)
# avtobus dvigateli
add(T(56), engine(1.6, 0.9, 1.6), 1.0); add(T(56), pssh(0.6), 0.6)
add(T(223), engine(2.7, 1.3, 1.4), 0.9)
add(T(372), engine(1.6, 1.6, 1.6), 1.0)
add(T(486), engine(3.0, 1.5, 0.8), 0.9); add(T(545), pssh(1.0), 0.9)          # tormoz havosi
add(T(558), engine(2.2, 0.9, 1.5), 1.0); add(T(611), engine(1.8, 1.5, 1.8), 0.8)
add(T(652), engine(1.8, 1.6, 1.6), 0.7)
# kesishlarda whoosh
for f in (56, 90, 149, 223, 287, 320, 372, 409, 486, 558, 611, 652, 694):
    add(max(0, T(f) - 0.3), whoosh(0.45, 1800), 0.35)
# "Bu xato": crash zoom + zarb
add(T(197) - 0.25, whoosh(0.4, 2500, 0.8), 0.6); add(8.38, thud(55, 1.0, 0.3), 0.9)
# "Birinchisi / Ikkinchisi / Uchinchisi": qo'ng'iroqcha
for t in (13.3, 17.06, 23.24): add(t, ding(1320), 1.0)
# logo zarbi (oxirgi karta)
add(32.55, thud(45, 1.5, 0.45), 1.0); add(32.5, whoosh(0.5, 3000, 0.6), 0.5)
out = out / max(1e-6, np.abs(out).max()) * 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", DUR)
