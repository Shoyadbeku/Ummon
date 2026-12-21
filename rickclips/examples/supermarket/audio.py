"""Synthesized music bed + SFX for the supermarket short, mixed under the voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1378 / 30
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
BPM = 112; beat = 60 / BPM
def cut(t, d=0.25):
    i0 = int(t * SR); i1 = min(N, int((t + d) * SR)); music[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 2; music[i1:] = 0
def pad(t0, t1, fs, gain, cutoff=700):
    dn = int((t1 - t0) * SR); td = np.arange(dn) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.6) * np.minimum(1, (dn / SR - td) / 0.4)
    place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
def hat(): n = int(0.06 * SR); t = np.arange(n) / SR; return (hp_fast(noise(0.06), 6000) * np.exp(-t * 70)).astype(np.float32)
def bell(f, d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4)).astype(np.float32)
# a light "store" groove: bass, chords, bells melody, brushes. mood = (gain, octave, drums, sneaky)
CH = [(57, [57, 60, 64, 67]), (62, [62, 65, 69, 72]), (55, [55, 59, 62, 65]), (60, [60, 64, 67, 71])]
MEL = [76, 79, 81, 79, 76, 74, 72, 74, 76, 72, 69, 72, 74, 76, 79, 76]
def groove(t0, t1, gain=1.0, drums=True, sneaky=False, mel=True, oct=0, bar0=0):
    bar = bar0; tt = t0; step = 0
    while tt < t1 - 0.05:
        root, ch = CH[bar % 4]
        if not sneaky: place(music, brass([midi(m + oct - 12) for m in ch[:3]], beat * 4 * 0.95), tt, 0.05 * gain)
        for b in range(8):
            tb = tt + b * beat / 2
            if tb >= t1: break
            if b % 2 == 0: place(music, pluck(midi(root - 24 + oct + (7 if b in (2, 6) else 0)), 0.3, 0.35), tb, 0.36 * gain)
            if sneaky and b % 2 == 0: place(music, pluck(midi(ch[(b // 2 + bar) % 4] + oct), 0.14, 0.8), tb + beat / 4, 0.16 * gain)
            if drums:
                if b in (0, 4): place(music, drum("kick"), tb, 0.38 * gain)
                if b in (2, 6): place(music, drum("snare"), tb, 0.16 * gain)
                place(music, hat(), tb, 0.10 * gain)
            if mel and b % 2 == 1 and not sneaky: place(music, bell(midi(MEL[step % 16] + oct), 0.5), tb, 0.10 * gain); step += 1
        bar += 1; tt += beat * 4
# 0-50 hook: bright fanfare
place(music, brass([midi(60), midi(64), midi(67), midi(72)], 1.5), 0.0, 0.16); place(music, drum("kick"), 0.0, 0.6)
groove(0.75, F(50), 1.1)
# 50-284 the sneaky boss: pizzicato
groove(F(50), F(285), 0.9, drums=False, sneaky=True)
for k in range(int((F(285) - F(50)) / beat)): place(music, hat(), F(50) + k * beat + beat / 2, 0.07)
# 285-479 confused staff: sparse pad + plucks
pad(F(285), F(480), [110, 130.8, 164.8], 0.06, 900)
for k in range(int((F(480) - F(290)) / (beat * 1.5))): place(music, pluck(midi([69, 72, 71, 67][k % 4]), 0.4, 0.5), F(290) + k * beat * 1.5, 0.13)
# 480-708 flowers, sweets, bread: warm and sweet
groove(F(480), F(709), 0.95, drums=False, oct=0)
pad(F(480), F(709), [130.8, 164.8, 196], 0.04, 1200)
# 709-1100 the customer: walking groove, busier on the grabs
groove(F(709), F(884), 1.0)
groove(F(884), F(1101), 0.95, oct=0, bar0=2)
# 1101-1221 money: build-up, then big
groove(F(1101), F(1188), 0.85, bar0=1)
for k in range(16): place(music, drum("snare"), F(1160) + k * (F(1188) - F(1160)) / 16, 0.08 + 0.02 * k)
place(music, brass([midi(60), midi(64), midi(67), midi(72)], 1.2), F(1188), 0.2); place(music, drum("kick"), F(1188), 0.7)
groove(F(1205), F(1312), 0.9, oct=0, bar0=0)
# 1312-end: sly ending
groove(F(1312), DUR - 0.8, 0.8, drums=False, sneaky=True)
place(music, brass([midi(48), midi(55), midi(60), midi(64)], 1.2), DUR - 1.3, 0.14); place(music, drum("kick"), DUR - 1.3, 0.5)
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


def partyhorn(d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; f = 420 + 120 * np.minimum(1, t / 0.15)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.1)
    return lp_fast(s.astype(np.float32), 2200) * 0.35
def slide(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1800) * np.sin(np.pi * t / d) * 0.4 + engine(d, 55) * 0.1 * np.sin(np.pi * t / d)).astype(np.float32)
def rattle(d):
    n = int(d * SR); t = np.arange(n) / SR
    g = (np.mod(t * 14, 1) < 0.25).astype(np.float32)
    return (hp_fast(lp_fast(noise(d), 4500), 900) * g * 0.35 * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2).clip(0)).astype(np.float32)
def sniff():
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 5000), 1500) * (np.sin(np.pi * t / d) ** 2) * np.minimum(1, 0.3 + t * 3) * 0.6).astype(np.float32)
def clink():
    n = int(0.3 * SR); t = np.arange(n) / SR; f = rng.uniform(2600, 3600)
    return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 18) * 0.3).astype(np.float32)
def gasp():
    d = 0.4; n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 2500) * np.exp(-t * 6) * np.minimum(1, t / 0.02) * 0.6).astype(np.float32)
def ding():
    return (bell(1568, 1.0) * 0.6 + bell(2093, 1.0) * 0.3).astype(np.float32)
for f in (50, 151, 245, 285, 391, 480, 566, 605, 709, 799, 884, 985, 1030, 1101, 1222, 1312): place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
place(sfx, pop(), 0.0, 0.7); place(sfx, partyhorn(), 0.05, 0.5); place(sfx, pop(), F(6), 0.5); place(sfx, pop(), F(14), 0.6); place(sfx, cheer(1.6), F(8), 0.45)
place(sfx, slide(0.9), F(10), 0.5)
for f in range(60, 150, 16): place(sfx, thunk(150, 0.12), F(f), 0.12)
place(sfx, squeak(0.25, 900, 1300), F(112), 0.25); place(sfx, squeak(0.25, 1000, 1400), F(138), 0.25)
place(sfx, whoosh(1.6), F(175), 0.6)
place(sfx, thunk(120, 0.25), F(264), 0.4); place(sfx, ting(), F(268), 0.35)
place(sfx, gasp(), F(300), 0.6); place(sfx, gasp(), F(308), 0.5); place(sfx, squeak(0.4, 700, 400), F(362), 0.25)
place(sfx, leaves(1.2), F(500), 0.35)
place(sfx, pop(), F(570), 0.4); place(sfx, pop(), F(585), 0.35)
place(sfx, ding(), F(612), 0.45); place(sfx, sniff(), F(640), 0.7); place(sfx, sniff(), F(662), 0.5)
place(sfx, slide(0.9), F(712), 0.35); place(sfx, rattle(F(798 - 709)), F(709), 0.6); place(sfx, pop(), F(741), 0.5)
place(sfx, rattle(F(883 - 803)), F(803), 0.35)
place(sfx, rattle(F(984 - 884)), F(884), 0.5)
for f in (921, 947, 970): place(sfx, whoosh(0.3), F(f), 0.3); place(sfx, thunk(220, 0.15), F(f + 12), 0.4); place(sfx, pop(), F(f + 12), 0.3)
place(sfx, squeak(0.5, 400, 250), F(1002), 0.3)
for k in range(27): f = 1034 + int(k * 2.3) + 12; place(sfx, pop(), F(f), 0.22); place(sfx, thunk(rng.uniform(180, 300), 0.12), F(f), 0.2)
place(sfx, gasp(), F(1032), 0.5); place(sfx, cheer(1.4), F(1062), 0.4)
for k in range(14): place(sfx, clink(), F(1108 + k * 7 + 14), 0.3)
for k in range(3): place(sfx, cash(), F(1110 + k * 30), 0.45)
place(sfx, bang(1.2) * 0.3, F(1188), 0.5); place(sfx, cash(), F(1205), 0.6); place(sfx, cheer(2.0), F(1192), 0.4); place(sfx, laugh(1.6, 230), F(1182), 0.4)
for k in range(10): place(sfx, clink(), F(1188) + k * 0.06, 0.4)
place(sfx, birds(3.0), F(1222), 0.35); place(sfx, whoosh(2.5), F(1230), 0.45)
place(sfx, thunk(200, 0.15), F(1330), 0.35); place(sfx, ting(), F(1341), 0.45)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.7 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 0.62 + sfx * 0.42
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
