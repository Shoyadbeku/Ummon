"""Synthesized music bed + SFX for "Sariq plitka", mixed under the narration."""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1227 / 30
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
def koto(f, d=0.9):  # plucked string with a small bend, pentatonic lead
    n = int(d * SR); t = np.arange(n) / SR; fr = f * (1 + 0.012 * np.exp(-t * 14)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return (sum(np.sin((k + 1) * ph) * np.exp(-t * (4 + 2.2 * k)) / (k + 1) ** 0.9 for k in range(7)) * np.minimum(1, t / 0.002) * 0.6).astype(np.float32)
def taiko(g=1.0):
    n = int(0.6 * SR); t = np.arange(n) / SR; f = 62 + 60 * np.exp(-t * 26)
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5) + lp_fast(noise(0.6), 900)[:n] * np.exp(-t * 45) * 0.6) * g).astype(np.float32)
def horn(d=0.5, fs=(415, 523)):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(sum(np.sign(np.sin(2 * np.pi * f * t)) for f in fs).astype(np.float32), 2200) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05) * 0.3).astype(np.float32)
def train_run(d, peak):  # rumble with rail clacks, loudest at `peak` seconds
    n = int(d * SR); t = np.arange(n) / SR; e = np.exp(-((t - peak) / (0.38 * d)) ** 2); s = lp_fast(noise(d)[:n], 420) * 2.2 + hp_fast(lp_fast(noise(d)[:n], 3500), 900) * 0.25
    for k in range(int(d / 0.17)): i0 = int(k * 0.17 * SR); g = thunk(130 + 30 * (k % 2), 0.12); s[i0:i0 + len(g)] += g[: n - i0] * 0.9
    return (s * e * np.minimum(1, (d - t) / 0.12)).astype(np.float32)
def car_pass(d=0.6): n = int(d * SR); t = np.arange(n) / SR; e = np.exp(-((t - d * 0.5) / (d * 0.2)) ** 2); f = 150 - 50 * t / d; return ((lp_fast(noise(d)[:n], 1400) * 1.2 + np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12) * e).astype(np.float32)
PENTA = [62, 64, 67, 69, 71, 74, 76, 79]; MEL = [4, 5, 7, 5, 4, 2, 3, 4, 5, 4, 2, 1, 0, 2, 4, 3]; BASS = [50, 47, 43, 45]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    sad = 536 <= fr < 700; big = fr >= 975
    if 560 <= fr < 578: continue
    root = BASS[(b // 4) % 4] - (3 if sad else 0)
    if not sad or b % 2 == 0: place(music, pluck(midi(root + (0 if b % 2 == 0 else 7)), 0.4, 0.4), t, 0.32)
    if not sad: place(music, taiko() if b % 4 == 0 else drum("kick" if b % 2 == 0 else "snare"), t, 0.42 if b % 4 == 0 else (0.3 if b % 2 == 0 else 0.15))
    place(music, koto(midi(PENTA[MEL[b % 16]] + (-3 if sad else 0))), t, 0.17 if not sad else 0.13)
    if not sad:
        place(music, koto(midi(PENTA[MEL[(b * 3 + 5) % 16]] + 12), 0.4), t + beat / 2, 0.07)
        for k in (0.25, 0.5, 0.75): place(music, hp_fast(noise(0.05), 6000) * np.exp(-np.arange(int(0.05 * SR)) / 500).astype(np.float32), t + k * beat, 0.05)
    if big and b % 4 == 0: pad(t, min(DUR, t + 4 * beat), [midi(root + 12), midi(root + 19), midi(root + 24)], 0.045)
SHOTS = [31, 68, 97, 142, 190, 225, 266, 315, 364, 399, 420, 463, 507, 544, 568, 598, 640, 684, 718, 767, 823, 864, 908, 975, 1053, 1114, 1158, 1196]
for f in SHOTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.42)
place(sfx, ting(), 0, 0.35); place(sfx, whoosh(0.35), F(4), 0.7); place(sfx, thunk(60, 0.5), F(15), 1.5); place(sfx, crash(0.5), F(15), 0.35); place(sfx, pop(), F(16), 0.6)
steps(33, 67, 6, 0.22); place(sfx, train_run(1.0, 0.75), F(68), 0.5); place(sfx, horn(0.3), F(74), 0.18)
place(sfx, tick(0), F(104), 0.2); place(sfx, creak(0.3, 120), F(116), 0.35); place(sfx, crash(0.7), F(121), 0.45)
for i in range(22): place(sfx, pop(), F(143 + i * 1.3), 0.38); place(sfx, dink(523 * 2 ** (i / 14), 0.2), F(143 + i * 1.3), 0.09)
place(sfx, ting(), F(178), 0.3); place(sfx, dink(1047, 0.4), F(193), 0.18)
for f in (228, 242, 256): place(sfx, thunk(150, 0.25), F(f), 1.2)
place(sfx, laugh(1.3, 130), F(272), 0.28); steps(268, 312, 6, 0.2)
for i, f in enumerate(range(317, 398, 3)): place(sfx, thunk(190 + 50 * (i % 3), 0.09), F(f), 0.5 if f < 364 else 0.85); place(sfx, crunch(), F(f + 1), 0.12 if f < 364 else 0.25)
place(sfx, crash(0.6), F(400), 0.6); place(sfx, slide(0.3, 300, 800), F(403), 0.2)
place(sfx, laugh(0.6, 330), F(443), 0.3); place(sfx, slide(1.0, 300, 900), F(464), 0.13); place(sfx, slide(0.45, 800, 260), F(518), 0.3)
place(sfx, laugh(0.9, 260), F(544), 0.42); place(sfx, laugh(0.8, 190), F(547), 0.35); place(sfx, laugh(0.7, 360), F(550), 0.25)
place(sfx, ting(), F(584), 0.28); place(sfx, car_pass(0.6), F(594), 0.55); place(sfx, car_pass(0.75), F(612), 1.1); place(sfx, horn(0.4), F(618), 0.4); place(sfx, slide(0.3, 400, 900), F(623), 0.25)
for f in range(640, 682, 7): place(sfx, tick(1), F(f), 0.14)
steps(642, 682, 7, 0.2); place(sfx, thunk(240, 0.18), F(690), 1.0); place(sfx, dink(1700, 0.2), F(690), 0.2); place(sfx, thunk(240, 0.18), F(697), 1.0); place(sfx, dink(1700, 0.2), F(697), 0.2); place(sfx, ting(), F(703), 0.6)
for i in range(4): place(sfx, slide(0.22, 300 + 90 * i, 520 + 90 * i), F(720 + i * 4), 0.25)
for i in range(8): place(sfx, pop(), F(743 + i * 2), 0.3)
for f in range(770, 822, 8): place(sfx, tick(1), F(f), 0.16)
steps(768, 822, 8, 0.18)
for i in range(18): place(sfx, pop(), F(824 + i * 2), 0.42)
for a, d in ((866, 0.5), (872, 0.6), (878, 0.9), (893, 0.6)): place(sfx, car_pass(d), F(a), 0.8)
place(sfx, horn(0.35), F(873), 0.32); place(sfx, bell(0.6), F(886), 0.12)
for i, f in enumerate(range(908, 968, 6)): place(sfx, dink(880 if i % 2 else 740, 0.22), F(f), 0.2)
place(sfx, train_run(2.0, 1.15), F(914), 0.85); place(sfx, horn(0.55, (311, 370, 466)), F(926), 0.38); place(sfx, ting(), F(953), 0.25)
place(sfx, ting(), F(977), 0.35)
for a, b in ((980, 1050), (1116, 1156), (1160, 1194)): steps(a, b, 7, 0.16)
for f in range(980, 1050, 14): place(sfx, tick(1), F(f), 0.12)
for i in range(8): place(sfx, dink(523 * 2 ** (PENTA[i] / 12 - 62 / 12), 0.5), F(1055 + i * 5), 0.16)
place(sfx, squeak(0.12, 700, 420), F(1122), 0.5); place(sfx, squeak(0.12, 700, 420), F(1128), 0.5)
place(sfx, train_run(1.0, 0.1), F(1158), 0.3); place(sfx, dink(988, 0.5), F(1176), 0.2); place(sfx, dink(784, 0.6), F(1182), 0.2)
place(sfx, pop(), F(1207), 0.6); place(sfx, cheer(0.9), F(1198), 0.25); place(sfx, taiko(), F(1210), 0.6); place(sfx, ting(), F(1210), 0.45)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.85 + sfx * (1 - 0.35 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)) * 0.38
print("voice/bed dB while speaking:", round(20 * np.log10(np.sqrt(np.mean(voice[ve > ve.max() * 0.2] ** 2)) / np.sqrt(np.mean(bed[ve > ve.max() * 0.2] ** 2))), 1))
mix = voice + bed; mix /= max(1.0, np.abs(mix).max() / 0.98)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
