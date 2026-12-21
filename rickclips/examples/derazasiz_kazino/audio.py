"""Synthesized music bed + SFX for the windowless casino short, mixed under the voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1111 / 30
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
BPM = 124; beat = 60 / BPM
def hat(d=0.08, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 6000) * np.exp(-t * 60) * g).astype(np.float32)
def epiano(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) for f in fs) / len(fs)
    return (s * np.minimum(1, t / 0.005) * np.exp(-t * 2.2)).astype(np.float32)
# minor swing: Am9 - Dm9 - E7 - Am
PROG = [(57, [60, 64, 67, 71]), (62, [65, 69, 72, 76]), (64, [64, 68, 71, 74]), (57, [60, 64, 67, 72])]
def swing(t0, t1, gain=1.0, keys=True, drums=True):
    tt = t0; bar = 0
    while tt < t1 - 0.05:
        root, ch = PROG[bar % 4]
        for b in range(4):
            tb = tt + b * beat
            if tb >= t1: break
            place(music, pluck(midi(root - 12 + [0, 3, 7, 5][b]), 0.4, 0.35), tb, 0.36 * gain)   # walking bass
            if drums:
                place(music, hat(0.1, 0.5), tb, 0.22 * gain); place(music, hat(0.06, 0.35), tb + beat * 0.66, 0.2 * gain)
                if b % 2 == 0: place(music, drum('kick'), tb, 0.32 * gain)
                else: place(music, drum('snare'), tb, 0.12 * gain)
            if keys and b in (1, 3): place(music, epiano([midi(m) for m in ch], beat * 0.9), tb + beat * 0.66, 0.11 * gain)
        if bar % 2 == 1: place(music, brass([midi(ch[0]), midi(ch[2])], beat * 1.5), tt + 2 * beat, 0.08 * gain)
        bar += 1; tt += beat * 4
def pad(t0, t1, fs, gain, cutoff=700):
    dn = int((t1 - t0) * SR); td = np.arange(dn) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.6) * np.minimum(1, (dn / SR - td) / 0.4)
    place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
# opening hit + swing through the owner's orders
place(music, sting(), 0.0, 0.5)
swing(0.05, F(268), 1.0)
# dungeon / choke: dark drone + heartbeat
pad(F(269), F(398), [55, 65.4, 82.4], 0.14, 500)
for k in range(int((F(398) - F(300)) / 0.75)): place(music, drum('kick'), F(300) + k * 0.75, 0.3); place(music, drum('kick'), F(300) + k * 0.75 + 0.2, 0.18)
# maze: sneaky pizzicato in A minor
k = 0
while F(398) + k * beat / 2 < F(530):
    place(music, pluck(midi([69, 72, 76, 75, 74, 72, 71, 68][k % 8]), 0.2, 0.45), F(398) + k * beat / 2, 0.12); k += 1
pad(F(398), F(533), [55, 82.4], 0.07, 400)
# lights: riser, then the groove comes back bright
dn = F(600) - F(540); td = np.arange(int(dn * SR)) / SR
place(music, (np.sin(2 * np.pi * np.cumsum(200 + 600 * (td / dn) ** 2) / SR) * (td / dn) ** 2 * 0.25).astype(np.float32), F(540), 0.6)
place(music, brass([midi(57), midi(64), midi(69), midi(72)], 1.2), F(600), 0.16)
swing(F(600), F(852), 1.1)
# dawn: soft pad, then the slots groove
pad(F(852), F(886), [110, 164.8, 220], 0.06, 900)
swing(F(886), F(1027), 1.0)
# broke: slow sad ending
pad(F(1027), DUR, [55, 65.4, 82.4], 0.1, 600)
for k, m in enumerate([69, 67, 64, 62, 57]): place(music, epiano([midi(m)], 1.2), F(1030) + k * 0.9, 0.16)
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


def clink():
    n = int(0.25 * SR); t = np.arange(n) / SR; f = rng.uniform(3500, 5200)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 22) * 0.5 + np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 30) * 0.3).astype(np.float32)
def click(): return (hp_fast(noise(0.03), 2000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150)).astype(np.float32)
def reels(d):
    n = int(d * SR); t = np.arange(n) / SR
    tick = (np.mod(t * (24 - 10 * t / d), 1) < 0.08).astype(np.float32)
    return (hp_fast(lp_fast(tick, 4000), 600) * 0.7 + lp_fast(noise(d), 700) * 0.1).astype(np.float32)
def bells(d=1.2):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(10): place_into(s, ting(), k * 0.09, 0.5)
    return s
def wahwah():
    out = []
    for m, d in [(55, 0.45), (54, 0.45), (53, 0.45), (52, 1.2)]:
        n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + (0.02 * np.sin(2 * np.pi * 5 * t) if d > 1 else 0))
        s = sum(np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(7)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.08).clip(0)
        out.append(lp_fast(s.astype(np.float32), 600 + 900 * float(d < 1)))
    return np.concatenate(out).astype(np.float32)
def gasp(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 3500), 500) * np.sin(np.pi * t / d) ** 0.5 * np.exp(-t * 3) * 0.7).astype(np.float32)
def crowd(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * 0.25 * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3).clip(0)).astype(np.float32)
for f in (87, 182, 269, 329, 398, 533, 638, 741, 852, 885, 926, 976, 1027): place(sfx, whoosh(0.45), F(f) - 0.2, 0.45)
place(sfx, rumble(1.4), 0.0, 0.5); place(sfx, creak(1.4, 90), F(10), 0.25)                         # crane
place(sfx, thunk(120, 0.3), F(68), 0.45)                                                            # fist on the table
for f in (110, 114, 119, 123): place(sfx, thunk(150, 0.3), F(f), 0.45)                             # windows bricked
place(sfx, pop(), F(140), 0.6); place(sfx, crash(0.6), F(162), 0.35); place(sfx, ting(), F(163), 0.2)  # the clock falls
place(sfx, gasp(), F(205), 0.6); place(sfx, gasp(0.4), F(212), 0.45)
place(sfx, sigh(1.2), F(290), 0.45)
place(sfx, gasp(0.7), F(335), 0.6); place(sfx, gasp(0.6), F(350), 0.5); place(sfx, creak(0.8, 160), F(360), 0.35)
for k in range(8): place(sfx, thunk(200, 0.15), F(405) + k * 0.5, 0.12)                            # lost footsteps
for i in range(14): place(sfx, click(), F(548 + i * 3.5), 0.55)                                    # lamps clicking on
place(sfx, cash(), F(662), 0.6); place(sfx, cash(), F(704), 0.7); place(sfx, laugh(1.6, 180), F(702), 0.55)
for k in range(40): place(sfx, clink(), F(700) + rng.uniform(0, 1.3), rng.uniform(0.25, 0.5))
for f in (760, 790, 815): place(sfx, whoosh(0.8), F(f), 0.35)
place(sfx, crickets(F(852 - 820)), F(820), 0.5); place(sfx, birds(F(884 - 860)), F(860), 0.5)
place(sfx, crowd(F(1027 - 885)), F(885), 0.6)
for i in range(4): place(sfx, creak(0.25, 300), F(885 + i * 6), 0.25); place(sfx, reels(0.8), F(887 + i * 6), 0.3)
place(sfx, bells(1.3), F(906), 0.35); place(sfx, cheer(1.4), F(908), 0.45); place(sfx, laugh(1.2, 280), F(912), 0.4)
place(sfx, creak(0.7, 140), F(930), 0.4); place(sfx, thunk(90, 0.4), F(972), 0.35)
for k in range(4): place(sfx, reels(0.4), F(978 + k * 14), 0.3); place(sfx, creak(0.2, 300), F(976 + k * 14), 0.2)
for k in range(3): place(sfx, whoosh(0.3), F(976 + k * 20), 0.3)
place(sfx, snore(1.1), F(1010), 0.5)
place(sfx, creak(0.7, 120), F(1028), 0.35); place(sfx, flap(1.0), F(1057), 0.4); place(sfx, wahwah(), F(1076), 0.4)
place(sfx, laugh(1.6, 200), F(1066), 0.5); place(sfx, thunk(70, 0.5), F(1106), 0.6)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.7 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 0.7 + sfx * 0.38
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
