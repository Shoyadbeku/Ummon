# "Singan yurak sindromi" videosi uchun tovush effektlari (sintez, tashqi fayl kerak emas) -> sfx.wav (48 kHz, mono)
# Ishga tushirish: /tmp/claude-0/wvenv/bin/python -I zack_test/yurak/sfx.py /tmp/claude-0/audio/sfx_yurak.wav
import sys, wave
import numpy as np

SR = 48000; DUR = 31.6
rng = np.random.default_rng(9)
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
def sneeze():                                         # "a-a-apchxi!": nafas olish + keskin shovqin
    a = bp(noise(0.45), 500, 3000) * np.linspace(0, 1, int(SR * 0.45)) ** 2 * 0.25
    b = bp(noise(0.35), 900, 7000) * env(int(SR * 0.35), 0.003, 0.08)
    return np.concatenate([a, b])
def creak(d=0.6):                                     # shtanga temiri g'ichirlashi
    t = t_(d); f = 90 + 30 * np.sin(2 * np.pi * 1.5 * t)
    return bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.5 * noise(d), 200, 2500) * env(len(t), 0.05, d / 2)
def pop():                                            # tomir yorilishi: ho'l "pat"
    return thud(140, 0.3, 0.04) * 0.6 + bp(noise(0.3), 400, 4000) * env(int(SR * 0.3), 0.001, 0.03)
def tick(f0=2200):
    t = t_(0.05); return np.sin(2 * np.pi * f0 * t) * env(len(t), 0.0005, 0.01)
def clock_ticks(d, rate=8):
    x = np.zeros(int(SR * d))
    for k in range(int(d * rate)):
        y = tick(1800 if k % 2 else 2400); i = int(k / rate * SR); x[i:i + len(y)] += y[: len(x) - i]
    return x

def sizzle(d):                                       # kuyish/cho'g' chirsillashi
    x = bp(noise(d), 2000, 9000) * 0.25
    for k in range(int(d * 60)):
        i = int(rng.uniform(0, d) * SR); c = bp(noise(0.01), 1500, 8000) * env(int(SR * 0.01), 0.0005, 0.002)
        x[i:i + len(c)] += c[: len(x) - i] * rng.uniform(0.5, 2.0)
    return fade(x, 0.15, 0.3)
def zap(d=0.5):                                       # ultrabinafsha nur: yuqori "vjjj"
    t = t_(d); f = 2400 - 1600 * t / d
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + bp(noise(d), 3000, 9000) * 0.5) * env(len(t), 0.01, d / 2)
def hum(d, f0=110):                                   # Quyosh "g'uvillashi"
    t = t_(d); x = sum(np.sin(2 * np.pi * f0 * k * t + k) / k for k in (1, 2, 3, 5))
    return fade(lp(x + 0.6 * lp(noise(d), 300), 900), 0.3, 0.4)

# ---------------- "Singan yurak" voqealari (kadrlar yurak.py dagi SHOTS bilan bir xil) ----------------
tt = np.arange(len(out)) / SR
# past, qo'rqinchli fon (drone), yakunda iliq akkordga o'tadi
drone = sum(np.sin(2 * np.pi * f * tt) for f in (49, 58.3, 73.4)) / 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.12 * tt))
out += drone * 0.03 * np.clip((27.6 - tt) / 1.0, 0, 1)
warm = sum(np.sin(2 * np.pi * f * tt) for f in (261.6, 329.6, 392.0, 523.3)) / 4
out += warm * 0.05 * np.clip((tt - 27.6) / 1.5, 0, 1) * np.clip((31.5 - tt) / 0.4, 0, 1)
# vushlar (kesishlarda)
for f in (28, 65, 98, 155, 228, 308, 365, 443, 522, 607, 663, 717):
    add(T(f) - 0.4, whoosh(0.55, 1600, 0.75), 0.2)
# ilgak: crash zoom zarbasi + yurak urishi
add(T(1), thud(48, 1.0, 0.35), 0.7); add(T(1), whoosh(0.3, 3000, 0.1), 0.25)
def beats(f0, f1, period, gain):
    t = T(f0)
    while t < T(f1):
        add(t, heartbeat(), gain); t += period / 24.0
beats(1, 27, 17, 0.45)
# yig'i, yolg'izlik: xona sukunati (yengil shovqin)
add(T(28), fade(lp(noise(T(98) - T(28)), 300) * 0.4, 0.2, 0.3), 0.08)
# yurak: urish, "shikastlanishi"da yorilish (chirs + bum)
beats(98, 228, 19, 0.55)
add(T(118), riser(T(129) - T(118)), 0.15)
add(T(129), thud(42, 1.6, 0.5), 0.9); add(T(129) - 0.08, whoosh(0.2, 4000, 0.8), 0.3)
crack = bp(noise(0.5), 1500, 9000) * env(int(SR * 0.5), 0.001, 0.08); add(T(129), crack, 0.5)
add(T(131), crack[: int(SR * 0.3)], 0.3)
# telefon: g'o'ng'ir ovoz (telefondagi gap), "zarba"
for k in range(6):
    add(T(232) + k * 0.33, bp(noise(0.22), 500, 2500) * env(int(SR * 0.22), 0.02, 0.08), 0.06)
add(T(259), thud(46, 1.4, 0.5), 0.85); add(T(259) - 0.1, whoosh(0.25, 3500, 0.8), 0.3)
add(T(262), bp(noise(0.12), 2000, 8000) * env(int(SR * 0.12), 0.001, 0.03), 0.3)     # telefon tushadi
add(T(275), thud(120, 0.3, 0.05), 0.25)
# tomir: qon oqimi shovqini + adrenalin "vjjj"
add(T(308), fade(lp(noise(T(365) - T(308)), 250), 0.05, 0.1), 0.5)
for k in range(10): add(T(310 + k * 5), zap(0.35), 0.1)
add(T(308), riser(T(365) - T(308)), 0.15)
# falaj: urish tezlashadi, keyin past qismi to'xtaydi (uzuq-yuluq)
beats(365, 442, 13, 0.5)
add(T(395), thud(40, 1.4, 0.6), 0.5)
# shishish: cho'zilgan "g'ichirlash" va idish paydo bo'lganda zarb
add(T(450), creak(1.2), 0.12); add(T(475), creak(0.9), 0.1)
add(T(503), thud(55, 0.9, 0.3), 0.6); add(T(503), tick(1800), 0.3)
beats(443, 522, 24, 0.3)
# infarkt va nafas qisishi: tez, notekis urish + og'ir nafas
beats(522, 663, 15, 0.6)
add(T(548), thud(44, 1.6, 0.5), 0.8); add(T(548) - 0.1, whoosh(0.3, 2500, 0.8), 0.3)
for k in range(4):
    gasp = bp(noise(0.5), 600, 3500) * np.sin(np.linspace(0, np.pi, int(SR * 0.5))) ** 2
    add(T(612) + k * 0.6, gasp, 0.12)
# shifo: tekis, tinch urish, yengil "ting"
beats(663, 757, 21, 0.4)
t = t_(2.0); add(T(670), sum(np.sin(2 * np.pi * f * t) for f in (523.3, 659.3, 784.0)) / 3 * env(len(t), 0.05, 0.8), 0.12)
add(T(717), fade(lp(noise(T(757) - T(717)), 1200) * 0.3, 0.3, 0.4), 0.05)          # deraza: tashqi shovqin

out = out / max(1e-9, np.abs(out).max()) * 0.8
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "sfx.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(len(out) / SR, 2), "s")
