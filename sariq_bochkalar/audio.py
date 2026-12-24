"""Synthesized music bed + SFX for "Sariq bochkalar", mixed under the untouched voice (argv: voice.wav out.wav)."""
import numpy as np, subprocess, wave, sys

SR = 48000
DUR = 1242 / 30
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

def engine(d, f0, f1, g1=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / d) * (1 + 0.02 * np.sin(2 * np.pi * 11 * t)); ph = np.cumsum(f) / SR
    s = lp_fast(((np.mod(ph, 1) - 0.5) + 0.6 * (np.mod(ph * 0.5, 1) - 0.5) + 0.12 * noise(d)).astype(np.float32), 1400)
    return s * (np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.08) * np.linspace(0.5, g1, n)).astype(np.float32)
def skid(d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * 980 * t + 5 * np.sin(2 * np.pi * 31 * t)) * 0.25 + hp_fast(noise(d), 1800) * 0.2) * np.sin(np.pi * t / d)).astype(np.float32)
def sandp(d=0.6): # sand spray
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 5200), 900) * np.minimum(1, t / 0.02) * np.exp(-t * 4.5 / d * 0.8)).astype(np.float32)
def pour(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 4200), 1100) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.12)).astype(np.float32) * 0.5
def drumhit(f0=150): return thunk(f0, 0.28) + np.pad(pop(), (0, int(0.28 * SR) - int(0.12 * SR))) * 0.3
def boom(k=0):
    d = 0.7; n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(52 + 80 * np.exp(-t * 22)) / SR) * np.exp(-t * 7) + lp_fast(noise(d), 1500) * np.exp(-t * 12) * 0.6).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 126
for b in range(int(DUR / beat) + 1): # bouncy minor-to-major road-trip groove
    t = b * beat; fr = t * 30; prog = [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])][(b // 4) % 4]
    if 9 <= fr < 34 or 594 <= fr < 624 or 1060 <= fr < 1080: continue
    dark = fr < 110 or 1019 <= fr < 1112; soft = 598 <= fr < 682; tr = 12 if fr >= 1118 else 0
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.45), t, 0.34)
    if not soft: place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.55 if dark else 1))
    if not dark:
        for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12 + (tr if k == 0.5 else 0)), 0.15, 0.55), t + k * beat, 0.10)
    elif b % 2 == 0: place(music, pluck(midi(prog[1][1]), 0.5, 0.3), t + beat / 2, 0.12)
CUTS = [34, 67, 110, 137, 179, 204, 264, 313, 359, 413, 450, 532, 598, 640, 682, 738, 814, 848, 892, 933, 1019, 1069, 1118, 1157, 1198]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.42)
P_ = lambda s, f, g: place(sfx, s, F(f), g)
P_(skid(0.3), 0, 0.9); P_(engine(0.3, 90, 170), 0, 0.5); P_(boom(), 9, 1.3); P_(crash(1.1), 9, 0.9); P_(snap(), 9, 0.8); P_(squeak(0.5, 900, 500), 20, 0.12)
P_(engine(1.1, 80, 170), 34, 0.35); P_(skid(0.5), 53, 0.7); P_(boom(), 68, 1.1); P_(crash(0.9), 68, 0.7); P_(skid(0.3), 76, 0.5); P_(boom(), 85, 1.0); P_(crash(0.8), 85, 0.6)
P_(slide(0.5, 660, 520), 88, 0.12); P_(slide(0.5, 520, 660), 101, 0.0)
P_(engine(0.9, 140, 420, 1.2), 109, 0.55); P_(cheer(1.1), 110, 0.55)
steps(137, 163, 5, 0.28); P_(drumhit(110), 169, 1.1); P_(ting(), 171, 0.15); P_(pour(0.85), 180, 0.6)
for i in range(11): P_(drumhit(130 + 9 * i), 206 + 4 * i, 0.75)
P_(ting(), 251, 0.3); steps(266, 294, 5, 0.2)
P_(laugh(1.4, 170), 306, 0.4); P_(laugh(1.2, 240), 313, 0.35); P_(laugh(0.9, 200), 322, 0.3); P_(slide(0.22, 400, 700), 345, 0.2)
P_(engine(1.8, 110, 330, 1.2), 359, 0.6); P_(whoosh(1.0), 384, 0.5)
P_(boom(), 427, 0.8); P_(dink(420, 0.5), 427, 0.5); P_(dink(1130, 0.4), 427, 0.3); P_(thunk(140, 0.2), 434, 0.5)
for f in (468, 484): P_(squeak(0.25, 300, 520), f - 2, 0.3); P_(drumhit(170), f, 0.5)
P_(slide(0.3, 300, 520), 496, 0.2); P_(engine(0.35, 160, 260), 500, 0.25); P_(crunch(), 512, 0.8); P_(squeak(0.3, 600, 200), 512, 0.3); P_(pop(), 513, 0.6)
P_(engine(0.8, 120, 260), 532, 0.4)
for i, r in enumerate((553, 557, 560, 564, 567, 571)): P_(snap(), r, 0.5); P_(sandp(0.4), r, 0.4)
P_(boom(), 577, 1.2); P_(crash(1.0), 577, 0.8)
for i in range(7): P_(tick(i), 599 + i * 4, 0.2)
P_(ting(), 626, 0.6); P_(slide(0.25, 500, 1200), 622, 0.2); P_(pop(), 626, 0.6); P_(dink(784, 0.4), 645, 0.2); P_(dink(1047, 0.5), 650, 0.2)
for i, (a, b) in enumerate(((685, 699), (705, 721), (741, 753), (756, 771), (774, 790), (793, 808))): P_(pour((b - a) / 30 + 0.1), a, 0.65); P_(dink(523 * 2 ** (i * 2 / 12), 0.35), b, 0.22)
P_(ting(), 809, 0.25); P_(engine(0.75, 130, 230), 814, 0.45); P_(skid(0.35), 825, 0.5)
for i, f in enumerate((835, 862, 889, 915, 958, 980)): P_(boom(), f, 1.0 - 0.09 * i); P_(snap(), f, 0.6); P_(sandp(0.9), f, 0.75); P_(slide(0.35, 700 - 70 * i, 300 - 25 * i), f + 1, 0.12)
P_(squeak(0.3, 500, 350), 996, 0.15); P_(ting(), 1001, 0.4)
P_(engine(1.65, 90, 330, 1.3), 1019, 0.6); P_(skid(0.5), 1052, 0.6); P_(boom(), 1069, 1.0)
P_(wobble(0.9, 700, 1100), 1072, 0.3); P_(slide(0.3, 1200, 300), 1101, 0.3); P_(pop(), 1109, 0.8); P_(ting(), 1111, 0.25)
P_(cheer(1.8), 1118, 0.65)
for i in range(6): P_(pop(), 1121 + 6 * i, 0.4); P_(pop(), 1201 + 6 * i, 0.35)
for f in (1130, 1137): P_(brass([330, 415], 0.18), f, 0.25)
P_(drumhit(180), 1180, 0.4); P_(cheer(1.4), 1198, 0.6); P_(ting(), 1224, 0.45); P_(brass([midi(48), midi(60), midi(64), midi(67)], 0.55), 1224, 0.3)
raw = load_voice(); ve = np.abs(raw); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
speech = np.sqrt(np.mean(raw[np.abs(ve) > ve.max() * 0.15] ** 2)); g = 0.145 / speech * 1.0 # voice only gets a constant gain
bed = music * duck * 0.42 + sfx * 0.32 * (0.45 + 0.55 * duck); bed = np.tanh(bed * 1.6) / 1.6
fade = int(0.08 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = raw * g + bed
print("voice gain dB", 20 * np.log10(g), "bed/voice dB", 20 * np.log10(np.sqrt(np.mean(bed[ve > ve.max() * 0.15] ** 2)) / (speech * g)), "peak", np.abs(mix).max())
x = np.stack([mix, mix], 1).astype(np.float32); x.tofile("/dev/stdout" if len(sys.argv) < 3 else sys.argv[2])
