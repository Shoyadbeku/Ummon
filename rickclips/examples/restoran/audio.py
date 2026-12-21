"""Synthesized music bed + SFX for the restaurant short (hard chairs, red and yellow walls), mixed under the voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1280 / 30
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
BPM = 116; beat = 60 / BPM
prog = [(60, [60, 64, 67]), (65, [65, 69, 72]), (67, [67, 71, 74]), (60, [60, 64, 67])]
def march(t0, t1, gain=1.0, bar0=0, oct=0):
    bar = bar0; tt = t0
    while tt < t1 - 0.05:
        root, ch = prog[bar % 4]; ch = [m + oct for m in ch]; root += oct
        place(music, brass([midi(m - 12) for m in ch], beat * 4 * 0.98), tt, 0.08 * gain)
        for b in range(4):
            tb = tt + b * beat
            if tb >= t1: break
            place(music, drum("kick" if b % 2 == 0 else "snare"), tb, (0.5 if b % 2 == 0 else 0.28) * gain)
            place(music, pluck(midi(root - 24 + (7 if b % 2 else 0)), 0.35, 0.4), tb, 0.32 * gain)
            place(music, pluck(midi(ch[(b + bar) % 3]), 0.2, 0.6), tb + beat / 2, 0.12 * gain)
        if bar % 2 == 1:
            for k, m in enumerate([ch[2], ch[1], ch[0] + 12]): place(music, pluck(midi(m + 12), 0.18, 0.7), tt + 2 * beat + k * beat * 0.33, 0.09 * gain)
        bar += 1; tt += beat * 4
def cut(t, d=0.25):
    i0 = int(t * SR); i1 = min(N, int((t + d) * SR)); music[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 2; music[i1:] = 0
def pad(t0, t1, fs, gain, cutoff=700):
    dn = int((t1 - t0) * SR); td = np.arange(dn) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.8) * np.minimum(1, (dn / SR - td) / 0.4)
    place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
def sneaky(t0, t1, notes, g=0.16):
    k = 0
    while t0 + k * beat / 2 < t1 - 0.1:
        n = notes[k % len(notes)]
        if n: place(music, pluck(midi(n), 0.25, 0.35), t0 + k * beat / 2, g)
        k += 1
# playful bounce while the "crazy" plan unfolds, a beat of silence before the twist
march(0.0, F(643), 0.95); cut(F(643) - 0.1)
# the twist: sneaky pizzicato over a low pad
pad(F(647), F(761), [65.4, 98, 77.8], 0.08); sneaky(F(649), F(758), [48, 0, 51, 55, 0, 51, 54, 53])
# inside the brain: heartbeat that speeds up when "hurry" arrives
pad(F(761), F(900), [55, 82.4, 110, 138.6], 0.08, 900)
t = F(806)
while t < F(898):
    place(music, drum("kick"), t, 0.34); place(music, drum("kick"), t + 0.16, 0.22); t += 0.75 if t < F(848) else 0.42
sneaky(F(764), F(898), [57, 61, 64, 69, 64, 61], 0.12)
# twenty minutes on a hard chair: tick-tock tension
pad(F(900), F(1011), [61.7, 92.5, 73.4], 0.08); sneaky(F(902), F(984), [47, 0, 50, 0, 53, 0, 50, 0], 0.15)
# result: fast happy march to the end
BPM = 138; beat = 60 / BPM
march(F(1012), DUR - 1.2, 1.1, oct=2)
place(music, brass([midi(50), midi(57), midi(62), midi(66)], 1.4), DUR - 1.4, 0.17); place(music, drum("kick"), DUR - 1.4, 0.6)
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

def tick(hi=1):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (2600 if hi else 1900) * t) * np.exp(-t * 130) + hp_fast(noise(0.05), 3000) * np.exp(-t * 160) * 0.5).astype(np.float32)
def clank(f0=900, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * k) for m, k in [(1, 14), (1.52, 18), (2.37, 24), (3.1, 30)]) * 0.35
    return (s + thunk(150, d) * 0.7).astype(np.float32)
def roll(d=0.35):  # wet paint roller
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 3500), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t)) * np.sin(np.pi * t / d) * 0.8).astype(np.float32)
def munch():
    n = int(0.11 * SR); t = np.arange(n) / SR
    return (lp_fast(hp_fast(noise(0.11), 500), 2600) * np.exp(-t * 32) * 1.3).astype(np.float32)
def boing(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; f = 190 + 260 * t / d + 50 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.8).astype(np.float32)
def steps(f0, f1, gap=5, g=0.22):
    for k, f in enumerate(range(f0, f1, gap)): place(sfx, thunk(190 + 25 * (k % 3), 0.12), F(f), g)
for f in (56, 127, 192, 305, 361, 449, 493, 530, 577, 617, 694, 761, 900, 1012, 1103, 1174): place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
# hook: sofas fly out of the door
place(sfx, whoosh(0.5), 0.0, 0.9); place(sfx, bang(0.7), F(0), 0.35); place(sfx, thunk(70, 0.4), F(11), 1.2); place(sfx, creak(0.4, 170), F(12), 0.4)
place(sfx, whoosh(0.45), F(15), 0.8); place(sfx, thunk(75, 0.4), F(33), 1.1); place(sfx, whoosh(0.6), F(38), 1.0)
place(sfx, snore(1.1), F(62), 0.45); place(sfx, creak(0.5, 120), F(104), 0.5); steps(106, 126, 6)
# chairs rain down
for k, f in enumerate([146, 161, 175, 156, 171, 152, 167, 148, 163, 178, 159, 173, 154, 169, 150, 165]): place(sfx, clank(780 + 45 * (k % 6), 0.35), F(f), 0.2 if k % 2 else 0.28)
place(sfx, clank(620, 0.6), F(167), 0.8)
# paint
for f in range(236, 260, 6): place(sfx, roll(), F(f), 0.7)
for f in range(262, 284, 6): place(sfx, roll(), F(f), 0.7)
place(sfx, splash(0.6), F(238), 0.3); place(sfx, ting(), F(286), 0.35)
# managers laugh
place(sfx, laugh(1.5, 240), F(308), 0.55); place(sfx, laugh(1.4, 330), F(316), 0.4); place(sfx, laugh(1.1, 200), F(328), 0.4)
for f in range(376, 446, 14): place(sfx, creak(0.3, 190 + (f % 5) * 20), F(f), 0.4)
steps(450, 492, 3, 0.22); place(sfx, squeak(0.4, 700, 1100), F(452), 0.2); place(sfx, cheer(1.2), F(495), 0.45); place(sfx, ting(), F(500), 0.3)
place(sfx, squeak(0.5, 900, 500), F(580), 0.22); place(sfx, sting() * 0.5, F(647), 0.7)
place(sfx, sigh(), F(700), 0.35); place(sfx, whoosh(0.4), F(727), 1.0); place(sfx, boing(), F(729), 0.4); place(sfx, clank(600, 0.6), F(738), 0.8)
# brain
place(sfx, pop(), F(766), 0.7); place(sfx, ting(), F(770), 0.35)
for k in range(5): place(sfx, pop(), F(816 + 3 * k), 0.5)
for f in range(850, 898, 4): place(sfx, tick(f % 8 < 4), F(f), 0.55)
# twenty minutes: ticking, squeaks, jump
for k, f in enumerate(range(904, 984, 8)): place(sfx, tick(k % 2), F(f), 0.55)
for f in range(938, 984, 11): place(sfx, creak(0.28, 200), F(f), 0.4)
place(sfx, boing(), F(985), 0.7); place(sfx, clank(560, 0.7), F(995), 0.6)
# fast eating, leaving, next customers
for f in range(1014, 1070, 5): place(sfx, munch(), F(f), 0.55); place(sfx, munch(), F(f) + 0.07, 0.35)
steps(1070, 1102, 3, 0.2)
for f in (1103, 1116, 1137, 1152, 1166): place(sfx, whoosh(0.25), F(f) - 0.2, 0.55); place(sfx, clank(820, 0.25), F(f), 0.4)
# money
for k in range(9): place(sfx, thunk(210, 0.1), F(1181 + 3.2 * k + 6), 0.3)
for f in (1181, 1216, 1231): place(sfx, cash(), F(f), 0.55)
r2 = np.random.default_rng(3)
for k in range(16): place(sfx, ting() * 0.5, F(1250) + r2.uniform(0, 0.95), 0.22)
place(sfx, cheer(1.6), F(1220), 0.4); place(sfx, laugh(1.3, 230), F(1238), 0.4)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
sduck = 1 - 0.35 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 0.9 + sfx * sduck * 0.48
bed = music * duck * 0.9 + sfx * sduck * 0.48
for s_ in range(int(DUR)):
    a_ = slice(s_ * SR, (s_ + 1) * SR); print(s_, *(round(20 * np.log10(np.sqrt(np.mean(x[a_] ** 2)) + 1e-9), 1) for x in (voice, bed)), end=' | ')
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
