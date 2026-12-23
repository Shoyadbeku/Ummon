"""Synthesized music bed + SFX for "Uzilgan shlang", mixed under the voice. Run: WORK=<dir with orig.wav> python3 audio.py."""
import numpy as np, os, subprocess, wave
WORK = os.environ.get("WORK", "../work")

SR = 48000
DUR = 1224 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{WORK}/orig.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def boom(d=2.6):
    n = int(d * SR); t = np.arange(n) / SR; f = 34 + 70 * np.exp(-t * 7)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * 1.3 + lp_fast(noise(d), 1400) * np.exp(-t * 3.2) * 1.2 + lp_fast(noise(d), 260) * np.exp(-t * 1.4) * 1.6
    return np.tanh(s * 1.3).astype(np.float32)
def engine(d, f0=60, f1=95):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d; s = np.mod(np.cumsum(f) / SR, 1) * 2 - 1 + 0.5 * (np.mod(np.cumsum(f * 0.5) / SR, 1) * 2 - 1)
    return (lp_fast(s.astype(np.float32), 520) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.12) * 0.5).astype(np.float32)
def spray(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 5000), 700) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.15) * 0.5).astype(np.float32)
def clack():
    n = int(0.22 * SR); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * 820 * t) + 0.6 * np.sin(2 * np.pi * 1730 * t)) * np.exp(-t * 34) + thunk(130, 0.22) * 0.9).astype(np.float32)
def uncork(g=1.0): return (snap() * 0.7 + np.pad(pop(), (0, int(0.5 * SR) - int(0.12 * SR)))) * g
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; tense = 792 <= fr < 981; sad = 534 <= fr < 578
    if 975 <= fr < 1022: continue
    prog = ([(45, [57, 60, 64]), (44, [56, 59, 64]), (43, [58, 62, 67]), (41, [57, 60, 65])] if tense or sad else [(48, [64, 67, 72]), (53, [65, 69, 72]), (45, [60, 64, 69]), (43, [62, 67, 71])])[(b // 4) % 4]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34)
    if not sad: place(music, drum("kick" if b % 2 == 0 or tense else "snare"), t, 0.42 if b % 2 == 0 or tense else 0.18)
    for k in ((0.5,) if sad else (0.25, 0.5, 0.75)): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (0 if tense else 12)), 0.16, 0.6), t + k * beat, 0.11)
for q in (0, 2): pad(F(792 + q * 47), F(792 + (q + 2) * 47), [midi(45 + q), midi(52 + q), midi(60 + q)], 0.05)
CUTS = [43, 92, 126, 184, 228, 292, 355, 405, 470, 534, 578, 653, 700, 752, 792, 862, 956, 1024, 1072, 1162]
for f in CUTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, engine(0.45, 80, 130), 0, 0.5); place(sfx, creak(0.42, 220), 0, 0.5); place(sfx, uncork(), F(12.5), 1.2); place(sfx, engine(1.0, 90, 130), F(14), 0.3); steps(20, 43, 4, 0.2)
place(sfx, ting(), F(64), 0.35)
place(sfx, dink(700), F(96), 0.2); place(sfx, crash(0.3), F(96), 0.2); place(sfx, slide(0.22, 210, 160), F(108), 0.5); place(sfx, whoosh(0.4), F(116), 0.8); place(sfx, crash(0.6), F(124), 0.2)
for f in (140, 151): place(sfx, creak(0.25, 260), F(f), 0.35)
place(sfx, uncork(), F(160.5), 1.1); place(sfx, ting(), F(167), 0.3)
place(sfx, whoosh(0.2), F(204), 0.5); place(sfx, thunk(75, 0.4), F(209), 1.3)
for f in (262, 279): place(sfx, thunk(80, 0.4), F(f), 1.2); place(sfx, dink(1500, 0.2), F(f + 4), 0.2)
place(sfx, laugh(0.5, 120), F(232), 0.18)
for f in (318, 331, 344): place(sfx, uncork(), F(f - 0.5), 0.9); place(sfx, thunk(120, 0.2), F(f + 9), 0.4)
for i in range(4): place(sfx, thunk(140 + 25 * i, 0.22), F(358 + i * 9), 0.7); place(sfx, bell(0.18), F(359 + i * 9), 0.12)
for i in range(14): place(sfx, leaves(0.12) * 1.0 if False else tick(i), F(361 + i * 3), 0.08)
place(sfx, spray(2.1), F(405), 0.55); place(sfx, splash(0.8), F(412), 0.3); steps(408, 468, 5, 0.22)
for k, (f0, a) in enumerate([(260, 470), (330, 476), (210, 484), (290, 502), (240, 516), (320, 526)]): place(sfx, laugh(1.3, f0), F(a), 0.28)
place(sfx, slide(0.7, 420, 210), F(538), 0.28); place(sfx, laugh(1.1, 250), F(546), 0.12)
place(sfx, ting(), F(580), 0.35)
for i in range(12): place(sfx, pop(), F(579 + i * 2.2), 0.3)
place(sfx, engine(2.0, 110, 140), F(588), 0.14)
place(sfx, slide(0.7, 330, 230), F(664), 0.12); place(sfx, slide(0.4, 900, 1200), F(690), 0.1)
steps(700, 740, 6, 0.28); place(sfx, dink(1200, 0.3), F(716), 0.22); place(sfx, dink(1200, 0.3), F(728), 0.22); place(sfx, thunk(110, 0.25), F(745), 0.7)
place(sfx, engine(1.35, 60, 135), F(752), 0.5); steps(756, 791, 4, 0.2); place(sfx, creak(0.7, 160), F(770), 0.3)
for f in range(792, 860, 14): place(sfx, creak(0.35, 130), F(f), 0.35); place(sfx, engine(0.4, 90, 150), F(f), 0.35); place(sfx, squeak(0.25, 700, 950), F(f + 2), 0.18)
for i, f in enumerate(range(862, 930, 14)): place(sfx, creak(0.4, 110), F(f), 0.4 + 0.06 * i); place(sfx, engine(0.4, 95, 160), F(f), 0.35); place(sfx, thunk(90, 0.25), F(f + 9), 0.35 + 0.12 * i)
place(sfx, crash(1.0), F(930.5), 1.2); place(sfx, thunk(60, 0.5), F(931), 1.5); place(sfx, thunk(55, 0.5), F(945), 1.6); place(sfx, crash(0.5), F(945), 0.7); place(sfx, spray(1.5), F(934), 0.3)
for f in (958, 966, 973): place(sfx, bell(0.12), F(f), 0.45); place(sfx, snap(), F(f), 0.25)
steps(956, 981, 3, 0.25); place(sfx, slide(0.7, 500, 1100), F(959), 0.16)
place(sfx, boom(), F(981), 1.9); place(sfx, crash(1.2), F(984), 0.5); place(sfx, slide(0.6, 900, 300), F(984), 0.12); place(sfx, thunk(100, 0.3), F(1002), 0.9); place(sfx, cuckoo(), F(1009), 0.16)
place(sfx, ting(), F(1026), 0.45); place(sfx, water(2.1) * np.minimum(1, np.linspace(0, 8, int(2.1 * SR))).astype(np.float32), F(1030), 0.18)
place(sfx, creak(0.45, 200), F(1073), 0.45); place(sfx, uncork(), F(1086.5), 1.2); place(sfx, splash(0.4), F(1088), 0.4); place(sfx, clack(), F(1099), 1.0); place(sfx, clack(), F(1111), 1.1); place(sfx, ting(), F(1115), 0.35)
for i in range(3): place(sfx, dink(1500 - 200 * i, 0.15), F(1118 + 6 * i), 0.12)
place(sfx, cheer(1.9), F(1162), 0.4); place(sfx, ting(), F(1164), 0.4)
for i in range(6): place(sfx, pop(), F(1164 + i * 4), 0.35)
place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.8), DUR - 0.85, 0.3)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
# The voice itself is never processed: only the bed (music + SFX) is turned down where it would come too close to it.
def smooth(x, k):
    c = np.cumsum(np.pad(x.astype(np.float64), (k // 2 + 1, k - k // 2 - 1), "edge")); c = np.concatenate([[0], c]); return (c[k:] - c[:-k])[:len(x)] / k
def level(x, d=0.12): return np.sqrt(np.maximum(smooth(x.astype(np.float64) ** 2, int(d * SR)), 1e-12))
hold = level(voice, 0.35)
talk = np.clip(hold / (np.sqrt(np.mean(voice ** 2)) * 0.5), 0, 1)
bed = music * (1 - 0.45 * talk) + sfx * 0.5
margin = np.full(N, 10.0); a, b = int(F(979) * SR), int(F(1003) * SR); margin[a:b] = 6.0
ceil = np.maximum(hold * 10 ** (-margin / 20), 0.05)
g = np.minimum(1, ceil / level(bed)); g = smooth(g, int(0.04 * SR))
bed = np.tanh(bed * g / 0.35) * 0.35
mix = voice + bed
mix = mix / max(1.0, np.abs(mix).max() / 0.98)
fade = int(0.03 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
db = lambda x: 20 * np.log10(np.std(x) + 1e-9)
print("voice over bed, dB per 2 s:", [round(float(db(voice[q:q + 2 * SR]) - db(bed[q:q + 2 * SR])), 1) for q in range(0, N - SR, 2 * SR)])
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(f"{WORK}/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
