"""Synthesized music bed + SFX for "Ferrit siri".  Usage: audio.py voice.wav out.wav
The voice is copied sample for sample at unity gain; only the bed is shaped around it."""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1181 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
def zap(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 1500) * (rng.random(n) < 0.25) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 47 * t))) * np.exp(-t * 5) + np.sign(np.sin(2 * np.pi * 110 * t)) * 0.12 * np.exp(-t * 7)).astype(np.float32)
def buzz(d):
    n = int(d * SR); t = np.arange(n) / SR; e = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15)
    return ((hp_fast(noise(d), 2500) * 0.35 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) + lp_fast(np.sign(np.sin(2 * np.pi * 120 * t)).astype(np.float32), 1500) * 0.25) * e).astype(np.float32)
def hat():
    n = int(0.05 * SR); return (hp_fast(noise(0.05), 6000) * np.exp(-np.arange(n) / SR * 90)).astype(np.float32)
def clang(f0=620, d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f0 * k * t) * np.exp(-t * (6 + 3 * i)) / (i + 1) for i, k in enumerate((1, 2.76, 5.4, 8.9))) * 0.7).astype(np.float32)
# music: bouncy marimba bass + off-beat chords; each part of the story has its own density
CH = [(43, [59, 62, 67]), (40, [55, 59, 64]), (36, [55, 60, 64]), (38, [54, 57, 62])]; ARP = [0, 2, 1, 2]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; root, ch = CH[(b // 4) % 4]
    if 562 <= fr < 609 or 510 <= fr < 526: continue
    dark = 609 <= fr < 720 or 803 <= fr < 916; fast = 720 <= fr < 803; win = fr >= 938; tr = -3 if dark else 0
    place(music, pluck(midi(root + tr + (0 if b % 2 == 0 else 12)), 0.4, 0.35), t, 0.36); place(music, pluck(midi(root + tr + 7), 0.2, 0.3), t + beat * 0.75, 0.16)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.4 if dark else 1))
    for k in range(4 if (fast or win) else 2): place(music, hat(), t + k * beat / (4 if (fast or win) else 2), 0.12)
    for m in ch: place(music, pluck(midi(m + 12 + tr), 0.13, 0.5), t + beat / 2, 0.075)
    for k in range(4 if (fast or win) else 2): place(music, pluck(midi(ch[ARP[(b * 2 + k) % 4]] + 24 + tr), 0.18, 0.4), t + k * beat / (4 if (fast or win) else 2), 0.07)
pad(F(609), F(720), [midi(m) for m in (40, 47, 52, 55)], 0.05); pad(F(803), F(916), [midi(m) for m in (38, 44, 50)], 0.06); pad(F(938), DUR, [midi(m) for m in (43, 55, 59, 62)], 0.04, 1200)
CUTS = [61, 122, 190, 232, 298, 344, 374, 436, 510, 567, 609, 677, 720, 803, 878, 916, 976, 1065, 1129]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
# hook: arcs, plug in, screen on
place(sfx, zap(0.4), 0, 0.8); place(sfx, whoosh(0.4), 0, 0.7); place(sfx, snap(), F(11.5), 0.8); place(sfx, zap(0.3), F(13), 0.6); place(sfx, slide(0.35, 400, 1300), F(14), 0.3); place(sfx, ting(), F(24), 0.4)
place(sfx, slide(1.3, 500, 1150), F(68), 0.12); place(sfx, ting(), F(94), 0.3); place(sfx, pop(), F(105), 0.6); place(sfx, dink(1200), F(107), 0.25)
place(sfx, slide(0.38, 1400, 300), F(126), 0.3); place(sfx, thunk(58, 0.6), F(137), 1.7); place(sfx, crash(0.7), F(137), 0.45)
for i, f in enumerate((146, 150, 155, 159)): place(sfx, dink(1700 + 260 * i, 0.2), F(f), 0.2)
place(sfx, slide(0.45, 330, 170), F(162), 0.35); place(sfx, creak(0.3, 120), F(198), 0.35); place(sfx, snap(), F(209), 0.9); place(sfx, thunk(90, 0.3), F(209), 1.0); place(sfx, ting(), F(213), 0.3)
place(sfx, laugh(1.2, 290), F(262), 0.4); place(sfx, laugh(1.1, 400), F(268), 0.25); place(sfx, creak(0.4, 100), F(240), 0.2)
place(sfx, scrape(0.7), F(300), 0.35); place(sfx, scrape(0.7), F(322), 0.35); place(sfx, creak(0.5, 80), F(304), 0.3)
for f in range(302, 342, 13): place(sfx, thunk(75, 0.25), F(f), 0.6)
place(sfx, whoosh(0.45), F(348), 0.8); place(sfx, thunk(120, 0.35), F(362), 1.1); place(sfx, clang(330, 0.4), F(362), 0.25)
place(sfx, ting(), F(377), 0.4)
for i in range(7): place(sfx, pop(), F(394 + i * 3), 0.45); place(sfx, dink(784 * 2 ** (i * 2 / 12), 0.35), F(395 + i * 3), 0.2)
place(sfx, bell(0.7), F(418), 0.2)
place(sfx, whoosh(0.7), F(452), 0.7); place(sfx, thunk(140, 0.35), F(472), 1.4); place(sfx, clang(520, 0.5), F(472), 0.4); place(sfx, wobble(0.7, 700, 400), F(476), 0.18); place(sfx, thunk(150, 0.3), F(497), 1.0); place(sfx, clang(560, 0.4), F(497), 0.25)
place(sfx, scrape(0.3), F(512), 0.35)
for i, c in enumerate((525, 540, 553)): place(sfx, tick(i), F(c - 1), 0.5); place(sfx, clang(900 + 150 * i, 0.5), F(c), 0.45); place(sfx, scrape(0.15), F(c - 4), 0.4)
place(sfx, sting()[: int(1.2 * SR)] * np.linspace(1, 0, int(1.2 * SR)).astype(np.float32), F(567), 0.55); place(sfx, pop(), F(575), 0.6)
for f in (590, 599): place(sfx, dink(500, 0.15), F(f), 0.25)
for f in (615, 626): place(sfx, clang(420, 0.8), F(f), 0.6); place(sfx, thunk(85, 0.35), F(f), 1.2)
place(sfx, creak(0.3, 90), F(633), 0.4); place(sfx, whoosh(0.6), F(638), 1.0); place(sfx, ting(), F(641), 0.6); place(sfx, wobble(2.0, 180, 320), F(650), 0.22)
for i in range(26): place(sfx, dink(1500 + (i * 397) % 1300, 0.14), F(659 + i * 1.7), 0.17); place(sfx, tick(i), F(659 + i * 1.7), 0.16)
place(sfx, snap(), F(707), 0.8); place(sfx, thunk(80, 0.35), F(707), 1.0)
steps(720, 762, 4, 0.22); steps(762, 803, 2, 0.2); place(sfx, slide(1.4, 180, 900), F(758), 0.22); place(sfx, whoosh(1.3), F(764), 1.0)
for i in range(9): place(sfx, whoosh(0.22), F(764 + i * 4), 0.55)
place(sfx, buzz(74 / 30), F(803), 0.32)
for f in (812, 835, 858): place(sfx, squeak(0.35, 1300, 1900), F(f), 0.14)
place(sfx, crash(0.7), F(879), 0.6); place(sfx, rumble(1.0), F(878), 0.7); place(sfx, slide(0.45, 150, 800), F(880), 0.35)
for i in range(5): place(sfx, clang(500 + 90 * i, 0.25), F(891 + i * 2.4), 0.25); place(sfx, wobble(0.35, 900, 500), F(893 + i * 4.3), 0.14)
place(sfx, slide(0.6, 1300, 260), F(920), 0.3); place(sfx, thunk(60, 0.6), F(938), 1.6); place(sfx, snap(), F(938), 0.6); place(sfx, brass([midi(55), midi(59), midi(62), midi(67)], 0.9), F(940), 0.5); place(sfx, ting(), F(950), 0.4)
for i in range(6): place(sfx, slide(0.3, 900, 200), F(978 + i * 15), 0.17); place(sfx, whoosh(0.4), F(976 + i * 15), 0.5); place(sfx, pop(), F(987 + i * 15), 0.55); place(sfx, thunk(110, 0.18), F(987 + i * 15), 0.45)
place(sfx, buzz(0.7), F(1065), 0.14); place(sfx, ting(), F(1087), 0.6); place(sfx, pop(), F(1087), 0.6)
for i, m in enumerate((67, 71, 74, 79, 83, 79)): place(sfx, dink(midi(m), 0.4), F(1088 + i * 5), 0.22)
place(sfx, ting(), F(1131), 0.45); place(sfx, cheer(1.6), F(1131), 0.35); place(sfx, dink(1568, 0.5), F(1152), 0.3); place(sfx, brass([midi(55), midi(62), midi(67), midi(71)], 0.75), DUR - 0.8, 0.35)
voice = load_voice()  # untouched
ve = np.abs(voice); k = int(0.06 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.6 * np.clip(ve / (ve.max() * 0.25), 0, 1)
bed = np.tanh(music * duck * 0.85 + sfx * (0.25 + 0.75 * duck) * 0.42)
fade = int(0.06 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
room = 0.97 - np.abs(voice); over = np.abs(bed) > room  # the bed gives way where the sum would clip, the voice never does
g = np.where(over, np.maximum(room, 0) / np.maximum(np.abs(bed), 1e-6), 1.0); m = int(0.004 * SR)
from numpy.lib.stride_tricks import sliding_window_view
g = sliding_window_view(np.pad(g, m, constant_values=1.0), 2 * m + 1).min(axis=1); g = np.convolve(np.pad(g, m // 2, mode="edge"), np.ones(m + 1) / (m + 1), "same")[m // 2: m // 2 + N]
mix = voice + bed * g
act = ve > ve.max() * 0.15; db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print(f"peak {np.abs(mix).max():.3f}  voice {db(voice[act]):.1f} dB, bed under it {db((bed * g)[act]):.1f} dB, bed in pauses {db((bed * g)[~act]):.1f} dB")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
