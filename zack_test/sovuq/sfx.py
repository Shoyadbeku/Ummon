# "Sovuq shok refleksi" videosi uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono, 34.8 s: 32.2 s video + logo)
# Ishga tushirish: /tmp/claude-0/wvenv/bin/python -I zack_test/sovuq/sfx.py /tmp/claude-0/audio/sfx_sovuq.wav
# Yordamchi funksiyalar tirnoq/sfx.py dan nusxa.
import sys, wave
import numpy as np

SR = 48000; DUR = 34.8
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
    return (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * env(len(t), 0.05, d / 2.5) * 0.4
def moo(d=1.6):
    t = t_(d); f = 135 - 30 * t / d
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 30))
    return bp(saw, 180, 1100) * np.minimum(1, t / 0.15) * np.exp(-np.maximum(0, t - d * 0.6) / 0.2)
def waves(d):
    n = lp(noise(d), 700, 2); t = t_(d)
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * t / 4.5) ** 2
    return n / (np.abs(n).max() + 1e-9) * sw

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
def hiss(d=1.2):                                   # sovuq "shhh"
    t = t_(d); return bp(noise(d), 3000, 12000) * env(len(t), 0.02, d / 2)


def wind(d, fc=900):
    n = bp(noise(d), 150, fc); t = t_(d)
    return n / (np.abs(n).max() + 1e-9) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t))
def jet(d):                                          # reaktiv dvigatel g'uvillashi
    t = t_(d); x = bp(noise(d), 200, 3000) * 0.8 + 0.25 * np.sin(2 * np.pi * 2400 * t) * 0.15
    return x / (np.abs(x).max() + 1e-9)
def creak(d=0.6, f0=140):                            # metall g'ichirlashi
    t = t_(d); f = f0 * (1 + 0.3 * np.sin(2 * np.pi * 3 * t)) + 30 * rng.standard_normal(len(t)).cumsum() / np.sqrt(len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return bp(sum(np.sin(k * ph) / k for k in range(1, 20)), 200, 3000) * env(len(t), 0.05, d / 2)
def metal_crack():
    return crackle(0.5) * 1.4 + 0.6 * thud(80, 0.5, 0.12)

def mixs(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
def glass_break():
    return mixs(tinkle(1.0, 60) * 1.2, crackle(0.4) * 0.8, 0.5 * thud(90, 0.4, 0.08))
def glass_crack():
    return mixs(crackle(0.35) * 1.2, tinkle(0.5, 8) * 0.5)
def roar(d):                                         # dekompressiya: kuchli havo oqimi
    t = t_(d); x = bp(noise(d), 120, 5000)
    return x / (np.abs(x).max() + 1e-9) * np.minimum(1, t / 0.05) * (0.55 + 0.45 * np.exp(-t / 1.5))
def alarm(d, f0=880):                                # "ding-dong" ogohlantirish
    t = t_(d); x = np.zeros(len(t))
    for k, f in enumerate((f0, f0 * 0.75)):
        tt_ = t_(0.6); s = (np.sin(2 * np.pi * f * tt_) + 0.3 * np.sin(4 * np.pi * f * tt_)) * env(len(tt_), 0.005, 0.25)
        i = int(k * 0.45 * SR); x[i:i + len(s)] += s[: len(x) - i]
    return x
def heartbeat_slow(d, bpm=55):
    x = np.zeros(int(SR * d)); hb = heartbeat()
    for k in range(int(d * bpm / 60)):
        i = int(k * 60 / bpm * SR); x[i:i + len(hb)] += hb[: len(x) - i]
    return x

def click(f0=3500):                                   # magnitlar "chiq" etib yopishadi
    t = t_(0.08); return (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 1.7 * t)) * env(len(t), 0.0005, 0.012) + hp(noise(0.08), 3000) * env(len(t), 0.0005, 0.004)
def gulp():
    t = t_(0.35); f = 260 - 140 * t / 0.35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.02, 0.12) + 0.4 * squelch(0.35, 300)
def rumble(d):
    t = t_(d); x = lp(noise(d), 90, 2); return x / (np.abs(x).max() + 1e-9) * np.minimum(1, t / 0.4)
def pad(d, freqs=(220, 277, 330, 415), trem=0.3):     # tush: yumshoq akkord
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate(freqs)) / len(freqs)
    return fade(x * (1 - trem + trem * np.sin(2 * np.pi * 0.7 * t)), 0.4, 0.6)
def glitch_snd(d=1.0):
    x = np.zeros(int(SR * d)); n = int(SR * 0.03)
    for k in range(int(d / 0.03)):
        if rng.random() < 0.55: x[k * n:(k + 1) * n] = np.sign(np.sin(2 * np.pi * rng.uniform(200, 3000) * t_(0.03))) * rng.uniform(0.2, 0.8)
    return bp(x, 300, 8000)

def power_down(d=2.6):
    t = t_(d); f = 520 * np.exp(-t / (d / 2.5)) + 40
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * fade(np.ones(len(t)), 0.02, 0.4) * 0.6
def twitch_snd():                                    # qovoq "tit" etib uchishi
    return mixs(click(rng.uniform(2200, 3200)) * 0.6, squelch(0.08, 900) * 0.5)
def sip():                                            # kofe ho'plash
    return mixs(bp(noise(0.5), 1500, 7000) * env(int(SR * 0.5), 0.05, 0.2) * 0.5, gulp() * 0.7)
def yawn_snd(d=1.6):
    t = t_(d); f = 260 + 80 * np.sin(np.pi * t / d)
    x = bp(noise(d), 300, 2500) * 0.4 + 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    return x * np.sin(np.pi * t / d) ** 2
def typing(d):
    x = np.zeros(int(SR * d))
    for k in range(int(d * 7)):
        i = int(rng.uniform(0, d - 0.06) * SR); c = click(rng.uniform(1500, 2600)) * rng.uniform(0.2, 0.5)
        x[i:i + len(c)] += c[: len(x) - i]
    return lp(x, 5000)

def rip(d=0.5):                                       # yopishqoq narsa uzilishi (teri/kiprik)
    t = t_(d); x = crackle(d) * 0.9 + bp(noise(d), 500, 4000) * 0.6 * np.exp(-t / (d / 3))
    return x * np.minimum(1, t / 0.01)
def trickle(d):                                       # suyuqlik oqishi
    x = bubbles(d) * 0.6 + bp(noise(d), 1500, 6000) * 0.15
    return fade(x, 0.2, 0.3)
def chime(f0=1046):
    t = t_(1.6); return sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3)) * env(len(t), 0.003, 0.5) * 0.4

# ---------------- voqealar (kadrlar: STORYBOARD.md) ----------------
def rub_snd(d):                                       # teri ustida ishqalanish (ritmik shitirlash)
    t = t_(d); n = bp(noise(d), 300, 3500)
    return n * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 1.3 * t))) * 0.6
def snore(d, period=1.8):                              # xurrak: past "xrr" nafas olish
    t = t_(d); ph = (t % period) / period
    amp = np.where(ph < 0.55, np.sin(np.pi * ph / 0.55) ** 2, 0.0)
    f = 75 + 15 * np.sin(2 * np.pi * 0.5 * t)
    saw = sum(np.sin(k * 2 * np.pi * np.cumsum(f) / SR) / k for k in range(1, 18))
    x = bp(saw, 70, 900) * 0.6 + bp(noise(d), 200, 1500) * 0.35
    return x * amp
def breath_in(d=1.2):                                  # havo og'izga kirishi
    t = t_(d); return bp(noise(d), 400, 3500) * np.sin(np.pi * t / d) ** 2
def cough():
    t = t_(0.35); return mixs(bp(noise(0.35), 200, 2500) * env(len(t), 0.004, 0.08), thud(110, 0.3, 0.06) * 0.5)
def pops(d, n, f_lo=1800, f_hi=3200):                  # bakteriyalar "pup-pup" bo'linishi
    x = np.zeros(int(SR * d))
    for k in range(n):
        u = (k / n) ** 0.5; i = int(u * (len(x) - int(SR * 0.1)))
        b = drip(rng.uniform(f_lo, f_hi)) * rng.uniform(0.2, 0.5); x[i:i + len(b)] += b[: len(x) - i]
    return x
def sizzle(d):                                         # kislota "vishillashi"
    t = t_(d); return fade(bp(noise(d), 2500, 9000) * (0.5 + 0.5 * crackle(d) / (np.abs(crackle(d)).max() + 1e-9)), 0.15, 0.3)

def snip():                                          # tirnoq olgich "chiq"
    return mixs(click(4200) * 1.0, click(2600) * 0.6, bp(noise(0.06), 2000, 9000) * env(int(SR * 0.06), 0.001, 0.01))
def shimmer(d=1.6):                                  # logo: yaltirash
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / (0.3 + 0.1 * k)) for k, f in enumerate((1568, 2093, 2637, 3136)))
    return x * 0.25 * np.minimum(1, t / 0.01)

# ---------------- voqealar (kadrlar: STORYBOARD.md) ----------------
SH = [55, 119, 182, 277, 318, 343, 413, 505, 591, 631, 676]
for f in SH:                                          # kesishlarda whoosh
    add(T(f) - 0.22, whoosh(0.4, 2400, 0.55), 0.28)
add(0.0, rumble(30.5) * 0.12, 0.18)
# 1 ilgak: zarba bilan boshlanadi
add(0.0, thud(48, 0.9, 0.3), 0.9); add(0.0, whoosh(0.5, 1800, 0.2), 0.35)
# 2 sut ichish
for k in range(4): add(T(75) + k * 0.42, gulp(), 0.35)
# 3 "noto'g'ri": past zarba
add(T(156), thud(55, 0.6, 0.15), 0.6)
# 4 rentgen: glitch, "zarbalar" da urilish
add(T(182), glitch_snd(0.45), 0.35); add(T(182), pad(3.8, (110, 165, 220)), 0.14)
add(T(239), thud(42, 1.0, 0.3), 1.0); add(T(239), ring(1.2, 2900), 0.08)
# 5 stolga urish (keng) + makro zarba
add(T(296), whoosh(0.5, 1500, 0.8), 0.4)
add(T(317), thud(70, 0.7, 0.12), 1.0); add(T(317), bp(noise(0.12), 300, 3000) * env(int(SR * 0.12), 0.001, 0.03), 0.6)
add(T(326), thud(45, 1.2, 0.35), 1.0); add(T(326), ring(1.4, 3100), 0.1)
# 6 hujayralar: to'lqin, "shikastlanadi"
add(T(343), rumble(2.8) * 0.8, 0.5); add(T(349), whoosh(1.2, 700, 0.3), 0.5)
def gasp_snd(d=0.45, f0=520):                         # keskin "hah!" havo yutish
    t = t_(d); x = bp(noise(d), 500, 4500) * np.minimum(1, t / 0.03) * np.exp(-t / (d / 2.2))
    v = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.25 * t / d)) / SR) * env(len(t), 0.02, d / 3) * 0.15
    return x + v
def teeth(d):                                         # titrashda tish taqillashi
    x = np.zeros(int(SR * d))
    for k in range(int(d * 11)):
        i = int(k / 11 * SR + rng.uniform(0, 0.02) * SR); c = click(rng.uniform(1800, 2600)) * rng.uniform(0.2, 0.45)
        x[i:i + len(c)] += c[: len(x) - i]
    return x
def underwater(d):                                    # suv ostidagi bo'g'iq g'uvillash
    t = t_(d); x = lp(noise(d), 260, 2); return fade(x / (np.abs(x).max() + 1e-9), 0.05, 0.1)

# ---------------- voqealar (kadrlar: STORYBOARD.md) ----------------
SH = [57, 103, 151, 210, 270, 353, 406, 454, 503, 547, 592, 647, 692]
for f in SH: add(T(f) - 0.22, whoosh(0.4, 2400, 0.55), 0.26)
LAKE = [(1, 102), (151, 209), (547, 646), (692, 772)]
for a, b in LAKE: add(T(a), fade(wind(T(b + 1) - T(a), 1100), 0.05, 0.08), 0.16)
for a, b in ((103, 150), (647, 691)): add(T(a), underwater(T(b + 1) - T(a)), 0.55); add(T(a), bubbles(T(b + 1) - T(a)), 0.3)
# 1 ilgak: zarba bilan boshlanadi, sakrash whoosh
add(0.0, thud(48, 0.9, 0.3), 0.9); add(0.0, whoosh(0.5, 1800, 0.2), 0.35); add(T(20), whoosh(1.6, 1500, 0.75), 0.45)
# 2 suvga urilish
add(T(67), thud(55, 1.0, 0.25), 1.0); add(T(67), splash(1.4), 0.9); add(T(67), splash(0.5), 0.6); add(T(70), bubbles(1.2), 0.5)
add(T(67), ring(1.4, 3000), 0.06)
# 3 suv ostiga sho'ng'ish
add(T(103), whoosh(0.9, 600, 0.2), 0.6); add(T(103), bubbles(1.6), 0.6)
# 4 keskin havo yutish + tish taqillashi
for f in (154, 168, 183, 199): add(T(f), gasp_snd(0.42, 480 + 20 * (f % 3)), 0.85)
add(T(151), teeth(T(209) - T(151)), 0.18); add(T(151), splash(0.4), 0.3)
# 5 rentgen
add(T(210), glitch_snd(0.45), 0.35); add(T(210), thud(45, 0.9, 0.3), 0.7); add(T(210), pad(2.5, (110, 165, 220)), 0.14)
add(T(210), heartbeat_slow(2.5, 70), 0.35)
# 6 teri: muz jaranglaydi, "muzdek" da sovuq shitirlash, "sezishi" da elektr impulslar
add(T(270), tinkle(1.6, 30), 0.3); add(T(296), hiss(1.4), 0.25)
add(T(310), zap(0.35), 0.45); add(T(310), ring(0.8, 3600), 0.08); add(T(316), zap(0.3), 0.35)
for k in range(5): add(T(331) + k * 0.22, zap(0.35), 0.35)
# 7 trevoga signali miyaga
add(T(353), riser(0.65) * 0.8, 0.3); add(T(369), alarm(1.6, 880), 0.45); add(T(369), thud(42, 1.0, 0.3), 0.9)
add(T(385), alarm(1.0, 880), 0.3)
# 8 yurak tez uradi
for k in range(int((T(454) - T(406)) * 2.6)): add(T(406) + k / 2.6, heartbeat(), 0.85)
# 9 tomirlar torayadi
add(T(454), squelch(0.6, 300), 0.4); add(T(476), thud(60, 0.7, 0.15), 1.0); add(T(476), creak(0.7, 160), 0.4); add(T(476), squelch(0.4, 220), 0.6)
for k in range(3): add(T(454) + k / 2.6, heartbeat(), 0.4)
# 10 o'pkalar: havo oqimi
add(T(503), breath_in(1.7), 0.6); add(T(503), riser(1.6) * 0.6, 0.25); add(T(540), whoosh(0.5, 2000, 0.3), 0.5)
# 11 katta havo yutish
add(T(550), breath_in(1.2) * 1.2 + gasp_snd(1.2, 430), 0.9); add(T(552), thud(50, 0.6, 0.2), 0.5)
# 12 dron
add(T(592), whoosh(2.0, 900, 0.7), 0.5); add(T(592), fade(wind(2.3, 1500), 0.1, 0.2), 0.25)
# 13 suv yutish
add(T(672), gulp(), 0.9); add(T(672), bubbles(1.0) * 1.5, 0.8); add(T(672), thud(45, 0.8, 0.25), 0.8); add(T(672), ring(1.0, 2800), 0.07)
# 14 zinadan sekin tushish: qadam (yog'och) va suv chayqalishi, xotirjam akkord
for k, f in enumerate(range(700, 772, 18)): add(T(f), thud(120, 0.15, 0.03), 0.25); add(T(f), splash(0.3) if f > 735 else tick(900), 0.18)
add(T(692), pad(3.4, (196, 247, 294, 392)), 0.13)
# 15 logo
add(32.2, thud(40, 1.4, 0.45), 1.0); add(32.2, whoosh(0.7, 1200, 0.1), 0.5); add(32.45, shimmer(1.8), 0.4)

out = np.tanh(out * 1.2) * 0.8
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], len(out) / SR)
