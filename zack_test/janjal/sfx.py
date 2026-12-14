# "Qiz onasi bilan urushib ketdi" videosi uchun tovush effektlari (sintez, faqat numpy) -> sfx.wav (48 kHz, mono, 10 s)
# Ishga tushirish: python3 -I zack_test/janjal/sfx.py /tmp/claude-0/audio/sfx_janjal.wav
# Kesishlarda "vush", ilgakda zarba, eshik shart ochilishi, mashina eshigi qarsillashi, dvigatel va yonidan o'tib ketish.
import sys, wave
import numpy as np

SR = 48000; DUR = 10.0
rng = np.random.default_rng(7)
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
def noise(d): return rng.standard_normal(int(SR * d))
def add(at, x, gain=1.0):
    i = int(at * SR); j = min(len(out), i + len(x))
    if j > i: out[i:j] += gain * x[: j - i]
def thud(f=60, d=0.8, decay=0.25):
    t = t_(d); sweep = f * (1 + 1.5 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(sweep) / SR) * env(len(t), 0.002, decay) + 0.3 * lp(noise(d), 400) * env(len(t), 0.002, 0.05)
def whoosh(d=0.45, fc=1600, peak=0.75):
    n = noise(d); t = t_(d); shape = np.exp(-((t / d - peak) ** 2) / 0.03)
    return hp(lp(n, fc, 2), fc * 0.25) * shape
def click(d=0.08):
    return bp(noise(d), 1500, 7000) * env(int(SR * d), 0.001, 0.01)
def engine(d, f0=38, f1=95):                         # dvigatel: past chastotali "arra" + shovqin, aylanish oshadi
    t = t_(d); f = f0 + (f1 - f0) * (t / d) ** 1.5
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 16))
    x = lp(saw, 900) + 0.25 * lp(noise(d), 600)
    return x * np.minimum(1, t / 0.15)

add(0, 0.006 * lp(noise(DUR), 300))                  # xona shovqini (room tone)
add(0, thud(48, 0.9, 0.35), 0.9)                     # ILGAK: zarba bilan boshlanadi
add(0.02, whoosh(0.3, 2500, 0.1), 0.5)
for f in (27, 59, 91, 146, 207):                     # kesishlar
    add(T(f) - 0.33, whoosh(0.4, 1800), 0.55)
add(T(90), thud(85, 0.5, 0.12), 0.8)                 # eshik shart ochiladi
add(T(90), bp(noise(0.25), 200, 3000) * env(int(SR * 0.25), 0.002, 0.06), 0.5)
for f in (97, 106, 115, 124, 133, 142):              # qadam tovushlari (asfalt/beton)
    add(T(f), bp(noise(0.09), 150, 2500) * env(int(SR * 0.09), 0.002, 0.02), 0.25)
add(T(150), click(), 0.5)                            # mashina eshigi tutqichi
add(T(202), thud(70, 0.7, 0.18), 1.0)                # eshik qarsillab yopiladi
add(T(202), bp(noise(0.3), 300, 4000) * env(int(SR * 0.3), 0.001, 0.04), 0.6)
e = engine(T(241) - T(204)); add(T(204), e / np.abs(e).max(), 0.35)
d = 1.2; t = t_(d)                                   # yonidan "vush" etib o'tish (~232-kadr)
pas = bp(noise(d), 200, 5000) * np.exp(-((t - 0.55) ** 2) / 0.04)
add(T(232) - 0.55, pas / np.abs(pas).max(), 0.6)

out = np.tanh(out * 1.2) * 0.9
fn = sys.argv[1] if len(sys.argv) > 1 else "sfx_janjal.wav"
with wave.open(fn, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())
print("ok", fn, DUR, "s")
