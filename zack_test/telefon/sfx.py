# "Telefonga mo'ralagan qo'shni" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 43.0 s: 40.5 s video + logo)
# python3 -I zack_test/telefon/sfx.py /tmp/claude-0/audio/sfx_telefon.wav
import sys, wave
import numpy as np
SR = 48000; DUR = 43.0
rng = np.random.default_rng(47)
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
def step(hard=1.0, d=0.09):
    return (lp(noise(d), 900) * 0.8 + thud(90, d, 0.02) * 0.5) * env(int(SR * d), 0.001, 0.025) * hard
def engine(d, rpm0=1.0, rpm1=1.0):
    t = t_(d); f = 30 * np.interp(t, [0, d], [rpm0, rpm1])
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9)) + 0.6 * lp(noise(d), 300)
    return fade(lp(x, 700) * 0.22, 0.2, 0.3)
def ding(f=1320, d=0.9):
    t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t)) * env(len(t), 0.002, 0.25) * 0.25
def squeak(d=0.12, f0=1800, f1=2600):
    t = t_(d); f = np.linspace(f0, f1, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2 * 0.12
def tap(): d = 0.03; return hp(noise(d), 2000) * env(int(SR * d), 0.0005, 0.006) * 0.4
def tick(): d = 0.025; return bp(noise(d), 2500, 7000) * env(int(SR * d), 0.0005, 0.004) * 0.5
def cricket(d):
    t = t_(d); chirp = (np.sin(2 * np.pi * 4.3 * t) > 0.6).astype(float)
    return np.sin(2 * np.pi * 4300 * t) * lp(chirp, 60) * 0.02
def sting(d=2.0):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t) for f in (55, 58.3, 110, 116.5)) * env(len(t), 0.01, 0.7)
    return lp(x, 900) * 0.3 + thud(42, d, 0.5) * 0.6

# --- avtobus: dvigatel, salon shovqini (0 .. 26.46 s) ---
BE = T(636)
add(0, engine(BE, 1.0, 1.0), 0.9)
add(0, fade(lp(noise(BE), 350) * 0.05 + bp(noise(BE), 700, 2500) * 0.006, 0.2, 0.3))
# telefon: chertishlar (lenta aylantirish)
for t in np.arange(0.3, 2.6, 0.55): add(t, tap(), 0.6)
# burun bilan aylantirish: g'ijirlash (har tebranishda)
for f in range(364, 428, 18): add(T(f) + 0.1, squeak(0.14), 1.0); add(T(f + 9) + 0.1, squeak(0.14, 2400, 1700), 0.8)
for f in range(428, 454, 40): add(T(f) + 0.1, squeak(0.5, 1500, 2100), 1.0)
# galereya: surat almashishi (svayp)
for f in (516, 556, 591, 780): add(T(f), whoosh(0.18, 4000, 0.5), 0.25); add(T(f) + 0.02, tap(), 0.7)
# --- kechki ko'cha: yashirin qadamlar ---
add(T(636), fade(lp(noise(T(689) - T(636)), 400) * 0.04, 0.1, 0.2))
t = T(636)
while t < T(689): add(t, step(0.5), 0.35); add(t + 0.22, step(0.35, 0.06), 0.18); t += 0.55
# --- tun: chigirtkalar, soat chiqillashi ---
add(T(689), fade(cricket(DUR - T(689) - 2.6), 0.3, 0.5), 1.0)
for k in range(int((T(721) - T(689)) / 0.5) + 1): add(T(689) + k * 0.5, tick(), 0.8)
# turtish
for k in range(4): add(T(742) + k * 0.375 + 0.05, thud(140, 0.12, 0.03), 0.25)
# --- kesishlarda whoosh ---
for f in (29, 68, 143, 193, 253, 291, 364, 454, 636, 689, 721, 742, 780, 841):
    add(max(0, T(f) - 0.28), whoosh(0.42, 1800), 0.32)
# "Bu xato!" va "Yo'q!": crash zoom + zarb
add(T(117) - 0.25, whoosh(0.4, 2500, 0.8), 0.55); add(5.28, thud(55, 1.0, 0.3), 0.9)
add(T(614) - 0.2, whoosh(0.35, 2500, 0.8), 0.5); add(T(614) + 0.12, thud(60, 0.8, 0.25), 0.7)
add(T(908) - 0.25, whoosh(0.4, 2500, 0.8), 0.55); add(37.82, thud(50, 1.0, 0.3), 0.9)
# "Birinchidan / Ikkinchidan / Uchinchidan": qo'ng'iroqcha
for t in (12.1, 18.86, 26.46): add(t, ding(1320), 1.0)
# oxirgi ochilish: dramatik "dun-dun"
add(38.66, sting(2.0), 0.8)
# logo zarbi (oxirgi karta)
add(40.55, thud(45, 1.5, 0.45), 1.0); add(40.5, whoosh(0.5, 3000, 0.6), 0.5)
out = out / max(1e-6, np.abs(out).max()) * 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", DUR)
