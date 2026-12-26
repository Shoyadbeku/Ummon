"""Music bed + SFX under the untouched voice. Usage: python3 audio.py voice.wav mix.wav"""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1238 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", __import__("sys").argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
def P_(sig, f, g): place(sfx, sig, F(f), g)
def fizz(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 9000), 2600) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def jet(d=1.8):
    n = int(d * SR); t = np.arange(n) / SR; e = np.sin(np.pi * t / d) ** 1.5
    return ((lp_fast(noise(d), 700) * 1.6 + hp_fast(lp_fast(noise(d), 3500), 900) * 0.35 + 0.12 * np.sin(2 * np.pi * np.cumsum(900 - 260 * t / d) / SR)) * e).astype(np.float32)
def chirp():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 2600 + 1400 * np.sin(np.pi * t / 0.12)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12) * 0.5).astype(np.float32)
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 158 <= fr < 180: continue
    calm = 283 <= fr < 436 or 552 <= fr < 676; k = 0.55 if calm else 1
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 12)), 0.4, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * k)
    for i, q in enumerate((0, 0.5) if calm else (0, 0.25, 0.5, 0.75)): place(music, pluck(midi(prog[1][(b + i) % 3] + 12), 0.15, 0.55), t + q * beat, 0.1)
for f in (46, 183, 226, 283, 338, 381, 437, 497, 552, 611, 676, 710, 757, 788, 808, 862, 897, 931, 962, 1016, 1065, 1148, 1183, 1213): place(sfx, whoosh(0.42), F(f) - 0.18, 0.45)
P_(jet(1.6), 0, 0.7); P_(ting(), 0, 0.3); P_(cheer(1.4), 4, 0.35)
P_(whoosh(0.5), 55, 0.9); P_(ting(), 64, 0.3)
for i, f in enumerate((82, 100, 117)): P_(pop(), f, 0.9); P_(dink([784, 988, 1175][i], 0.6), f, 0.35)
for f in (162, 166, 170): P_(thunk(75, 0.35), f, 1.2)
P_(slide(0.4, 500, 220), 172, 0.25); P_(thunk(110, 0.2), 190, 0.5)
P_(fizz(1.5), 226, 0.28); P_(ting(), 266, 0.4); P_(thunk(80, 0.35), 270, 0.7)
P_(thunk(70, 0.4), 325, 1.4); P_(crash(0.3), 325, 0.25); P_(slide(0.8, 420, 190), 292, 0.18)
P_(jet(1.6), 336, 0.4); P_(jet(2.2), 378, 0.45); P_(slide(0.6, 380, 240), 412, 0.15)
P_(ting(), 440, 0.35); P_(laugh(0.9, 190), 471, 0.4); P_(cheer(0.8), 466, 0.25); P_(wobble(1.8, 180, 260), 497, 0.35)
for k in range(5): P_(slide(0.45, 300, 900), 506 + k * 9, 0.18); P_(thunk(150, 0.2), 520 + k * 9, 0.7); P_(dink(1300, 0.2), 520 + k * 9, 0.15)
steps(556, 582, 7, 0.3); P_(laugh(0.5, 170), 588, 0.2)
for i, f in enumerate((620, 634, 648)): P_(thunk(95, 0.3), f, 0.7); P_(dink([659, 784, 1047][i], 0.9), f, 0.4)
P_(rumble(1.1), 676, 0.5); P_(laugh(0.7, 140), 684, 0.3)
for k in range(12): f = 743 + (k % 6) * 2.2 + (k // 6) * 13; P_(dink(900 + 110 * (k % 6), 0.35), f, 0.22); P_(slide(0.3, 1300, 500), f - 13, 0.08)
P_(fizz(1.1), 757, 0.4)
for f in (762, 768, 775, 781): P_(pop(), f, 0.4)
P_(ting(), 789, 0.4); P_(slide(0.3, 500, 800), 794, 0.15); steps(810, 860, 8, 0.25)
P_(dink(1500, 0.3), 873, 0.25)
for f in (877, 879, 882, 885, 888): P_(crunch(), f, 0.6)
P_(creak(0.4, 110), 878, 0.3)
for f in (906, 912, 917, 923, 928): P_(pop(), f, 0.5); P_(thunk(260, 0.1), f, 0.2)
for f in (933, 936, 939): P_(chirp(), f, 0.45)
P_(thunk(85, 0.35), 944, 1.4); P_(splash(0.4), 944, 0.4); P_(cuckoo(), 950, 0.12)
for i, f in enumerate((964, 973, 982)): P_(pop(), f, 0.8); P_(dink([880, 1047, 1319][i], 0.5), f, 0.35)
P_(cheer(0.8), 991, 0.25); P_(fizz(1.4), 1022, 0.28)
for k in range(8): P_(splash(0.25), 1020 + k * 5, 0.18)
for k in range(16): P_(thunk(150 - 3 * k, 0.25), 1086 + k * 3.9, 0.75); P_(dink(700 + (k * 53) % 300, 0.15), 1086 + k * 3.9, 0.12)
P_(creak(0.7, 90), 1118, 0.35); P_(bell(0.35), 1138, 0.35)
for k in range(24): P_(crunch(), 1149 + k * 2.4, 0.16)
for k in range(8): P_(dink(1700 + 120 * (k % 3), 0.2), 1151 + k * 7, 0.14)
P_(water(1.0), 1183, 0.35); P_(slide(0.5, 700, 180), 1197, 0.3); P_(jet(1.1), 1208, 0.55); P_(ting(), 1216, 0.4)
P_(brass([midi(57), midi(60), midi(64), midi(69)], 0.7), 1217, 0.25)
# voice stays untouched (gain 1, no compression/clipping); the bed is ducked under it
voice = load_voice()
ve = np.abs(voice); k = int(0.06 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / (ve.max() * 0.25), 0, 1)
bed = music * duck * 0.42 + np.tanh(sfx * 0.9) * (0.45 + 0.55 * duck) * 0.27
bed[-1500:] *= np.linspace(1, 0, 1500)
room = np.maximum(0.03, 0.955 - np.convolve(np.pad(np.abs(voice), 240, "edge"), np.ones(1), "same")[240:-240])  # headroom left by the voice
bed = np.clip(bed, -room, room); mix = (voice + bed) * 0.89  # plain -1 dB trim, so AAC does not clip
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)))
act = ve > ve.max() * 0.15; print("voice/bed dB while speaking", round(rms(voice[act]) - rms(bed[act]), 1), "peak", np.abs(mix).max(), "bed clipped", np.mean(np.abs(bed) >= room))
with wave.open("../work/mix.wav" if len(__import__("sys").argv) < 3 else __import__("sys").argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
