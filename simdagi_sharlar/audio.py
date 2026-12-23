"""Synthesized music bed + SFX for "Simdagi sharlar", mixed under the voice. usage: python3 audio.py voice.wav out_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1351 / 30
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

def engine(d, f0, f1, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / d); ph = np.cumsum(f) / SR
    s = (np.mod(ph, 1) - 0.5) + 0.6 * (np.mod(ph * 0.5, 1) - 0.5) + 0.15 * noise(d)[:n]
    return (lp_fast(s.astype(np.float32), 900) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.12) * g).astype(np.float32)
def skid(d, f0=1500):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 - 0.25 * t / d) + 40 * np.sin(2 * np.pi * 23 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return ((0.5 * np.sin(ph) + 0.3 * np.sin(1.51 * ph) + 0.35 * hp_fast(noise(d), 1800)[:n]) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.12) * 0.5).astype(np.float32)
def honk(d=0.35, f=390):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast((np.sign(np.sin(2*np.pi*f*t)) + np.sign(np.sin(2*np.pi*f*1.26*t))).astype(np.float32), 2200) * np.minimum(1, t/0.01) * np.minimum(1, (d-t)/0.04) * 0.3).astype(np.float32)
def riser(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1/f0) ** (t/d); return ((np.sin(2*np.pi*np.cumsum(f)/SR) * 0.4 + 0.4 * hp_fast(noise(d), 1500)[:n] * (t/d)) * (t/d) ** 1.2 * np.minimum(1, (d-t)/0.03)).astype(np.float32)

def zap(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; g = (np.repeat(rng.random(n // 300 + 1), 300)[:n] > 0.45)
    return ((np.sign(np.sin(2 * np.pi * 100 * t)) * 0.35 + hp_fast(noise(d), 2500)[:n] * 0.6) * g * np.minimum(1, (d - t) / 0.1) * np.minimum(1, t / 0.01)).astype(np.float32)
def chop(d, r=13, g=1.0):  # helicopter blades
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(noise(d), 420)[:n] * 2.2 * (0.5 + 0.5 * np.sin(2 * np.pi * r * t)) ** 3 * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.15) * g).astype(np.float32)
def wind(d):
    n = int(d * SR); t = np.arange(n) / SR; return ((lp_fast(noise(d), 700) * 0.9 + hp_fast(lp_fast(noise(d), 1400), 700) * (0.4 + 0.4 * np.sin(2 * np.pi * 0.9 * t))) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3)).astype(np.float32)
def chirp(f=2600):
    n = int(0.1 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(f + 1400 * np.sin(np.pi * t / 0.1)) / SR) * np.sin(np.pi * t / 0.1) * 0.4).astype(np.float32)
def roar(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR; f = 130 - 60 * t / d + 12 * np.sin(2 * np.pi * 28 * t); s = np.mod(np.cumsum(f) / SR, 1) - 0.5
    return (lp_fast((s + 0.5 * noise(d)[:n]).astype(np.float32), 1100) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.3)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 120
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(48, [60, 64, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67])][(b // 4) % 4]
    if 1020 <= fr < 1112: continue
    tense = 830 <= fr < 1020; soft = 626 <= fr < 690 or tense; bright = fr >= 1116
    if tense: prog = [(45, [57, 60, 64]), (44, [56, 59, 64])][(b // 4) % 2]
    place(music, pluck(midi(prog[0] - 12 * tense + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.2) * (0.5 if soft else 1))
    for k in (0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (24 if bright else 12)), 0.16, 0.6), t + k * beat, 0.12)
pad(1116 / 30, DUR, [midi(60), midi(64), midi(67)], 0.05)
SH = [41, 104, 155, 203, 236, 256, 312, 356, 413, 475, 542, 591, 626, 659, 686, 754, 830, 890, 928, 973, 1041, 1081, 1116, 1176, 1232, 1280, 1322]
for f in SH: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
place(sfx, zap(0.55), 0, 0.7); place(sfx, thunk(70, 0.4), 0, 1.3); place(sfx, squeak(0.5, 300, 700), F(2), 0.35); place(sfx, whoosh(0.9), F(10), 0.7); place(sfx, zap(0.4), F(22), 0.2)
place(sfx, water(1.0), F(41), 0.25); place(sfx, honk(0.2, 330), F(50), 0.2); place(sfx, engine(1.3, 90, 170), F(64), 0.35); place(sfx, honk(0.18, 470), F(84), 0.22)
for f in (106, 114, 122, 130): place(sfx, zap(0.25), F(f), 0.35)
place(sfx, zap(0.55), F(138), 0.9); place(sfx, snap(), F(138), 0.5); place(sfx, wobble(0.5, 1000, 500), F(142), 0.12)
place(sfx, slide(0.25, 900, 300), F(155), 0.25); place(sfx, thunk(55, 0.6), F(163), 1.7); place(sfx, rumble(0.7), F(163), 0.8); place(sfx, splash(0.6), F(183), 0.6); place(sfx, pop(), F(184), 0.5)
for i in range(6): place(sfx, pop(), F(203 + i * 5), 0.8); place(sfx, dink(523 * 2 ** (i / 6), 0.35), F(204 + i * 5), 0.25)
place(sfx, squeak(0.18, 900, 1100), F(236), 0.4); place(sfx, bell(0.3), F(249), 0.15)
place(sfx, honk(0.2, 420), F(258), 0.25); place(sfx, laugh(1.5, 300), F(272), 0.45); place(sfx, laugh(1.3, 200), F(280), 0.4); place(sfx, laugh(1.0, 250), F(289), 0.35)
for f in (313, 320, 327, 334, 340, 345): place(sfx, thunk(150, 0.25), F(f), 0.45); place(sfx, crunch(), F(f + 2), 0.4); place(sfx, ting(), F(f + 1), 0.15)
for f in (358, 361, 368, 372, 375, 379): place(sfx, chirp(2400 + (f % 5) * 180), F(f), 0.35)
place(sfx, roar(0.85), F(384), 0.8); place(sfx, sting()[: int(0.9 * SR)], F(384), 0.25); [place(sfx, chirp(3200 + 200 * k), F(386 + k * 2), 0.35) for k in range(6)]; place(sfx, leaves(0.7), F(386), 0.5)
place(sfx, dink(600, 0.3), F(424), 0.2); place(sfx, pop(), F(432), 0.6); place(sfx, laugh(0.7, 260), F(452), 0.25)
place(sfx, wind(2.25), F(475), 0.75); [place(sfx, creak(0.6, 120), F(f), 0.25) for f in (482, 502, 521)]
[place(sfx, thunk(85, 0.2), F(f), 0.7) for f in (546, 554, 562, 570, 578)]; place(sfx, creak(0.7, 90), F(568), 0.3)
place(sfx, creak(0.55, 170), F(590), 0.55); place(sfx, slide(0.5, 700, 180), F(590), 0.3); place(sfx, thunk(60, 0.5), F(604), 1.2); place(sfx, zap(0.5), F(606), 0.3)
[place(sfx, hp_fast(noise(0.25), 2500) * env(int(0.25 * SR), 0.01, 0.08), F(f), 0.35) for f in (630, 644, 653)]; [place(sfx, thunk(100, 0.2), F(f), 0.8) for f in (645, 655)]
[place(sfx, dink(420, 0.12), F(f), 0.25) for f in (661, 667, 673, 679)]
place(sfx, wind(1.8), F(686), 0.25); place(sfx, whoosh(0.5), F(741), 1.1); place(sfx, slide(0.4, 300, 1100), F(742), 0.2)
place(sfx, chop(2.5), F(754), 0.7); place(sfx, engine(2.4, 110, 130), F(758), 0.3); place(sfx, ting(), F(806), 0.3)
place(sfx, chop(2.0, 14), F(830), 1.0); place(sfx, water(2.0), F(830), 0.35); place(sfx, engine(1.25, 120, 210), F(890), 0.6); place(sfx, whoosh(0.8), F(906), 0.6)
place(sfx, chop(1.5, 13, 0.5), F(928), 0.6); place(sfx, dink(2400, 0.9), F(944), 0.12); place(sfx, chop(2.25, 14, 0.7), F(973), 0.6)
for i, f in enumerate((976, 988, 1000, 1011, 1020)): place(sfx, thunk(58, 0.2), F(f), 0.9)
place(sfx, riser(0.6, 400, 1600), F(1010), 0.35); place(sfx, squeak(0.25, 900, 1500), F(1029), 0.4)
place(sfx, crash(1.1), F(1045), 1.1); place(sfx, zap(0.8), F(1045), 0.9); place(sfx, thunk(50, 0.6), F(1045), 1.7); place(sfx, slide(0.85, 1300, 220), F(1057), 0.35); place(sfx, chop(0.8, 8), F(1057), 0.7)
place(sfx, splash(1.1), F(1084), 1.4); place(sfx, thunk(50, 0.5), F(1084), 1.2); place(sfx, wobble(0.8, 900, 600), F(1092), 0.12)
place(sfx, ting(), F(1116), 0.4); place(sfx, dink(1046, 0.6), F(1118), 0.25); [place(sfx, dink(784 * 2 ** (i / 6), 0.4), F(1183 + i * 2.2), 0.22) for i in range(6)]
place(sfx, chop(1.9, 13, 0.6), F(1176), 0.5); place(sfx, chop(1.6, 14), F(1232), 0.7); place(sfx, bell(0.35), F(1233), 0.2); place(sfx, slide(0.8, 260, 900), F(1246), 0.3); place(sfx, whoosh(0.8), F(1250), 1.0); place(sfx, zap(0.5), F(1240), 0.2)
place(sfx, chop(1.5, 14), F(1280), 0.5); place(sfx, engine(1.4, 120, 180), F(1284), 0.35); place(sfx, cheer(1.6), F(1290), 0.35); place(sfx, ting(), F(1337), 0.45); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.75), DUR - 0.8, 0.35)
voice = load_voice()  # used from start to end, unchanged apart from one constant gain
voice = voice / max(np.abs(voice).max(), 1e-6) * 0.6
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = (music * duck * 1.25 * 0.62 + np.tanh(sfx * 0.55 * (0.35 + 0.65 * duck)) * 0.55) * 0.56
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
print("voice/bed dB while speaking:", 20 * np.log10(np.sqrt((voice[ve > .03] ** 2).mean()) / np.sqrt((bed[ve > .03] ** 2).mean())), "peak", np.abs(voice + bed).max())
for i in range(0, 45, 3):
    s = slice(i * SR, (i + 3) * SR); print(i, round(20 * np.log10(np.sqrt((voice[s] ** 2).mean()) / np.sqrt((bed[s] ** 2).mean())), 1), end=" | ")
pcm = np.stack([voice + bed] * 2, 1); pcm = (np.clip(pcm, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("\nok", len(pcm) / SR)
