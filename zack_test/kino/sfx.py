# "Kinoda o'rindiqni tepgan bola" uchun tovush effektlari (sintez) -> sfx.wav (48 kHz, mono)
# Ishga tushirish: /tmp/claude-0/wvenv/bin/python -I zack_test/kino/sfx.py /tmp/claude-0/audio/sfx_kino.wav
# Zarba kadrlari kino.py dan (KICKS — render logida chiqadi, BEDKICKS = 707 dan har 7 kadr).
import sys, wave
import numpy as np
SR = 48000; DUR = 31.25
rng = np.random.default_rng(3)
out = np.zeros(int(SR * DUR))
def T(f): return (f - 1) / 24.0
def t_(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, decay=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / decay)
def lp(x, fc, n=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 2) ** (n / 2), len(x))
def hp(x, fc): return x - lp(x, fc, 1)
def noise(d): return rng.standard_normal(int(SR * d))
def add(at, x, g=1.0):
    i = int(at * SR); j = min(len(out), i + len(x))
    if j > i: out[i:j] += g * x[: j - i]
def thud(f=70, d=0.5, decay=0.12):
    t = t_(d); sw = f * (1 + 1.2 * np.exp(-t / 0.02))
    return np.sin(2 * np.pi * np.cumsum(sw) / SR) * env(len(t), 0.001, decay) + 0.5 * lp(noise(d), 900) * env(len(t), 0.001, 0.03)
def whoosh(d=0.6, fc=1500, peak=0.6):
    t = t_(d); sh = np.exp(-((t / d - peak) ** 2) / 0.025); return hp(lp(noise(d), fc, 2), fc * 0.25) * sh
def car_pass(d=2.8):
    t = t_(d); f = 55 + 8 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR; eng = sum(np.sin(k * ph) / k for k in range(1, 8))
    road = lp(noise(d), 700) * 0.8
    e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4)
    return (lp(eng, 400) * 0.6 + road) * e
KICKS = [16, 31, 46, 60, 75, 90, 105, 120, 135, 149, 164, 179, 194, 209, 224, 238, 253, 268, 283, 298, 312, 327, 342, 357, 372, 386, 401, 416]
for f in KICKS: add(T(f), thud(80, 0.4, 0.08), 0.45)
for f in range(707, 751, 7): add(T(f), thud(55, 0.6, 0.15), 0.8); add(T(f) + 0.02, lp(noise(0.15), 2500) * env(int(SR * 0.15), 0.001, 0.04), 0.15)
for f in (157, 323, 426, 493, 565, 603, 661, 704): add(T(f) - 0.25, whoosh(0.5), 0.22)       # kesishlar
add(T(426), car_pass(2.8), 0.5)
# kinoteatr fon shovqini (past g'uvullash), oq-qora qismda pasayadi
amb = lp(noise(13.4), 300) * 0.06; amb[int(6.5 * SR):] *= 0.5; add(0, amb)
# yotoqxona: soat chiqillashi
for k in range(int((DUR - T(565)) / 0.5)): add(T(565) + k * 0.5, hp(noise(0.01), 3000) * env(int(SR * 0.01), 0.0005, 0.002), 0.08)
out = out / max(1e-6, np.abs(out).max()) * 0.7
with wave.open(sys.argv[1], "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", sys.argv[1])
