"""Synthesized music bed + SFX for the fridge-magnet short. Usage: python3 audio.py voice.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1361 / 30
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
def clang(f0=420, d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; s = sum(np.sin(2*np.pi*f0*k*t) * np.exp(-t*(5 + 3*i)) / (1 + i*0.5) for i, k in enumerate((1, 2.32, 4.25, 6.63)))
    s[:int(0.3*SR)] += thunk(110, 0.3) * 1.3; return (s * 0.5).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; dark = 629 <= fr < 811 or 916 <= fr < 1021
    if fr >= 1345: continue
    if dark:
        if b % 2 == 0: place(music, pluck(midi([45, 41, 43, 40][(b // 4) % 4]), 0.5, 0.3), t, 0.3)
        place(music, tick(b), t, 0.03); continue
    end = fr >= 1189; prog = [(50, [66, 69, 74]), (47, [62, 66, 71]), (55, [67, 71, 74]), (45, [64, 69, 73])][(b // 4) % 4]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7) - 12), 0.35, 0.4), t, 0.36); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (1.15 if end else 1))
    for k in (0.0, 0.5, 0.75) if b % 2 else (0.5,): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (12 if end else 0)), 0.2, 0.6), t + k * beat, 0.14)
pad(F(629), F(811), [110, 130.8, 164.8], 0.09); pad(F(916), F(1021), [98, 116.5, 146.8], 0.10); pad(F(1189), DUR, [146.8, 185, 220, 293.7], 0.06, 1200)
SHOTS = [53, 105, 144, 196, 237, 300, 375, 439, 530, 586, 629, 702, 764, 811, 867, 916, 946, 1021, 1075, 1121, 1189, 1231, 1279, 1319]
for f in SHOTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
# hook: something rattles behind the iron lock
for f in range(0, 52, 4): place(sfx, thunk(85 + (f * 7) % 40, 0.22), F(f), 0.75 if f < 24 else 0.45); place(sfx, dink(900 + (f * 37) % 300, 0.12), F(f + 1), 0.14)
place(sfx, sting(), 0, 0.3)
for f in (68, 88): place(sfx, clang(380), F(f), 0.75)
place(sfx, creak(0.6, 130), F(106), 0.5); place(sfx, snap(), F(124), 0.9); place(sfx, clang(520), F(124), 0.6); place(sfx, whoosh(0.5), F(126), 0.9)
place(sfx, ting(), F(150), 0.45); place(sfx, slide(0.4, 600, 280), F(178), 0.2)
for i in range(16): place(sfx, pop(), F(199 + i * 1.15), 0.4); place(sfx, dink(700 * 2 ** (i / 12), 0.2), F(199 + i * 1.15), 0.08)
place(sfx, slide(0.5, 300, 800), F(260), 0.3)
place(sfx, creak(0.6, 150), F(334), 0.35); place(sfx, thunk(65, 0.5), F(359), 1.3); place(sfx, clang(340), F(359), 0.7)
place(sfx, leaves(2.1), F(375), 0.3)
for f in (384, 396, 408, 420, 432): place(sfx, squeak(0.12, 900, 1300), F(f), 0.12); place(sfx, dink(2093, 0.4), F(f + 4), 0.1)
steps(444, 474, 5, 0.25); place(sfx, dink(1200, 0.15), F(494), 0.25); place(sfx, pop(), F(504), 0.9); place(sfx, creak(0.3, 220), F(505), 0.35); place(sfx, crash(0.9), F(510), 0.5)
for i in range(12): place(sfx, thunk(170 + (i * 53) % 130, 0.12), F(514 + i * 1.6), 0.3)
for i, f in enumerate(range(530, 586, 2)): place(sfx, tick(i), F(f), 0.14 + 0.005 * i)
for i in range(16): place(sfx, dink(1500 + (i * 173) % 700, 0.18), F(534 + i * 3.2), 0.13)
place(sfx, lp_fast(np.sign(np.sin(2 * np.pi * 100 * np.arange(int(1.8 * SR)) / SR)).astype(np.float32), 1500), F(531), 0.05)
place(sfx, laugh(1.3, 270), F(588), 0.4); place(sfx, laugh(1.2, 340), F(591), 0.28)
place(sfx, rumble(2.0), F(629), 1.0); place(sfx, crash(0.8), F(630), 0.18); place(sfx, rumble(1.4), F(667), 0.7); place(sfx, creak(0.7, 90), F(680), 0.3)
for i in range(3): place(sfx, whoosh(0.6), F(703 + i * 20.7), 0.6); place(sfx, bell(0.3), F(712 + i * 20.7), 0.06)
place(sfx, leaves(1.5), F(764), 0.18)
for f in (770, 786, 800): place(sfx, dink(330, 0.7), F(f), 0.2)
steps(813, 864, 3, 0.22); place(sfx, laugh(1.2, 520), F(818), 0.2); steps(868, 884, 4, 0.25)
place(sfx, creak(0.6, 110), F(896), 0.4); place(sfx, thunk(65, 0.5), F(915), 1.2); place(sfx, clang(300), F(936), 0.9)
for f in range(950, 1018, 16): place(sfx, lp_fast(thunk(75, 0.3), 500), F(f), 1.0)
for f in range(948, 1020, 12): place(sfx, thunk(48, 0.2), F(f), 0.5); place(sfx, thunk(42, 0.2), F(f + 4), 0.35)
place(sfx, creak(0.4, 230), F(1042), 0.2); place(sfx, thunk(150, 0.25), F(1064), 0.9); place(sfx, ting(), F(1065), 0.3)
place(sfx, dink(800, 0.5), F(1084), 0.45); place(sfx, wobble(1.1, 260, 420), F(1084), 0.14)
place(sfx, pop(), F(1150), 0.4); place(sfx, slide(0.5, 300, 900), F(1172), 0.25)
place(sfx, pop(), F(1189), 1.0); place(sfx, cheer(1.4), F(1191), 0.5); place(sfx, ting(), F(1191), 0.4); place(sfx, laugh(0.9, 520), F(1200), 0.22)
place(sfx, wobble(1.4, 300, 520), F(1232), 0.14)
for i in range(14): place(sfx, dink(1600 + (i * 211) % 900, 0.16), F(1254 + i * 1.6), 0.16)
for i in range(16): place(sfx, pop(), F(1281 + i * 1.7), 0.5); place(sfx, dink(587 * 2 ** (i / 12), 0.2), F(1281 + i * 1.7), 0.1)
place(sfx, cheer(2.0), F(1300), 0.45); place(sfx, brass([midi(50), midi(62), midi(66), midi(69)], 0.8), DUR - 0.85, 0.4)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
# the voice stays untouched (gain only); the bed is soft-limited on its own and ducked under speech
speech = np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * 0.46 * (1 - 0.5 * speech) + np.tanh(sfx * 0.8) * 0.25 * (1 - 0.35 * speech)
mix = voice * 0.8 + bed
fade = int(0.05 * SR); mix[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
