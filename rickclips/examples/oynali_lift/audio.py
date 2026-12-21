"""Synthesized music bed + SFX for the mirror-elevator short, mixed under voice.mp3."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1163 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/voice_raw.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32)
BPM = 104; beat = 60 / BPM
def epiano(f, dur=1.2, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6)) + 0.18 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 4)
    s *= (1 + 0.12 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / 0.006) * np.exp(-t / (dur * 0.45))
    return (s * vel).astype(np.float32)
def bassn(f, dur=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 8)
    return (s * np.minimum(1, t / 0.01) * np.exp(-t / (dur * 0.5))).astype(np.float32)
def shaker(d=0.08):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 5000) * np.sin(np.pi * t / d) ** 2 * 0.5).astype(np.float32)
def rim():
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 90) + hp_fast(noise(0.06), 2000) * np.exp(-t * 70) * 0.4).astype(np.float32)
def flute(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t + 0.004 * np.sin(2 * np.pi * 5.5 * t) * f / 100
    s = np.sin(ph) + 0.12 * np.sin(2 * ph) + lp_fast(noise(dur), 3000) * 0.03
    return (s * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08).clip(0) * 0.8).astype(np.float32)
# I-vi-ii-V in F, maj7 voicings: the boring-but-sweet "elevator music"
CH = [(53, [57, 60, 64, 67]), (50, [57, 60, 62, 65]), (55, [58, 62, 65, 67]), (48, [58, 60, 64, 67])]
MEL = [72, 69, 67, 69, 72, 74, 72, 69, 65, 67, 69, 67, 64, 65, 67, 72]
def muzak(t0, t1, gain=1.0, bar0=0, mel=True, rate=1.0, drums=True):
    bt = beat / rate; bar = bar0; tt = t0
    while tt < t1 - 0.05:
        root, ch = CH[bar % 4]
        for b2 in (0, 1.5, 2.5):
            if tt + b2 * bt < t1: place(music, sum(epiano(midi(m), bt * 1.6, 0.25) for m in ch), tt + b2 * bt, 0.11 * gain)
        for b2, m in ((0, root), (1.5, root + 7), (2, root + 7), (3.5, root)):
            if tt + b2 * bt < t1: place(music, bassn(midi(m - 12), bt * 0.9), tt + b2 * bt, 0.32 * gain)
        if drums:
            for k in range(8):
                if tt + k * bt / 2 < t1: place(music, shaker(), tt + k * bt / 2, (0.14 if k % 2 else 0.08) * gain)
            for b2 in (0, 1.5, 3, 4.5 - 4 if bar % 2 else 2.5):
                if 0 <= b2 < 4 and tt + b2 * bt < t1: place(music, rim(), tt + b2 * bt, 0.1 * gain)
        if mel:
            for k in range(4):
                m = MEL[(bar * 4 + k) % len(MEL)]
                if tt + k * bt < t1 and (bar + k) % 3 != 2: place(music, flute(midi(m), bt * 0.92), tt + k * bt, 0.07 * gain)
        bar += 1; tt += bt * 4
def cut(t, d=0.2):
    i0 = int(t * SR); i1 = min(N, int((t + d) * SR)); music[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 2; music[i1:] = 0
def pad(t0, t1, fs, gain, cutoff=700):
    dn = int((t1 - t0) * SR); td = np.arange(dn) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.6) * np.minimum(1, (dn / SR - td) / 0.3)
    place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
# 0-38 city: punchy start chord, then the lobby muzak (boring!) through the complaints and the mock scenes
place(music, sum(epiano(midi(m), 1.3, 0.3) for m in (53, 57, 60, 64, 69)), 0.0, 0.2)
muzak(F(36), F(134), 0.9, mel=True)
pad(F(134), F(206), [87.3, 130.8, 174.6], 0.05)  # roof: airy pad
muzak(F(206), F(451), 1.0, bar0=0)
# shaft + old motor: the same muzak, sagging and slowed down
muzak(F(451), F(602), 0.55, bar0=1, rate=0.62, drums=False)
music_tmp = music.copy()
i0, i1 = int(F(451) * SR), int(F(602) * SR); seg = music[i0:i1].copy(); idx = np.arange(len(seg)) * (1 - 0.12 * np.arange(len(seg)) / len(seg))
music[i0:i1] = np.interp(idx, np.arange(len(seg)), seg).astype(np.float32)
# week time-lapse riser
pad(F(602), F(653), [174.6, 220, 261.6, 329.6], 0.05, 2500)
# quiet: phone carries it; then a hush
muzak(F(754), F(1040), 1.05, bar0=0)
# fast + finale: double time, brighter
muzak(F(1040), DUR - 0.9, 1.15, bar0=2, rate=1.5)
place(music, sum(epiano(midi(m), 2.2, 0.35) for m in (53, 60, 64, 69, 72, 76)), DUR - 1.0, 0.2)
sfx = np.zeros(N, np.float32)
def engine(d, f0=92, gain_env=None):
    n = int(d * SR); t = np.arange(n) / SR
    saw = 2 * np.mod(f0 * t, 1) - 1; s = lp_fast((saw + 0.6 * np.sign(np.sin(2 * np.pi * f0 * 1.5 * t))).astype(np.float32), 700)
    s = s * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t)); return (s * (gain_env(t) if gain_env else 1)).astype(np.float32)
def chirp():
    n = int(0.18 * SR); t = np.arange(n) / SR; f = 3200 + 1400 * np.sin(np.pi * t / 0.18)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.18) * 0.25).astype(np.float32)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)
def sigh(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * np.sin(np.pi * t / d) ** 2 * 0.5).astype(np.float32)
def cheer(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = hp_fast(lp_fast(noise(d), 3000), 500) * np.minimum(1, t / 0.15) * np.exp(-t * 1.4)
    for k in range(5):
        f0 = rng.uniform(380, 620); s += np.sin(2 * np.pi * f0 * t * (1 + 0.05 * np.sin(2 * np.pi * 6 * t))) * np.exp(-t * 2.2) * 0.08
    return s.astype(np.float32)
def cash():
    return np.concatenate([thunk(160, 0.12) * 0.6, ting()])

def laugh(d=1.4, f0=260):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(int(d / 0.2)):
        i = int(k * 0.2 * SR + rng.uniform(0, 0.03) * SR); m = int(0.14 * SR)
        if i + m > n: break
        tt = np.arange(m) / SR; f = f0 * (1 - 0.15 * k / (d / 0.2)) * (1 + 0.1 * np.exp(-tt * 20))
        buzz = (np.mod(np.cumsum(f) / SR, 1) < 0.35).astype(np.float32)
        s[i:i + m] += lp_fast(buzz + noise(0.14)[:m] * 0.3, 1600) * np.sin(np.pi * tt / 0.14) ** 2
    return s * np.exp(-t * 0.8)
def hiss(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 2500) * np.sin(np.pi * t / d) * 0.5).astype(np.float32)
def squeak(d=0.5, f0=500, f1=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 40 * np.sin(2 * np.pi * 9 * t)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) * 0.25).astype(np.float32)
def bang(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 3000) * np.exp(-t * 9) * 1.4 + lp_fast(noise(d), 180) * np.exp(-t * 2.5) * 3 + np.sin(2 * np.pi * 45 * t) * np.exp(-t * 4)
    return s.astype(np.float32)
def flap(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = 70 + 40 * np.exp(-t * 3)
    s = (np.mod(np.cumsum(f) / SR, 1) < 0.25).astype(np.float32)
    return (lp_fast(s + noise(d) * 0.3, 900) * np.exp(-t * 2.2) * 0.7).astype(np.float32)
def crickets(d):
    n = int(d * SR); t = np.arange(n) / SR
    g = (np.mod(t * 2.6, 1) < 0.18) * (np.mod(t * 60, 1) < 0.5)
    return (np.sin(2 * np.pi * 4300 * t) * g * 0.12).astype(np.float32)
def tankroar(d):
    n = int(d * SR); t = np.arange(n) / SR
    e = engine(d, 46, lambda t: np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5).clip(0)) * 1.2
    tracks = hp_fast(lp_fast(noise(d), 2500), 600) * (np.mod(t * 9, 1) < 0.3) * 0.5
    return (e + tracks * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5).clip(0) + rumble(d) * 0.6).astype(np.float32)
def drone(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(engine(d, f0) for f0 in (62, 63.3, 64.9)) / 3
    return (s * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 0.8).clip(0)).astype(np.float32)
def birds(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 2)): place_into(s, chirp(), rng.uniform(0, d - 0.2), rng.uniform(0.3, 0.7))
    return s
def place_into(buf, sig, t0, g):
    i = int(t0 * SR); j = min(len(buf), i + len(sig)); buf[i:j] += sig[: j - i] * g

def ding(f1=1318.5, f2=1046.5):
    out = np.zeros(int(1.6 * SR), np.float32)
    for k, f in enumerate((f1, f2)):
        n = int(1.2 * SR); t = np.arange(n) / SR
        s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.5 + h * 1.5)) / h for h in (1, 2.76, 5.4)) * 0.4
        i = int(k * 0.32 * SR); out[i:i + n] += s[: len(out) - i]
    return out
def phonering(d=1.45):
    n = int(d * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1050 * t) + 0.7 * np.sin(2 * np.pi * 1310 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
    return (s * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03).clip(0) * 0.35).astype(np.float32)
def honk(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (392, 494)) * 0.5
    return (lp_fast(s.astype(np.float32), 2200) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.04).clip(0) * 0.5).astype(np.float32)
def carpass(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; c = 0.35
    e = np.exp(-((t - c) / 0.22) ** 2); f0 = 70 * (1 + 0.25 * np.tanh((c - t) * 6))
    eng = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * 0.4
    return (lp_fast((eng + noise(d) * 0.8).astype(np.float32), 1600) * e).astype(np.float32)
def grumble(d=1.0):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(4): place_into(s, laugh(d * 0.8, rng.uniform(120, 190)) * 0.6, rng.uniform(0, 0.2), 1)
    return lp_fast(s, 900)
def tick():
    n = int(0.04 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160)).astype(np.float32)
def hum(d, f0=50):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * 2 * f0 * t) + 0.25 * np.sign(np.sin(2 * np.pi * 3 * f0 * t))
    return (lp_fast(s.astype(np.float32), 600) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2).clip(0)).astype(np.float32)
def rattle(d):
    n = int(d * SR); t = np.arange(n) / SR
    g = (np.mod(t * 14, 1) < 0.25).astype(np.float32) * (0.6 + 0.4 * rng.random(n).astype(np.float32))
    return (hp_fast(lp_fast(noise(d) * g, 3500), 300) * 0.6).astype(np.float32)
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 200 * 2 ** (3 * t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + hp_fast(noise(d), 1500) * 0.3 * (t / d)
    return (s * (t / d) ** 1.5).astype(np.float32)
def comb(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    clicks = (np.mod(t * 70, 1) < 0.08).astype(np.float32)
    return (hp_fast(clicks + noise(d) * 0.1, 1800) * np.sin(np.pi * t / d) * 0.6).astype(np.float32)
def wind(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3).clip(0) * 0.7).astype(np.float32)
def citybed(d):
    s = lp_fast(noise(d), 700) * 0.35; t = np.arange(len(s)) / SR
    return (s * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2).clip(0)).astype(np.float32)

# cuts
for f in (39, 100, 134, 206, 272, 337, 397, 451, 533, 602, 653, 754, 805, 836, 874, 940, 1040, 1101): place(sfx, whoosh(0.4), F(f) - 0.18, 0.4)
# 0-38: city, a taxi rips past the lens with a honk
place(sfx, citybed(F(40)), 0, 0.8); place(sfx, carpass(1.2), 0.0, 0.8); place(sfx, honk(0.35), 0.05, 0.6); place(sfx, honk(0.25), 0.45, 0.5)
for k in range(4): place(sfx, chirp(), 0.6 + k * 0.17, 0.25)
# 39-99: lobby waiting: clock ticks, sighs, a yawn; 100-133 grumbling complaints
for k in range(10): place(sfx, tick(), F(39) + 0.2 + k * 0.5, 0.5)
place(sfx, sigh(1.0), F(55), 0.6); place(sfx, snore(0.9), F(68), 0.3); place(sfx, sigh(0.8), F(84), 0.5)
place(sfx, grumble(1.2), F(100), 0.7)
# 134-205 roof: wind, motor hum, idea "ting"
place(sfx, wind(F(72)), F(134), 0.7); place(sfx, hum(F(72), 55), F(134), 0.15); place(sfx, ting(), F(186), 0.45)
# 206-271 carrying the mirror in, sparkle when it's up
for f in range(214, 248, 9): place(sfx, thunk(140, 0.15), F(f), 0.2)
place(sfx, ting(), F(255), 0.55); place(sfx, ding(), F(258), 0.35)
# 272-336 laughs; 337-396 the angry demand; 397-450 the comb gag
place(sfx, laugh(1.7, 230), F(276), 0.42); place(sfx, laugh(1.5, 300), F(286), 0.32); place(sfx, laugh(1.3, 190), F(300), 0.3)
place(sfx, thunk(90, 0.3), F(359), 0.45); place(sfx, whoosh(0.3), F(362), 0.5)
for f in (400, 410, 420, 430): place(sfx, comb(), F(f), 0.35)
place(sfx, ting(), F(415), 0.3); place(sfx, laugh(1.4, 260), F(422), 0.32); place(sfx, laugh(1.2, 210), F(432), 0.28)
# 451-532 shaft: creaks and a slow hum; 533-601 the old motor rattles and coughs
place(sfx, hum(F(81), 42), F(451), 0.16)
for f in range(455, 532, 40): place(sfx, creak(0.7, 120), F(f), 0.3)
place(sfx, hum(F(69), 48), F(533), 0.16); place(sfx, rattle(F(69)), F(533), 0.3)
for f in range(540, 600, 11): place(sfx, hiss(0.3), F(f), 0.3)
place(sfx, sigh(0.9), F(575), 0.45)
# 602-652 a week flies by
place(sfx, riser(F(50)), F(602), 0.4)
for k in range(24): place(sfx, tick(), F(604) + k * 0.068, 0.35)
place(sfx, citybed(F(50)), F(602), 0.35)
# 653-724 the phone never stops... then silence
for f in range(653, 725, 66): place(sfx, phonering(min(1.45, F(725 - f))), F(f), 0.75)
place(sfx, sigh(0.8), F(700), 0.4)
place(sfx, pluck(midi(76), 0.4, 0.5), F(745), 0.3); place(sfx, pluck(midi(71), 0.5, 0.5), F(749), 0.3)
# 754-939 in the mirror: doors, comb, sparkles
place(sfx, ding(), F(756), 0.22); place(sfx, whoosh(0.6), F(758), 0.3)
for f in (808, 816, 824): place(sfx, comb(), F(f), 0.45)
for f in (845, 856, 866): place(sfx, whoosh(0.15), F(f), 0.25)
place(sfx, ting(), F(905), 0.3); place(sfx, chirp(), F(915), 0.3)
# 940-1039 "ding!" - already there?!
place(sfx, ding(), F(988), 0.6); place(sfx, whoosh(0.6), F(994), 0.35); place(sfx, thunk(220, 0.2), F(1010), 0.4); place(sfx, cheer(1.0) * 0.6, F(1020), 0.4)
# 1040-1100 the "fast" elevator, 1101- happy ending
place(sfx, riser(F(50)), F(1040), 0.45); place(sfx, whoosh(1.2), F(1060), 0.6); place(sfx, whoosh(0.8), F(1085), 0.5)
place(sfx, ding(), F(1100), 0.5); place(sfx, cheer(1.8), F(1110), 0.6); place(sfx, laugh(1.2, 240), F(1140), 0.35)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 0.85 + sfx * 0.42
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
