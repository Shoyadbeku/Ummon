"""Musiqa va effektlar (sintez), ovoz ostida. Ishlatish: python3 audio.py ovoz.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1198 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).copy()
    out = np.zeros(N, np.float32); out[:min(N, len(v))] = v[:N]; return out

def env(n, a=0.005, r=0.2, sus=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e

def lp(x, k):  # one-pole low-pass, k in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    # FFT brick-ish low-pass (fast, fine for beds)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N and j > i: buf[i:j] += sig[: j - i] * gain

midi = lambda m: 440 * 2 ** ((m - 69) / 12)

def pluck(f, dur=0.35, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(6))
    return (s * env(n, 0.003, dur * 0.35)).astype(np.float32)
def brass(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        ph = 2 * np.pi * f * t + 0.003 * np.sin(2 * np.pi * 5 * t)
        s += sum(np.sin((k + 1) * ph) / (k + 1) ** 1.3 for k in range(8))
    a = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15).clip(0)
    return lp_fast((s * a).astype(np.float32), 1800) / len(fs)
def drum(kind):
    if kind == "kick":
        n = int(0.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t * 28) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.5
    return hp_fast(s.astype(np.float32), 300)

def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def thunk(f0=90, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 + 0.6 * np.exp(-t * 40))) * np.exp(-t * 14) + lp_fast(noise(d), 1200) * np.exp(-t * 30) * 0.5).astype(np.float32)
def rumble(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 160) * 3 * np.minimum(1, t / 0.15) * np.exp(-t / (d * 0.45))
    return s.astype(np.float32)
def crash(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(14):
        tk = rng.uniform(0, d * 0.6); i = int(tk * SR); g = thunk(rng.uniform(60, 160), 0.35) * rng.uniform(0.3, 0.9)
        s[i:i + len(g)] += g[: n - i]
    s += lp_fast(noise(d), 2500) * np.exp(-t * 3) * 0.25
    return s
def cuckoo():
    out = []
    for f, d in [(740, 0.16), (587, 0.24)]:
        n = int(d * SR); t = np.arange(n) / SR
        out.append(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.01) * np.exp(-t * 6)); out.append(np.zeros(int(0.06 * SR)))
    return np.concatenate(out).astype(np.float32)
def scrape(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    s = noise(d) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) * np.sin(np.pi * t / d)
    s = hp_fast(lp_fast(s, 5000), 1500)
    ring = np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 3) * 0.2
    return (s * 0.6 + ring).astype(np.float32)
def ting():
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 4), (3136, 6), (4186, 8)]) * 0.3).astype(np.float32)
def sting():
    n = int(2.0 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * 41 * t) * np.exp(-t * 1.5) * 1.2
    hit = lp_fast(noise(2.0), 900) * np.exp(-t * 6) * 0.8
    stab = brass([midi(45), midi(48), midi(51)], 1.4); s = low + hit; s[: len(stab)] += stab * 2.2 * np.exp(-np.arange(len(stab)) / SR * 2)
    return s.astype(np.float32)
def creak(d=0.6, f0=140):
    n = int(d * SR); t = np.arange(n) / SR
    rate = f0 * (1 + 0.35 * np.sin(2 * np.pi * 1.3 * t / d))
    ph = np.cumsum(rate) / SR; pulses = (np.mod(ph, 1) < 0.08).astype(np.float32)
    s = lp_fast(pulses * (0.6 + 0.4 * rng.random(n).astype(np.float32)), 2200) * np.sin(np.pi * t / d)
    return hp_fast(s, 200) * 2.5
def snap():
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 800) * np.exp(-t * 18) * 1.4 + np.pad(thunk(120, 0.4), (0, n - int(0.4 * SR))) * 0.6).astype(np.float32)
def splash(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 4000) * (np.exp(-t * 4) * np.minimum(1, t / 0.01)) + lp_fast(noise(d), 400) * np.exp(-t * 7) * 1.5
    return s.astype(np.float32)
def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)
def snore(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    buzz = (np.mod(np.cumsum(60 + 25 * np.sin(np.pi * t / d)) / SR, 1) < 0.3).astype(np.float32)
    return (lp_fast(buzz * 0.5 + noise(d) * 0.15, 700) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
def leaves(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 6000), 2500) * (0.3 + 0.3 * np.sin(2 * np.pi * 0.7 * t) ** 2) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)).astype(np.float32)
def water(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * 0.5 + hp_fast(lp_fast(noise(d), 3000), 1200) * 0.15 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))).astype(np.float32)




F = lambda f: f / 30
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)
def squeak(d=0.5, f0=500, f1=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 40 * np.sin(2 * np.pi * 9 * t)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) * 0.25).astype(np.float32)

def pad(t0, t1, fs, gain, cutoff=700):
    n = int((t1 - t0) * SR); td = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.3) * np.minimum(1, (n / SR - td) / 0.3); place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
def tick(k): return (np.sin(2 * np.pi * (1900 if k % 2 else 2400) * np.arange(1800) / SR) * np.exp(-np.arange(1800) / 260)).astype(np.float32)
def laugh(d=1.4, f0=260):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32); m = int(0.14 * SR); tt = np.arange(m) / SR
    for k in range(int(d / 0.2)):
        i = int(k * 0.2 * SR + rng.uniform(0, 0.03) * SR)
        if i + m > n: break
        f = f0 * (1 - 0.15 * k / (d / 0.2)) * (1 + 0.1 * np.exp(-tt * 20)); s[i:i + m] += lp_fast((np.mod(np.cumsum(f) / SR, 1) < 0.35).astype(np.float32) + noise(0.14)[:m] * 0.3, 1600) * np.sin(np.pi * tt / 0.14) ** 2
    return s * np.exp(-t * 0.8)
def wobble(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 60 * np.sin(2 * np.pi * 5 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.2) * 0.4).astype(np.float32)
def crunch():
    n = int(0.12 * SR); t = np.arange(n) / SR; return (hp_fast(noise(0.12), 900) * (np.mod(t * 70, 1) < 0.5) * np.exp(-t * 25)).astype(np.float32)
def bell(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t) for f in (1800, 2650, 3900)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.minimum(1, (d - t) / 0.3) * 0.15).astype(np.float32)
def steps(a, b, gap=5, g=0.22):
    for k, f in enumerate(range(a, b, gap)): place(sfx, thunk(200 + 40 * (k % 2), 0.1), F(f), g)

def dink(f0, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; return ((np.sin(2*np.pi*f0*t) + 0.4*np.sin(4*np.pi*f0*t)) * np.exp(-t*9)).astype(np.float32)
def cheer(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 2600), 500) * (0.7 + 0.3*np.sin(2*np.pi*7*t)) * np.minimum(1, t/0.12) * np.minimum(1, (d-t)/0.7)).astype(np.float32)
def slide(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1/f0) ** (t/d); return (np.sin(2*np.pi*np.cumsum(f)/SR) * np.minimum(1, t/0.03) * np.minimum(1, (d-t)/0.08) * 0.4).astype(np.float32)
def zap(d=0.18):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 1800) * (np.sin(2*np.pi*83*t) > 0.1) * np.exp(-t*14) * 0.8 + np.sign(np.sin(2*np.pi*118*t)) * np.exp(-t*18) * 0.12).astype(np.float32)
def motor(d, f0=120, f1=210):  # card / cash feeder
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d; return (lp_fast(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)).astype(np.float32), 1400) * np.minimum(1, t/0.02) * np.minimum(1, (d-t)/0.05) * 0.35).astype(np.float32)
def beep(f, d=0.1):
    n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2*np.pi*f*t) * np.minimum(1, t/0.004) * np.minimum(1, (d-t)/0.02) * 0.5).astype(np.float32)
def buzzer(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast((np.sign(np.sin(2*np.pi*155*t)) + np.sign(np.sin(2*np.pi*164*t))).astype(np.float32), 1500) * np.minimum(1, t/0.01) * np.minimum(1, (d-t)/0.05) * 0.4).astype(np.float32)
def flick(): return (hp_fast(noise(0.05), 2200) * np.exp(-np.arange(int(0.05*SR)) / SR * 90)).astype(np.float32)
def grumble(d=1.5):  # angry crowd without words
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(7):
        f = rng.uniform(95, 210) * (1 + 0.18 * np.sin(2*np.pi*rng.uniform(2, 5)*t + k)); s += lp_fast((np.mod(np.cumsum(f)/SR, 1) < 0.3).astype(np.float32) - 0.3, rng.uniform(500, 1100)) * (0.5 + 0.5*np.sin(2*np.pi*rng.uniform(2.5, 5)*t + k*2)) ** 2
    return s * np.minimum(1, t/0.1) * np.minimum(1, (d-t)/0.3) * 0.35
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    old = 593 <= fr < 850; prog = ([(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])] if not old else [(38, [57, 62, 65]), (43, [58, 62, 67]), (45, [57, 61, 64]), (38, [57, 62, 65])])[(b // 4) % 4]
    if 120 <= fr < 138 or 1112 <= fr < 1126: continue
    drop = fr >= 1148; soft = 528 <= fr < 700
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.36, 0.45), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.5 if soft else 1))
    for k in range(4):
        if soft and k % 2: continue
        place(music, pluck(midi(prog[1][(b * 2 + k) % 3] + 12), 0.14, 0.7), t + k * beat / 4, 0.10)
    if drop and b % 2 == 0: place(music, brass([midi(m) for m in prog[1]], beat * 0.9), t, 0.2)
SHOTS = [34, 86, 138, 184, 264, 322, 357, 430, 481, 528, 593, 653, 702, 742, 788, 824, 850, 919, 971, 1025, 1056, 1148]
for f in SHOTS: place(sfx, whoosh(0.42), F(f) - 0.17, 0.5)
# hook: sparks, flying card
for f, g in ((0, 0.9), (4, 0.7), (9, 0.6), (18, 0.6), (25, 0.5)): place(sfx, zap(), F(f), g)
place(sfx, whoosh(0.6), F(4), 1.0); place(sfx, laugh(0.6, 330), F(12), 0.35)
place(sfx, grumble(1.75), F(34), 0.6)
for f in range(36, 84, 3): place(sfx, flick(), F(f), 0.22)
for i in range(3): place(sfx, beep(1100, 0.08), F(88 + i * 4), 0.2)
place(sfx, motor(0.42), F(98), 0.5); place(sfx, slide(0.16, 700, 200), F(122), 0.5); place(sfx, thunk(80, 0.35), F(126), 1.2); place(sfx, buzzer(), F(127), 0.4)
place(sfx, slide(0.45, 300, 800), F(156), 0.3); place(sfx, thunk(120, 0.25), F(171), 0.9); place(sfx, ting(), F(172), 0.4)
for f in (185, 188): place(sfx, beep(1320, 0.07), F(f), 0.25)
place(sfx, motor(0.36, 150, 260), F(190), 0.5); place(sfx, ting(), F(200), 0.3); place(sfx, pop(), F(220), 0.7); place(sfx, motor(0.32), F(236), 0.5); place(sfx, dink(1568, 0.4), F(245), 0.3); place(sfx, pop(), F(256), 0.6)
place(sfx, creak(0.5, 120), F(268), 0.25)
for f, p in ((304, 210), (307, 300), (311, 170)): place(sfx, laugh(1.0, p), F(f), 0.4)
for f, p in ((322, 180), (326, 290), (331, 230)): place(sfx, laugh(1.2, p), F(f), 0.45)
steps(357, 424, 4, 0.3); place(sfx, pop(), F(366), 0.6)
for f in range(452, 478, 2): place(sfx, flick(), F(f), 0.5)
place(sfx, pop(), F(451), 0.8); place(sfx, bell(0.5), F(452), 0.35); place(sfx, cheer(1.0), F(453), 0.3)
place(sfx, slide(0.28, 1200, 350), F(484), 0.35); place(sfx, crash(0.7), F(493), 0.35); place(sfx, thunk(65, 0.45), F(493), 1.4); place(sfx, slide(0.4, 600, 220), F(508), 0.3)
place(sfx, wobble(1.9, 420, 640), F(530), 0.22)
for i in range(4): place(sfx, pop(), F(530 + i * 3), 0.45)
for f in (612, 618, 624): place(sfx, motor(0.3, 90, 140), F(f), 0.35)
for i in range(5): place(sfx, beep([700, 880][i % 2], 0.07), F(598 + i * 5), 0.14)
steps(653, 702, 2, 0.24); place(sfx, cheer(1.6), F(653), 0.25)
place(sfx, motor(0.32, 90, 150), F(704), 0.5)
for f in (722, 724, 726): place(sfx, flick(), F(f), 0.7)
place(sfx, ting(), F(723), 0.4); place(sfx, beep(520, 0.12), F(732), 0.2)
steps(742, 755, 3, 0.35); place(sfx, snap(), F(755), 0.7); place(sfx, cheer(1.2), F(755), 0.6); place(sfx, brass([midi(60), midi(64), midi(67), midi(72)], 0.6), F(757), 0.3)
steps(788, 823, 6, 0.3)
for f in (792, 802, 812, 820): place(sfx, beep(620, 0.12), F(f), 0.28)
place(sfx, slide(0.3, 900, 300), F(825), 0.3); place(sfx, thunk(150, 0.25), F(835), 0.9); place(sfx, slide(0.3, 420, 260), F(839), 0.25)
for i in range(6): place(sfx, thunk(62, 0.4), F(853 + i * 12), 0.95); place(sfx, hp_fast(noise(0.16), 2500) * np.exp(-np.arange(int(0.16*SR))/SR*22).astype(np.float32), F(856 + i * 12), 0.22)
place(sfx, motor(2.2, 70, 74), F(850), 0.22)
for i in range(34): place(sfx, flick(), F(919 + i * 1.5), 0.55); place(sfx, thunk(160 + (i * 37) % 110, 0.12), F(920 + i * 1.5), 0.22)
place(sfx, rumble(1.6), F(919), 0.35)
for f in (975,): place(sfx, motor(0.34, 150, 240), F(f), 0.45)
for f in (988, 993, 998, 1003): place(sfx, creak(0.14, 220), F(f), 0.5); place(sfx, thunk(210, 0.12), F(f), 0.45)
for f in (1010, 1018): place(sfx, beep(980, 0.09), F(f), 0.25)
place(sfx, pop(), F(1031), 0.8); place(sfx, thunk(240, 0.12), F(1034), 0.8); place(sfx, motor(0.28), F(1038), 0.5); place(sfx, ting(), F(1040), 0.4); place(sfx, thunk(110, 0.25), F(1045), 0.6); place(sfx, pop(), F(1050), 0.6)
place(sfx, rumble(1.4), F(1066), 0.3); place(sfx, creak(0.6, 100), F(1100), 0.35)
place(sfx, thunk(70, 0.4), F(1115), 1.2); place(sfx, slide(0.8, 1300, 160), F(1116), 0.35)
for i in range(26): place(sfx, flick(), F(1116 + i * 0.9), 0.6)
place(sfx, splash(0.8), F(1118), 0.35); place(sfx, dink(1318, 0.5), F(1140), 0.35)
place(sfx, cheer(1.4), F(1152), 0.4); place(sfx, ting(), F(1152), 0.35); place(sfx, dink(1760, 0.4), F(1177), 0.35); place(sfx, brass([midi(48), midi(60), midi(64), midi(69)], 0.7), DUR - 0.75, 0.3)
voice = load_voice()  # ovozga hech qanday ishlov berilmaydi (kuchaytirish ham yo'q)
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); talk = np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * (1 - 0.55 * talk) * 0.92 + sfx * (1 - 0.25 * talk) * 0.42
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
# limiter faqat fonda: ovoz + fon 0.84 dan oshmasin
g = np.clip((0.84 - np.abs(voice)).clip(0.004) / np.maximum(np.abs(bed), 1e-6), 0, 1); m = int(0.004 * SR)
pad_ = np.pad(g, (m, m), constant_values=1); g = np.lib.stride_tricks.sliding_window_view(pad_, 2 * m + 1).min(1); g = np.convolve(np.pad(g, (m // 2, m // 2), "edge"), np.ones(m // 2 * 2 + 1) / (m // 2 * 2 + 1), "valid")
bed = bed * g; mix = voice + bed
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x[talk > 0.5] ** 2)))
print("ovoz %.1f dB, fon %.1f dB, cho'qqi %.3f" % (rms(voice), rms(bed), np.abs(mix).max()))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
