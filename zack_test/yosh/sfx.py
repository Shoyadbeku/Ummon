# "Yig'laganda burun oqishi" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono)
# Ishga tushirish: /tmp/claude-0/bvenv/bin/python -I zack_test/yosh/sfx.py /tmp/claude-0/audio/sfx_yosh.wav
# Yordamchi funksiyalar uyqusizlik/sfx.py (trampolin/sfx.py) dan.
import sys, wave
import numpy as np

SR = 48000; DUR = 33.8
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
def chime(f0=1046):
    t = t_(1.6); return sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3)) * env(len(t), 0.003, 0.5) * 0.4
def pad(d, freqs):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in freqs) / len(freqs)
    return fade(x * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t)), 0.4, 0.6)
def sob(d=0.5):                                      # yig'i "hiq" nafasi
    t = t_(d); return bp(noise(d), 500, 3000) * np.minimum(1, t / 0.03) * np.exp(-t / 0.12) * (1 + 0.5 * np.sin(2 * np.pi * 11 * t))
def sniff(d=0.45):                                   # burun tortish
    t = t_(d); return bp(noise(d), 1500, 7000) * np.sin(np.pi * t / d) ** 2
def rumble(d):
    return fade(lp(noise(d), 120, 2) * 3.0, 0.3, 0.5)
def flow(d):                                         # kanal ichidagi suyuqlik oqimi
    t = t_(d); return fade(bp(noise(d), 200, 1500) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.7 * t)) + bubbles(d) * 0.5, 0.2, 0.3)

# kesishlar (kadr): har birida yengil whoosh
for f in (31, 78, 147, 241, 329, 369, 437, 473, 527, 604, 644, 669, 750, 781): add(T(f) - 0.25, whoosh(0.4, 2200, 0.6), 0.25)
# 1 ilgak: yig'i
add(0.0, thud(50, 0.9, 0.3), 0.8); add(0.15, pad(6.0, (220, 262, 330)), 0.12)
for t0 in (0.2, 0.7, 1.05): add(t0, sob(0.5), 0.35)
# 2 makro: tomchi to'ladi va dumalaydi
add(T(40), drip(900), 0.35); add(T(52), squelch(0.25, 700), 0.15)
# 3 burun oqadi
add(T(80), sniff(0.5), 0.35); add(T(118), drip(1500), 0.5); add(T(140), drip(1700), 0.45); add(T(128), sob(0.4), 0.25)
# 4 rentgen: oq chaqnash, kanal yonadi
add(T(147), thud(45, 1.0, 0.3), 0.9); add(T(147), whoosh(0.6, 5000, 0.2), 0.4)
add(T(160), riser(T(205) - T(160)) * 0.6, 0.25); add(T(205), zap(0.5), 0.35); add(T(205), pad(1.6, (440, 554, 659)), 0.2)
# 5-6 makro: crash zoom teshikchaga, so'rilish
add(T(F_MICRO := 289) - 0.05, whoosh(0.3, 4000, 0.7), 0.5); add(T(292), thud(70, 0.4, 0.1), 0.6)
add(T(335), squelch(0.6, 400), 0.3); add(T(350), drip(1100), 0.3); add(T(360), drip(900), 0.25)
# 7 kanal bo'ylab
add(T(369), flow(2.8), 0.25)
# 8 qattiq yig'lash
for t0 in (T(438), T(450), T(462)): add(t0, sob(0.55), 0.45)
add(T(437), sniff(0.4), 0.25)
# 9 bez: sel
add(T(474), thud(60, 0.6, 0.15), 0.8); add(T(474), flow(2.2), 0.35); add(T(476), splash(1.2), 0.25)
# 10 tunnel: oqim, otilib chiqish
add(T(527), flow(3.3), 0.4); add(T(527), rumble(3.3), 0.4); add(T(560), riser(T(588) - T(560)), 0.3)
add(T(588), whoosh(0.8, 1800, 0.2), 0.6); add(T(588), splash(0.8), 0.4)
# 11 shilliq: ho'l aralashish
for f in (606, 614, 621, 630, 638): add(T(f), squelch(0.35, 250 + 40 * (f % 5)), 0.35)
add(T(604), drip(600), 0.3)
# 12 burundan chiqadi
add(T(645), sniff(0.5), 0.3); add(T(660), drip(1300), 0.5)
# 13 sekinlashtirilgan tushish: past, cho'zilgan
add(T(669), pad(3.4, (110, 165, 220)), 0.2); add(T(F_DET := 688), drip(500) * 0.8, 0.6)
add(T(700), riser(T(750) - T(700)) * 0.6, 0.2)
# 14 yarmi
add(T(750), thud(55, 0.8, 0.2), 0.8); add(T(752), chime(1320), 0.35); add(T(752), pad(1.3, (330, 415, 494)), 0.2)
# 15 yakun: oq chaqnash
add(T(781), riser(T(788) - T(781)), 0.3); add(T(790), whoosh(0.4, 4000, 0.5), 0.5); add(T(792), thud(42, 1.2, 0.35), 1.0)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
