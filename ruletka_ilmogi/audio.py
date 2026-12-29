"""Synthesized music bed + SFX for "Ruletka ilmog'i". Usage: python3 audio.py voice.wav mix_raw.wav  (the voice itself is only scaled, never processed)"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1232 / 30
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
def boing(d=0.6, f0=170):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.35 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 5)); return ((np.sin(2*np.pi*np.cumsum(f)/SR) + 0.5*np.sin(4*np.pi*np.cumsum(f)/SR)) * np.exp(-t * 6)).astype(np.float32)
def clank(f0=1250, d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(a*np.sin(2*np.pi*f0*k*t)*np.exp(-t*q) for k, a, q in [(1, 1, 16), (1.51, .6, 22), (2.37, .5, 28), (3.1, .3, 34)]) * 0.5 + hp_fast(noise(d), 2500) * np.exp(-t * 60) * 0.5).astype(np.float32)
def zip_(d, up=True):
    n = int(d * SR); t = np.arange(n) / SR; u = t / d if up else 1 - t / d; f = 45 + 130 * u; c = (np.mod(np.cumsum(f) / SR, 1) < 0.2).astype(np.float32); return (hp_fast(lp_fast(c + noise(d) * 0.35, 5200), 900) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.03) * 0.7).astype(np.float32)
def hum(d):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(noise(d), 300) * 0.8 + 0.25 * np.sin(2*np.pi*55*t) + 0.12 * np.sin(2*np.pi*110*t)).astype(np.float32) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.15)
def birds(d):
    s = np.zeros(int(d * SR), np.float32); t0 = 0.1
    while t0 < d - 0.3: c = slide(0.09, rng.uniform(2600, 3400), rng.uniform(3400, 4300)); i = int(t0 * SR); s[i:i+len(c)] += c[:len(s)-i]; t0 += rng.uniform(0.12, 0.5)
    return s
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 26 <= fr < 40 or 580 <= fr < 604 or 1196 <= fr < 1214: continue  # breaths before the big moments
    dark = 480 <= fr < 590 or 1060 <= fr < 1196; bright = 604 <= fr < 1060
    prog = ([(45, [57, 60, 64]), (41, [57, 60, 65]), (43, [59, 62, 67]), (40, [56, 59, 64])] if dark else [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])])[(b // 4) % 4]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.4, 0.4), t, 0.36)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.38 if b % 2 == 0 else 0.16))
    place(music, tick(b), t + 0.5 * beat, 0.05)
    for k in (0, 1, 2, 3):
        if bright or k % 2: place(music, pluck(midi(prog[1][(b * 3 + k) % 3] + 12), 0.18, 0.55), t + k * beat / 4, 0.09)
    if b % 4 == 0: pad(t, min(DUR, t + 4 * beat), [midi(m) for m in prog[1]], 0.035)
CUTS = [46, 97, 167, 239, 282, 337, 380, 446, 480, 542, 590, 658, 731, 786, 857, 900, 964, 1015, 1060, 1117, 1174]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
S = lambda sig, f, g: place(sfx, sig, F(f), g)
# hook: blade lashes out, rattles, snaps back
S(clank(900, 0.5), 0, 0.5); S(boing(0.8), 0, 0.35); S(zip_(0.18), 0, 0.3)
for k in range(5, 25, 3): S(clank(1100 + 60 * (k % 4), 0.12), k, 0.3)
S(zip_(0.33), 26, 0.9); S(clank(700, 0.4), 36, 0.9); S(thunk(90, 0.3), 36, 0.9)
S(hum(51 / 30), 46, 0.22); steps(46, 78, 8, 0.25)
for f in range(50, 97, 12): S(clank(500, 0.1), f, 0.12)
S(ting(), 98, 0.3); S(slide(0.8, 500, 260), 119, 0.18); S(thunk(60, 0.5), 144, 1.4); S(clank(420, 0.6), 144, 0.7); S(creak(0.35, 90), 148, 0.3); S(pop(), 157, 0.6); S(slide(0.3, 300, 600), 160, 0.25)
import math
for k in range(9): S(clank(1500 if k % 2 else 1200, 0.12), 167 + 4.36 + k * 8.727, 0.32)
S(pop(), 192, 0.5); S(pop(), 196, 0.5)
S(hum(43 / 30), 239, 0.2); S(pop(), 258, 0.4); S(squeak(0.25, 500, 800), 262, 0.3)
S(bell(0.35), 283, 0.3); steps(284, 306, 5, 0.22); S(clank(1300, 0.15), 306, 0.25)
S(zip_(0.55), 339, 0.55); S(clank(1200, 0.25), 356, 0.5)
for f in range(362, 380, 5): S(clank(1500, 0.08), f, 0.18)
for f in range(384, 446, 7): S(clank(1300 + 200 * (f % 2), 0.1), f, 0.2)
S(squeak(0.4, 700, 400), 415, 0.4); S(laugh(1.1, 230), 446, 0.55); S(laugh(1.0, 330), 449, 0.4); S(laugh(0.9, 180), 452, 0.4); S(cheer(1.0), 447, 0.12)
for h in (517, 534): S(whoosh(0.25), h - 6, 0.4); S(clank(800, 0.5), h, 0.9); S(thunk(110, 0.3), h, 0.9)
for h in (548, 563, 577): S(whoosh(0.25), h - 6, 0.5); S(clank(520, 0.6), h, 0.9); S(thunk(65, 0.45), h, 1.3); S(boing(0.5, 210), h + 2, 0.4)
S(ting(), 604, 0.6); S(brass([midi(60), midi(64), midi(67)], 0.5), 603, 0.25); S(squeak(0.12, 600, 500), 640, 0.3); S(squeak(0.12, 600, 500), 648, 0.3)
for i in range(16): S(tick(i), 660 + i * 3.4, 0.22)
for i in range(6): S(dink(523 * 2 ** (i * 2 / 12), 0.3), 664 + i * 8, 0.16)
S(ting(), 712, 0.35)
S(birds(54 / 30), 731, 0.10); S(zip_(0.65), 742, 0.6); S(clank(1200, 0.2), 763, 0.5); S(thunk(190, 0.15), 765, 0.5)
S(slide(0.45, 260, 620), 803, 0.45); S(clank(900, 0.3), 816, 0.7); S(pop(), 804, 0.5); S(pop(), 828, 0.5)
for f in (830, 840, 850): S(dink(990, 0.2), f, 0.2)
S(slide(0.45, 350, 800), 858, 0.25); S(pop(), 870, 0.7); S(whoosh(0.5), 870, 0.8); S(ting(), 874, 0.45)
S(zip_(0.55), 916, 0.55); S(thunk(130, 0.25), 934, 0.9); S(clank(1000, 0.2), 934, 0.4)
S(thunk(100, 0.3), 976, 0.8); S(slide(0.45, 620, 260), 979, 0.45); S(clank(800, 0.35), 993, 0.8)
S(slide(0.5, 350, 800), 1018, 0.25); S(ting(), 1036, 0.55); S(dink(1047, 0.4), 1036, 0.4); S(dink(1568, 0.5), 1040, 0.4)
S(hp_fast(noise(0.8), 3000) * np.exp(-np.arange(int(0.8 * SR)) / SR * 6), 1060, 0.35); S(ting(), 1062, 0.35); S(whoosh(0.3), 1081, 0.6)
for k in range(5): S(clank(1500 - 130 * k, 0.12), 1080 + k * 2, 0.35)
S(clank(600, 0.4), 1088, 0.8); S(creak(0.6, 110), 1094, 0.45); S(creak(0.5, 130), 1104, 0.35)
S(pop(), 1118, 0.4); S(creak(0.3, 120), 1126, 0.5); S(thunk(120, 0.3), 1133, 0.8); S(snap(), 1145, 0.6); S(creak(0.3, 150), 1151, 0.4)
for i in range(8): S(thunk(140 + 15 * (i % 4), 0.18), 1156 + i * 2.2, 0.4)
S(wobble(0.5, 700, 400), 1158, 0.2)
S(creak(0.75, 80), 1176, 0.7); S(slide(0.4, 900, 300), 1196, 0.3); S(crash(1.0), 1199, 0.5); S(rumble(1.1), 1204, 0.4); S(thunk(55, 0.5), 1211, 0.8)
S(squeak(0.2, 500, 350), 1221, 0.3)
voice = load_voice(); voice = voice / np.abs(voice).max() * 0.85   # one constant gain
ve = np.abs(voice); k = int(0.08 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); act = np.clip(ve / (ve.max() * 0.22), 0, 1)
bed = np.tanh(music * (1 - 0.5 * act)) * 0.42 + np.tanh(sfx * (1 - 0.55 * act)) * 0.32
g0 = np.ones(N); g0[:int(0.5 * SR)] = np.linspace(0.45, 1, int(0.5 * SR)); bed *= g0  # the first word stays clear
# duck: while a word is spoken the bed stays at least ~7 dB under the voice around it
def _win(x, k): return np.lib.stride_tricks.sliding_window_view(np.pad(x, (k // 2, k - 1 - k // 2), "edge"), k)
maximum_filter1d, minimum_filter1d, uniform_filter1d = (lambda x, k: _win(x, k).max(1)), (lambda x, k: _win(x, k).min(1)), (lambda x, k: _win(x, k).mean(1))
H = SR // 200
def env(x, k): e = np.sqrt(np.add.reduceat(x.astype(np.float64) ** 2, np.arange(0, N, H)) / H); return np.sqrt(uniform_filter1d(e ** 2, k))
ev, eb = env(voice, 24), env(bed, 12)
near = maximum_filter1d(ev, 20)
need = np.where(near > ev.max() * 0.08, np.minimum(1, 0.42 * near / (eb + 1e-9)), 1)
duck = uniform_filter1d(minimum_filter1d(need, 9), 7)
bed *= np.interp(np.arange(N) / H, np.arange(len(duck)), duck).astype(np.float32)
fade = int(0.06 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); m = act > 0.6
print("nutq paytida: ovoz %.1f dB, fon %.1f dB, farq %.1f dB" % (db(voice[m]), db(bed[m]), db(voice[m]) - db(bed[m])))
mix = voice + bed; mix /= max(1, np.abs(mix).max() / 0.98)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
