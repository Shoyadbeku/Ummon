"""Shina siri: sintez musiqa + effektlar. Ishlatish: python3 audio.py ovoz.wav mix.wav. Ovoz faqat chiziqli balandlikda, ishlovsiz qoladi."""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 937 / 30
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
def engine(d, f0=70):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.12 * np.sin(2 * np.pi * 0.9 * t)); ph = np.cumsum(f) / SR
    return (lp_fast((np.mod(ph, 1) - 0.5 + 0.5 * (np.mod(ph * 2, 1) - 0.5)).astype(np.float32), 420) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def screech(d, f0=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 7 * t) - 0.2 * t / d); s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.51) / SR)
    return ((s * 0.4 + hp_fast(noise(d), 1500)[:n] * 0.3) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.15)).astype(np.float32)
def hiss(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 2500) * np.exp(-t * 4 / d) * np.minimum(1, t / 0.02) * 0.5).astype(np.float32)
def boing(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR; f = 210 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5) + 160 * t; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112; S_ = lambda s, f, g: place(sfx, s, F(f), g)
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 440 <= fr < 474: continue                       # sir oldidan jimlik
    dark = 398 <= fr < 440 or 637 <= fr < 752; off = b % 2
    place(music, pluck(midi(prog[0] + (7 if off else 0)), 0.34, 0.45), t, 0.34); place(music, drum("snare" if off else "kick"), t, (0.17 if off else 0.4) * (0.6 if dark else 1))
    if not dark:
        for k, q in ((0.0, 0), (0.5, 1), (0.75, 2)): place(music, pluck(midi(prog[1][(b + q) % 3] + 12), 0.15, 0.65), t + k * beat, 0.11)
    else: place(music, pluck(midi(prog[1][b % 3] - 12), 0.5, 0.3), t + 0.5 * beat, 0.16)
pad(F(398), F(474), [midi(45), midi(52), midi(57)], 0.10); pad(F(637), F(752), [midi(41), midi(48), midi(56)], 0.09)
for f in (44, 130, 161, 204, 265, 330, 398, 450, 515, 586, 637, 682, 753, 812, 848, 882): place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
S_(rumble(0.8), 0, 0.8); S_(screech(0.45, 700), 3, 0.22); S_(thunk(65, 0.5), 15, 1.2); S_(hiss(0.5), 16, 0.3); S_(slide(0.35, 300, 800), 31, 0.35)
S_(slide(0.5, 900, 260), 45, 0.3); S_(thunk(75, 0.45), 60, 1.2); S_(creak(0.3, 150), 62, 0.25)
for i, f in enumerate((136, 143, 150)): S_(pop(), f, 0.8); S_(thunk(110 + 20 * i, 0.3), f + 3, 0.8); S_(dink(660 * 2 ** (i / 4), 0.35), f + 3, 0.2)
steps(166, 203, 4, 0.28); S_(bell(0.4), 163, 0.2); S_(thunk(90, 0.3), 190, 0.6)
S_(thunk(140, 0.2), 226, 0.3); S_(slide(0.35, 420, 260), 246, 0.25); steps(222, 262, 9, 0.18)
S_(rumble(0.7), 266, 0.5); S_(hiss(1.0), 283, 0.7); S_(creak(0.5, 90), 284, 0.5); S_(thunk(60, 0.5), 303, 1.0); S_(pop(), 308, 0.4)
S_(laugh(1.9, 230), 332, 0.42); S_(laugh(1.7, 320), 342, 0.3); S_(laugh(1.3, 180), 358, 0.35)
S_(ting(), 405, 0.35); S_(wobble(0.8, 300, 700), 408, 0.14); S_(whoosh(0.9), 424, 0.6); S_(dink(1318, 0.5), 436, 0.2)
for f in (452, 458, 464): S_(thunk(190, 0.1), f, 0.2)
S_(boing(), 474, 0.7); S_(bell(0.5), 477, 0.2); S_(ting(), 478, 0.4)
for i in range(12): S_(tick(i), 484 + 2 * i, 0.28)
S_(engine(2.4, 62), 515, 0.5)
for i, f in enumerate((529, 536, 543, 550, 558, 565)): S_(whoosh(0.2), f, 0.35); S_(tick(i), f, 0.25)
for f in (517, 532, 550, 568): S_(dink(880, 0.3), f, 0.1)
S_(rumble(1.0), 588, 0.7); S_(slide(0.9, 500, 180), 588, 0.18); S_(thunk(85, 0.4), 619, 1.1); S_(bell(0.35), 622, 0.3)
place(sfx, hp_fast(lp_fast(noise(1.55), 6000), 900) * 0.16, F(637), 1.0); S_(screech(0.5, 820), 645, 0.2); S_(screech(0.5, 950), 664, 0.18); S_(snap(), 668, 0.7); S_(rumble(1.0), 668, 1.3); S_(splash(0.6), 650, 0.3); S_(splash(0.6), 672, 0.3)
place(sfx, lp_fast(noise(2.3), 700) * 0.25, F(682), 0.7); S_(screech(1.1, 760), 690, 0.18); S_(thunk(60, 0.5), 728, 1.4); S_(splash(0.7), 728, 0.5); S_(crash(0.5), 729, 0.3); S_(wobble(0.7, 700, 500), 734, 0.15)
for f in (757, 766, 776, 784): S_(dink(1500 + f % 7 * 120, 0.2), f, 0.14)
S_(slide(0.3, 300, 900), 789, 0.35)
for i, f in enumerate((801, 804, 807, 811, 815)): S_(thunk(160 + 30 * i, 0.2), f, 0.4); S_(dink(1200 + 260 * i, 0.3), f, 0.14)
S_(slide(0.4, 800, 300), 824, 0.25); S_(ting(), 838, 0.45)
S_(whoosh(0.5), 852, 0.7); S_(pop(), 856, 0.5); S_(thunk(80, 0.4), 869, 1.2); S_(boing(0.4), 870, 0.3)
S_(pop(), 885, 0.6)
for i in range(10): S_(tick(i), 892 + 2 * i, 0.4)
S_(bell(0.5), 912, 0.35); S_(ting(), 912, 0.5); S_(cheer(0.75), 913, 0.25); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.7), DUR - 0.75, 0.3)
voice = load_voice(); ve = np.abs(voice); k = int(0.05 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); act = np.clip(ve / max(ve.max() * 0.2, 1e-6), 0, 1); m = int(0.2 * SR); act = np.convolve(act, np.ones(m) / m, "same")
bed = np.tanh(music * (1 - 0.5 * act) * 0.62 + sfx * (1 - 0.4 * act) * 0.34); mix = voice * 0.85 + bed * 0.85
fade = int(0.04 * SR); bed[-fade:] *= np.linspace(1, 0, fade); mix = voice * 0.85 + bed * 0.85
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x[act > 0.5] ** 2)) + 1e-9); print("ovoz/fon farqi dB:", round(rms(voice) - rms(bed), 1), "cho'qqi:", round(float(np.abs(mix).max()), 3))
if np.abs(mix).max() > 0.89: mix *= 0.89 / np.abs(mix).max()
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
w = int(0.25 * SR); low = [(i * w / SR, round(rms_(voice[i * w:(i + 1) * w]) - rms_(bed[i * w:(i + 1) * w]), 1)) for i in range(N // w) if act[i * w:(i + 1) * w].mean() > 0.6] if (rms_ := lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)) else 0
print("ovoz eng kam ustun joylar (s, dB):", sorted(low, key=lambda q: q[1])[:8])
