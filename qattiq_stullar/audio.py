"""Synthesized music bed + SFX for the soldier short, mixed under voice.mp3."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1280 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/full.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(48, [60, 64, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67])][(b // 4) % 4]
    if 103 < fr < 130 or 588 <= fr < 694 or 951 <= fr < 984: continue
    place(music, pluck(midi(prog[0] - (0 if b % 2 == 0 else 5)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, 0.42 if b % 2 == 0 else 0.2)
    for k in (0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12), 0.16, 0.6), t + k * beat, 0.12)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)
def squeak(d=0.5, f0=500, f1=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 40 * np.sin(2 * np.pi * 9 * t)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) * 0.25).astype(np.float32)

for f in (0, 40, 70, 127, 161): place(sfx, whoosh(0.45), max(0, F(f) - 0.18), 0.55)
place(sfx, thunk(120, 0.35), 0.0, 0.9); place(sfx, pop(), F(8), 0.6); place(sfx, ting(), F(12), 0.28)
place(sfx, squeak(0.35, 260, 340), F(76), 0.16); place(sfx, squeak(0.35, 240, 320), F(90), 0.16)
place(sfx, whoosh(0.7), F(103), 1.3); place(sfx, scrape(0.5), F(104), 0.55); place(sfx, squeak(0.45, 500, 900), F(112), 0.22)
place(sfx, squeak(0.5, 1300, 350), F(130), 0.25)
for f in (131, 134): place(sfx, thunk(150, 0.3), F(f), 0.9); place(sfx, ting(), F(f), 0.2)
for f in (144, 148): place(sfx, thunk(75, 0.4), F(f), 1.3); place(sfx, snap(), F(f), 0.4); place(sfx, pop(), F(f) + 0.05, 0.4)
for f in (162, 163, 164, 167): place(sfx, thunk(170, 0.25), F(f), 0.6)
place(sfx, thunk(90, 0.4), F(168), 0.8); place(sfx, ting(), F(173), 0.45)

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
for f in (190, 239, 305, 361, 449, 530, 588, 647, 694, 761, 806, 900, 951, 980, 1012, 1103, 1174, 1216): place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
for f in (198, 208, 218, 228, 244, 252, 260, 270, 280): place(sfx, lp_fast(whoosh(0.32) + scrape(0.32)[:int(0.32 * SR)] * 0.15, 3000), F(f), 0.75)
place(sfx, ting(), F(290), 0.35)
place(sfx, laugh(1.7, 230), F(308), 0.6); place(sfx, laugh(1.5, 330), F(316), 0.45); place(sfx, laugh(1.3, 180), F(328), 0.45)
for f in (368, 384, 400, 416, 432): place(sfx, squeak(0.3, 300, 420), F(f), 0.2)
place(sfx, pop(), F(390), 0.5); steps(449, 528, 4, 0.25); place(sfx, squeak(0.4, 500, 900), F(455), 0.16)
place(sfx, pop(), F(534), 0.4); place(sfx, wobble(1.9, 700, 260), F(588), 0.32); pad(F(588), F(647), [110, 116.5], 0.12)
pad(F(647), F(694), [65.4, 98, 77.8], 0.12, 600); place(sfx, sting() * 0.5, F(647), 0.4)
place(sfx, tick(0), F(700), 0.4); place(sfx, tick(1), F(715), 0.4); place(sfx, thunk(70, 0.45), F(742), 1.6); place(sfx, squeak(0.35, 260, 180), F(743), 0.55)
place(sfx, ting(), F(761), 0.3); place(sfx, ting(), F(782), 0.3); place(sfx, pop(), F(806), 0.8)
for k in range(4): place(sfx, pop(), F(819 + 3 * k), 0.6); place(sfx, tick(k), F(850 + 3 * k), 0.5)
place(sfx, bell(1.4), F(850), 0.5)
for f in range(826, 850, 12): place(sfx, thunk(60, 0.25), F(f), 0.6)
for f in range(852, 899, 6): place(sfx, thunk(60, 0.2), F(f), 0.5)
for f in (906, 919, 932, 944): place(sfx, squeak(0.3, 280, 430), F(f), 0.22)
for k, f in enumerate(range(951, 974, 2)): place(sfx, tick(k), F(f), 0.55)
place(sfx, bell(0.5), F(973), 0.5); place(sfx, squeak(0.35, 400, 1100), F(984), 0.35); place(sfx, squeak(0.35, 500, 1300), F(989), 0.3); place(sfx, thunk(90, 0.3), F(1000), 0.6)
for f in range(1014, 1070, 5): place(sfx, crunch(), F(f), 0.55)
place(sfx, whoosh(0.5), F(1079), 0.9); steps(1080, 1102, 4, 0.3); steps(1118, 1140, 4, 0.3)
for f in (1138, 1143): place(sfx, thunk(90, 0.35), F(f), 0.9)
for f in (1148, 1152, 1155): place(sfx, pop(), F(f), 0.5)
steps(1174, 1214, 3, 0.25); place(sfx, ting(), F(1190), 0.3); place(sfx, ting(), F(1204), 0.3)
for k, f in enumerate((1219, 1226, 1233)): place(sfx, thunk(120 - 20 * k, 0.4), F(f), 0.9 + 0.25 * k); place(sfx, ting(), F(f) + 0.04, 0.35 + 0.1 * k)
place(sfx, laugh(1.4, 210), F(1238), 0.45); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.9), DUR - 0.95, 0.35)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 1.25 + sfx * 0.55
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
