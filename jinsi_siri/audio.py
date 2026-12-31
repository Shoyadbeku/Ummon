"""Synthesized music bed + SFX for 'Jinsi siri', mixed under ../work/ovoz.wav."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1209 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/ovoz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def clang(d=0.7, f0=880):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f0 * k * t) * np.exp(-t * (7 + 3 * k)) / (1 + 0.4 * k) for k in (1, 2.76, 5.4)) * 0.4 + hp_fast(noise(d), 2500) * np.exp(-t * 70) * 0.6).astype(np.float32)
def rip(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 7000), 900) * (0.45 + 0.55 * (np.mod(t * (55 + 90 * t), 1) < 0.5)) * np.minimum(1, t / 0.02) * np.exp(-t * 3.2) * 1.3).astype(np.float32)
# music: bouncy western pluck + kick/snare; dark and thin while the pocket fails, silent for the last instant before it rips
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(43, [59, 62, 67]), (48, [60, 64, 67]), (50, [62, 66, 69]), (43, [59, 62, 67])][(b // 4) % 4]
    if 716 <= fr < 750 or 777 <= fr < 798: continue
    dark = 628 <= fr < 716; tr = -3 if dark else 0; g = 0.5 if dark else 1
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.36); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * g)
    for q, k in enumerate((0.0, 0.5, 0.75)): place(music, pluck(midi(prog[1][(b + q) % 3] + 12 + tr), 0.18, 0.72), t + k * beat, 0.12)
CUTS = [49, 76, 115, 164, 203, 281, 333, 397, 448, 496, 577, 628, 685, 750, 777, 814, 863, 937, 997, 1052, 1135]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
for f in (2, 20, 38): place(sfx, clang(0.7, 820), F(f), 0.9); place(sfx, thunk(85, 0.35), F(f), 1.0)
place(sfx, ting(), F(52), 0.3); place(sfx, ting(), F(61), 0.35)
for k in range(3): place(sfx, slide(0.12, 230, 180), F(84 + k * 4), 0.4)
place(sfx, slide(0.55, 1100, 350), F(97), 0.35)
for i in range(44): place(sfx, dink(1500 + (i * 311) % 1300, 0.18), F(125 + i * 0.85), 0.16)
place(sfx, ting(), F(134), 0.3)
for f in (172, 183, 194): place(sfx, clang(0.5, 1050), F(f), 0.7)
steps(203, 224, 4, 0.2)
for i in range(24): place(sfx, tick(i), F(249 + i * 1.3), 0.22)
for i in range(4): place(sfx, whoosh(0.2), F(250 + i * 7), 0.35)
for i, f in enumerate((290, 297, 304, 311)): place(sfx, pop(), F(f), 0.7); place(sfx, dink(784 * 2 ** (i * 2 / 12), 0.35), F(f), 0.25)
place(sfx, slide(0.5, 900, 500), F(336), 0.15); place(sfx, scrape(1.15), F(353), 0.7); place(sfx, squeak(0.9, 1500, 1050), F(355), 0.16)
place(sfx, laugh(1.5, 260), F(399), 0.4); place(sfx, laugh(1.3, 380), F(405), 0.25)
place(sfx, pop(), F(457), 0.6); place(sfx, slide(0.3, 400, 900), F(457), 0.25)
place(sfx, slide(0.5, 520, 300), F(500), 0.22)
for i, f in enumerate((540, 544, 548, 551, 555, 557, 560)): place(sfx, pop(), F(f), 0.5)
place(sfx, rumble(1.6), F(577), 0.6)
for i in range(12): place(sfx, clang(0.15, 500), F(578 + i * 4), 0.1)
for f, p in ((634, 700), (645, 520), (657, 610), (669, 330), (676, 300)): place(sfx, thunk(110, 0.3), F(f), 1.0); place(sfx, clang(0.4, p), F(f), 0.35)
place(sfx, creak(1.3, 110), F(687), 0.5)
for i in range(7): place(sfx, snap(), F(694 + i * 4.5), 0.18); place(sfx, dink(900 + 60 * i, 0.12), F(694 + i * 4.5), 0.15)
place(sfx, rip(0.65), F(732), 0.95); place(sfx, crash(0.9), F(757), 0.55)
for i, f in enumerate((757, 760, 763, 766)): place(sfx, clang(0.5, 420 + 130 * i), F(f), 0.35); place(sfx, thunk(90, 0.3), F(f), 0.7)
place(sfx, ting(), F(800), 0.7); place(sfx, pop(), F(800), 0.6)
for i in range(6): place(sfx, whoosh(0.16), F(815 + i * 3), 0.4); place(sfx, thunk(130, 0.12), F(819 + i * 3), 0.35)
place(sfx, creak(0.9, 130), F(834), 0.25)
for f in (893, 916): place(sfx, whoosh(0.25), F(f - 7), 0.5); place(sfx, clang(0.9, 760), F(f), 1.0); place(sfx, thunk(65, 0.45), F(f), 1.3)
place(sfx, ting(), F(927), 0.35)
steps(938, 994, 4, 0.22); place(sfx, creak(1.4, 170), F(945), 0.35); place(sfx, squeak(0.5, 300, 600), F(955), 0.2)
for f in (1004, 1024, 1040): place(sfx, ting(), F(f), 0.28)
place(sfx, whoosh(1.6), F(1054), 0.6); place(sfx, cheer(2.3), F(1058), 0.3)
for f in (1146, 1158, 1184): place(sfx, ting(), F(f), 0.25)
place(sfx, brass([midi(43), midi(55), midi(59), midi(62)], 0.8), DUR - 0.85, 0.3)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
duck_fx = 1 - 0.5 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)  # the voice itself is never processed, only gained
mix = (voice + music * duck * 0.55 + sfx * duck_fx * 0.32) * 0.7
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
