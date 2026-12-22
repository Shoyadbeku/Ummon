"""Synthesized music bed + SFX for "Qora nuqtalar", mixed under the voice-over."""
import numpy as np, subprocess, sys, wave
VOICE, OUT = sys.argv[1], sys.argv[2]  # usage: python3 audio.py voice.wav mix_raw.wav

SR = 48000
DUR = 1213 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VOICE, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def glass(d=1.1, n_=26):  # shattering glass: noise burst + falling high pings
    n = int(d * SR); t = np.arange(n) / SR; s = hp_fast(noise(d), 3000) * np.exp(-t * 16) * 0.9
    for k in range(n_):
        i = int(rng.uniform(0, d * 0.6) ** 1.0 * SR); m = min(n - i, int(0.35 * SR)); tt = np.arange(m) / SR; s[i:i + m] += (np.sin(2 * np.pi * rng.uniform(2600, 7000) * tt) * np.exp(-tt * rng.uniform(14, 30)) * rng.uniform(0.1, 0.35)).astype(np.float32)
    return s.astype(np.float32)
def crackle(d=0.16):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 2200) * np.exp(-t * 45) + np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 40) * 0.3).astype(np.float32)
def engine(d, f0=62):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 1.7 * t)); s = np.mod(np.cumsum(f) / SR, 1) - 0.5; return (lp_fast(s.astype(np.float32), 420) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def horn(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast((np.sign(np.sin(2 * np.pi * 392 * t)) + np.sign(np.sin(2 * np.pi * 494 * t))).astype(np.float32), 2200) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.04) * 0.3).astype(np.float32)
def sizzle(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 3500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.3) * 0.5).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 122
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(50, [62, 66, 69]), (47, [59, 62, 66]), (43, [59, 62, 67]), (45, [61, 64, 69])][(b // 4) % 4]
    if 549 <= fr < 590 or 700 <= fr < 734: continue
    dark = 590 <= fr < 700 or 871 <= fr < 967 or 1139 <= fr < 1175; tr = -5 if dark else 0
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.55 if dark else 1))
    for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12 + tr), 0.15, 0.6), t + k * beat, 0.1)
pad(549 / 30, 591 / 30, [midi(38), midi(45), midi(50)], 0.12); pad(871 / 30, 928 / 30, [midi(38), midi(44), midi(50)], 0.1)
SHOTS = [42, 82, 126, 171, 200, 224, 293, 347, 395, 452, 491, 529, 554, 591, 657, 734, 808, 871, 927, 967, 1061, 1139, 1188]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
# hook: the windshield pops off and flies past the camera
place(sfx, pop(), 0, 1.0); place(sfx, thunk(80, 0.4), 0, 1.2); place(sfx, whoosh(0.7), F(1), 1.5); place(sfx, slide(0.5, 900, 250), F(3), 0.3); place(sfx, wobble(0.5, 500, 350), F(22), 0.2)
place(sfx, rumble(5.5), F(28), 0.25); steps(44, 82, 6, 0.3); place(sfx, ting(), F(59), 0.25)
for f in range(86, 124, 9): place(sfx, squeak(0.1, 1500, 1800), F(f), 0.05)
place(sfx, slide(0.6, 700, 1500), F(107), 0.15)
for i in range(30): place(sfx, pop(), F(126 + i * 1.25), 0.28); place(sfx, dink(700 * 2 ** (i / 30), 0.12), F(126 + i * 1.25), 0.07)
place(sfx, slide(0.2, 900, 300), F(176), 0.25); place(sfx, thunk(58, 0.6), F(182), 1.7); place(sfx, crash(0.5), F(182), 0.45); place(sfx, whoosh(0.4), F(188), 0.6); place(sfx, ting(), F(194), 0.3)
place(sfx, thunk(75, 0.4), F(207), 1.2); place(sfx, brass([midi(50), midi(57)], 0.4), F(207), 0.35)
place(sfx, slide(0.3, 350, 700), F(230), 0.25)
for f in (252, 264, 276): place(sfx, slide(0.2, 230, 170), F(f), 0.55)
for f in (298, 309, 320, 330, 338): place(sfx, ting(), F(f), 0.22)
place(sfx, thunk(70, 0.45), F(349), 1.0)
for i in range(18): place(sfx, pop(), F(350 + i), 0.35)
place(sfx, wobble(0.6, 600, 380), F(364), 0.25); place(sfx, slide(0.35, 900, 200), F(374), 0.35); place(sfx, thunk(70, 0.4), F(386), 1.1)
place(sfx, engine(1.95), F(395), 0.45); place(sfx, horn(), F(400), 0.3)
for f in (424, 433, 442): place(sfx, pop(), F(f), 0.7); place(sfx, whoosh(0.25), F(f - 2), 0.6)
place(sfx, laugh(1.0, 250), F(415), 0.25)
for i in range(15): place(sfx, pop(), F(455 + i * 1.6), 0.4)
place(sfx, ting(), F(476), 0.4)
for f in range(493, 526, 7): place(sfx, squeak(0.2, 700, 1100 + 60 * (f % 3)), F(f), 0.2)
place(sfx, laugh(0.9, 240), F(529), 0.4); place(sfx, laugh(0.8, 330), F(532), 0.3); place(sfx, laugh(0.8, 180), F(531), 0.35)
place(sfx, sting(), F(554), 0.45); steps(556, 566, 5, 0.3)
place(sfx, dink(880, 0.4), F(609), 0.4); place(sfx, dink(1175, 0.4), F(634), 0.4); place(sfx, slide(0.4, 1100, 300), F(645), 0.3)
place(sfx, horn(0.18), F(663), 0.3); place(sfx, horn(0.25), F(670), 0.3)
for f in range(678, 695, 3): place(sfx, tick(f), F(f), 0.3)
place(sfx, creak(0.4, 130), F(692), 0.5); place(sfx, thunk(120, 0.3), F(704), 0.9); place(sfx, slide(0.3, 800, 300), F(705), 0.3); place(sfx, glass(), F(713), 1.2); place(sfx, thunk(80, 0.3), F(713), 0.8)
for i, f in enumerate((735, 739, 743)): place(sfx, dink(520 + 90 * i, 0.3), F(f), 0.3)
place(sfx, creak(0.5, 110), F(745), 0.35); place(sfx, ting(), F(766), 0.25)
place(sfx, slide(0.45, 300, 900), F(808), 0.25)
for f in range(824, 870, 7): place(sfx, slide(0.12, 1600, 700), F(f), 0.14); place(sfx, dink(1500, 0.2), F(f + 4), 0.16)
place(sfx, slide(0.35, 1000, 300), F(872), 0.35); place(sfx, laugh(0.9, 150), F(880), 0.35); place(sfx, sizzle(1.4), F(888), 0.4); place(sfx, wobble(1.0, 520, 200), F(895), 0.3)
place(sfx, engine(1.3, 74), F(927), 0.4); place(sfx, pop(), F(931), 1.0); place(sfx, thunk(90, 0.35), F(931), 1.1); place(sfx, whoosh(1.0), F(931), 1.4); place(sfx, slide(0.9, 400, 1500), F(933), 0.2)
for i in range(14): place(sfx, pop(), F(967 + i * 1.7), 0.35)
place(sfx, slide(0.3, 400, 800), F(1000), 0.25); place(sfx, sizzle(1.6), F(1005), 0.35); place(sfx, slide(0.9, 300, 1200), F(1004), 0.14)
place(sfx, dink(1568, 0.5), F(1061), 0.25)
for k in range(12): place(sfx, dink(523 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26][k] / 12), 0.25), F(1068 + k * 4.5), 0.16)
place(sfx, ting(), F(1126), 0.4)
for f in (1149, 1153, 1156, 1160, 1163, 1167, 1171): place(sfx, crackle(), F(f), 0.9)
for i in range(8): place(sfx, pop(), F(1175 + i), 0.4)
place(sfx, ting(), F(1178), 0.45); place(sfx, cheer(0.8), F(1188), 0.3); place(sfx, ting(), F(1196), 0.35); place(sfx, brass([midi(50), midi(62), midi(66), midi(69)], 0.8), DUR - 0.85, 0.35)
voice = load_voice()
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
g = np.abs(voice).max() / 0.85  # keep the bed at the level it was tuned for; the voice itself stays untouched
bed = (music * duck * 1.25 + sfx * 0.55) * g; bed = np.tanh(bed * 0.68 / 0.5) * 0.5
mix = voice + bed
rms = lambda x, m: 20 * np.log10(np.sqrt((x[m] ** 2).mean()) + 1e-9); talk = ve > ve.max() * 0.12
print("voice %.1f dB, bed under voice %.1f dB, peak %.2f" % (rms(voice, talk), rms(bed, talk), np.abs(mix).max()))
pcm = (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
