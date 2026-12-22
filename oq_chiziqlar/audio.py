"""Synthesized music bed + SFX for the soldier short, mixed under voice.mp3."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1350 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/full4.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 126
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])][(b // 4) % 4]
    if 12 <= fr < 60 or 955 <= fr < 1202: continue
    soft = 151 <= fr < 206 or 499 <= fr < 692; bright = fr >= 1202
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.2) * (0.5 if soft else 1))
    for k in (0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (24 if bright else 12)), 0.16, 0.6), t + k * beat, 0.12)
SH = [62, 112, 151, 206, 284, 319, 379, 429, 499, 547, 599, 692, 799, 872, 955, 1008, 1058, 1104, 1158, 1202, 1277, 1323]
for f in SH: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
place(sfx, skid(0.45), 0.0, 0.8); place(sfx, crash(0.9), F(12), 0.8); place(sfx, snap(), F(12), 0.8); place(sfx, slide(1.5, 900, 250), F(16), 0.3); place(sfx, whoosh(1.0), F(18), 0.7)
place(sfx, engine(1.7, 90, 190), F(61), 0.5); place(sfx, honk(), F(74), 0.35); place(sfx, honk(0.25, 470), F(92), 0.3)
place(sfx, skid(0.25), F(111), 0.6); place(sfx, crash(1.1), F(118), 1.0); place(sfx, thunk(60, 0.5), F(119), 1.3); place(sfx, wobble(0.8, 900, 600), F(127), 0.14)
place(sfx, slide(0.3, 400, 700), F(190), 0.3); place(sfx, whoosh(0.5), F(192), 1.0); place(sfx, pop(), F(192), 0.7)
for i in range(11): place(sfx, scrape(0.25) * 0.4 + lp_fast(noise(0.25), 1800) * 0.2, F(206 + i * 7.3), 0.5); place(sfx, dink(523 * 2 ** (i / 12), 0.3), F(212 + i * 7.3), 0.14)
place(sfx, laugh(1.1, 300), F(286), 0.5); place(sfx, laugh(1.0, 240), F(294), 0.45); place(sfx, laugh(1.8, 200), F(321), 0.5); place(sfx, laugh(1.6, 280), F(330), 0.4); place(sfx, laugh(1.4, 170), F(338), 0.4)
for i in range(26): place(sfx, hp_fast(thunk(260, 0.09), 200), F(392 + i * 1.35), 0.35)
place(sfx, bell(0.4), F(383), 0.35); place(sfx, skid(0.3), F(418), 0.5); place(sfx, engine(0.8, 100, 230), F(418), 0.6)
for i in range(9): place(sfx, pop(), F(432 + i * 2.4), 0.4)
place(sfx, engine(2.0, 90, 200), F(441), 0.55)
for f in (460, 465, 470): place(sfx, thunk(140, 0.3), F(f), 1.0); place(sfx, ting(), F(f), 0.4); place(sfx, snap(), F(f), 0.4)
place(sfx, dink(700, 0.4), F(518), 0.2); place(sfx, slide(0.4, 300, 520), F(540), 0.2); place(sfx, laugh(0.8, 260), F(574), 0.35)
for i in range(12): place(sfx, dink(600, 0.2), F(602 + i * 2), 0.16)
for i in range(11): place(sfx, tick(i), F(628 + i * 1.3), 0.3)
place(sfx, slide(1.2, 300, 900), F(648), 0.22); place(sfx, ting(), F(688), 0.35)
fly = [f for f in [700, 714, 722, 729, 734, 738, 742, 746, 750, 753, 756, 758, 761, 764, 766, 769, 771, 774, 776, 779, 781, 784, 788, 792, 797]]
for i, f in enumerate(fly): place(sfx, dink(500 * 2 ** (i / 14), 0.18), F(f), 0.2)
place(sfx, engine(2.5, 95, 200), F(799), 0.55); place(sfx, engine(2.9, 160, 330), F(872), 0.4)
for i, f in enumerate([881, 889, 895, 902, 907, 912, 917, 921, 925, 928, 931, 934, 936, 939, 941, 943, 945, 947, 948, 950, 951, 952, 954]): place(sfx, thunk(120 + i * 2, 0.1), F(f), 0.55)
place(sfx, riser(1.8, 200, 900), F(955), 0.45)
for i in range(9): place(sfx, thunk(58, 0.2), F(956 + i * 5.6), 0.8)
place(sfx, riser(1.7, 300, 1800), F(1008), 0.5); place(sfx, rumble(1.8), F(1008), 0.8); place(sfx, engine(1.7, 200, 420), F(1008), 0.4)
place(sfx, engine(1.0, 150, 500), F(1058), 0.45); place(sfx, crash(0.6), F(1086), 0.5); place(sfx, slide(0.5, 1600, 500), F(1087), 0.3); place(sfx, snap(), F(1086), 0.7)
for i in range(10): place(sfx, thunk(60, 0.2), F(1105 + i * 5), 0.8)
place(sfx, thunk(70, 0.45), F(1177), 1.6); place(sfx, skid(0.75, 1300), F(1178), 0.75)
place(sfx, engine(2.4, 60, 55), F(1204), 0.25); place(sfx, honk(0.12, 520), F(1232), 0.2); place(sfx, honk(0.16, 520), F(1238), 0.2); place(sfx, ting(), F(1206), 0.3)
for i in range(4): place(sfx, pop(), F(1299 + i * 6), 0.8); place(sfx, dink(784 * 2 ** (i / 6), 0.4), F(1299 + i * 6), 0.25)
place(sfx, ting(), F(1334), 0.45); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.75), DUR - 0.8, 0.35)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 1.25 + sfx * 0.55
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../work/mix4_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
