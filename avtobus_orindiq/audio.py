"""Synthesized music bed + SFX for the bus-seat short. usage: python3 audio.py voice.wav mix.wav
The voice is only scaled by one constant gain (no compression, no limiting); the bed ducks under it."""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1196 / 30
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
def horn(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; x = sum((np.mod(f * t, 1) < 0.4).astype(np.float32) for f in (311, 392)); return lp_fast((x - x.mean()) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05) * 0.4, 2200)
def brake(d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; f = 1900 - 700 * t / d + 60 * np.sin(2 * np.pi * 31 * t); return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + hp_fast(noise(d), 2500) * 0.35) * np.sin(np.pi * np.minimum(1, t / d * 1.15 + 0.05)).clip(0) * 0.5).astype(np.float32)
def hiss(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 3000) * np.exp(-t * 7) * 0.6).astype(np.float32)
def engine(d):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast((np.mod(np.cumsum(62 + 5 * np.sin(2 * np.pi * 0.7 * t)) / SR, 1) - 0.5).astype(np.float32) + noise(d) * 0.3, 260) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def buzzer(d=0.3):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(np.sign(np.sin(2 * np.pi * 130 * t)).astype(np.float32), 1500) * np.minimum(1, (d - t) / 0.05) * 0.5).astype(np.float32)
def twinkle(f):
    for i, m in enumerate((84, 88, 91, 96)): place(sfx, dink(midi(m), 0.35), F(f + i * 2.2), 0.13)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(41, [60, 65, 69]), (46, [62, 65, 70]), (43, [58, 62, 67]), (48, [60, 64, 70])][(b // 4) % 4]
    if 590 <= fr < 676: continue  # the trick: only a tense pad
    sneaky = 151 <= fr < 214 or 1044 <= fr < 1090; sad = 765 <= fr < 933; tr = -3 if sad else 0
    for k, n, g in ((0, 0, 1), (0.5, 12, 0.6), (0.75, 7, 0.7)): place(music, pluck(midi(prog[0] + tr + n), 0.28, 0.45), t + k * beat, 0.32 * g)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.45 if sneaky else 1))
    for k in (0.25, 0.5, 0.75):
        place(music, hp_fast(noise(0.03), 6000) * np.linspace(1, 0, int(0.03 * SR)), t + k * beat, 0.05)
        if not sneaky or k == 0.5: place(music, pluck(midi(prog[1][(b * 2 + int(k * 4)) % 3] + 12 + tr), 0.15, 0.6), t + k * beat, 0.12)
pad(F(588), F(676), [midi(38), midi(45), midi(51)], 0.11, 600)
for i, f in enumerate(range(592, 672, 10)): place(sfx, tick(i), F(f), 0.14)
SHOTS = [59, 92, 151, 187, 214, 276, 307, 369, 429, 477, 520, 588, 632, 714, 765, 836, 872, 933, 1000, 1044, 1096, 1154]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, engine(2.0), 0, 0.5); place(sfx, brake(0.75), F(2), 0.5); place(sfx, horn(0.28), F(1), 0.4); place(sfx, hiss(0.6), F(22), 0.7); place(sfx, creak(0.4, 110), F(24), 0.35); place(sfx, thunk(70, 0.4), F(21), 0.9)
place(sfx, rumble(0.9), F(52), 0.6); place(sfx, dink(880, 0.4), F(63), 0.2); place(sfx, dink(660, 0.5), F(67), 0.2); place(sfx, hiss(0.4), F(65), 0.45)
for f in (100, 118, 137):
    for i in range(6): place(sfx, pop(), F(f + i * 0.9), 0.28)
for i in range(4): place(sfx, whoosh(0.35), F(154 + i * 6), 0.6); place(sfx, thunk(150, 0.2), F(166 + i * 6), 0.4)
place(sfx, ting(), F(175), 0.35); place(sfx, wobble(0.9, 380, 760), F(187), 0.28)
place(sfx, rumble(2.0), F(214), 0.6)
for i in range(8): place(sfx, pop(), F(222 + i * 6.2), 0.4)
place(sfx, cheer(0.9), F(240), 0.2)
place(sfx, laugh(1.0, 270), F(277), 0.3); place(sfx, laugh(0.8, 200), F(284), 0.25); place(sfx, laugh(1.1, 300), F(345), 0.32); place(sfx, laugh(0.7, 220), F(352), 0.25)
place(sfx, wobble(1.1, 600, 350), F(392), 0.2); place(sfx, slide(0.4, 420, 260), F(371), 0.25)
for f in (442, 452, 463): place(sfx, buzzer(), F(f), 0.4); place(sfx, thunk(140, 0.2), F(f), 0.5)
place(sfx, slide(0.4, 300, 420), F(482), 0.16)
for f in (520, 526, 532): place(sfx, whoosh(0.5), F(f - 3), 0.8); place(sfx, thunk(90, 0.3), F(f + 8), 0.55)
place(sfx, pop(), F(541), 0.7); place(sfx, dink(1300, 0.4), F(544), 0.2); place(sfx, dink(1560, 0.4), F(550), 0.16); place(sfx, laugh(0.6, 290), F(573), 0.3)
place(sfx, scrape(0.9), F(652), 0.22); place(sfx, sting(), F(674), 0.24)
for i in range(9): place(sfx, tick(i), F(684 + i * 3.4), 0.13)
for i in range(3): place(sfx, squeak(0.14, 900, 1300), F(717 + i * 8), 0.16)
twinkle(724); place(sfx, slide(0.25, 700, 300), F(757), 0.25)
place(sfx, splash(0.6), F(782), 0.9); place(sfx, thunk(120, 0.2), F(782), 0.6); place(sfx, hiss(0.3), F(796), 0.5); place(sfx, scrape(0.32), F(808), 0.9); place(sfx, bell(0.35), F(823), 0.55)
place(sfx, brass([midi(53), midi(56), midi(59)], 0.7), F(838), 0.35)
for i in range(6): place(sfx, whoosh(0.3), F(872 + i * 10), 0.5); place(sfx, crash(0.4), F(885 + i * 10), 0.3)
place(sfx, slide(0.7, 420, 180), F(912), 0.2)
for i in range(16): place(sfx, dink(523 * 2 ** ((i * 2 % 12) / 12), 0.2), F(934 + i * 1.6), 0.1)
place(sfx, slide(0.45, 300, 1100), F(964), 0.25); place(sfx, snap(), F(978), 0.6); twinkle(980)
for i in range(7): place(sfx, pop(), F(1000 + i * 6.3), 0.45); place(sfx, squeak(0.1, 420, 300), F(1000 + i * 6.3), 0.12)
for i in range(14): place(sfx, tick(i), F(1001 + i * 3), 0.14)
for i in range(7): place(sfx, squeak(0.1, 1300 + 90 * i, 1700), F(1046 + i * 3), 0.09); place(sfx, pop(), F(1068 + i * 1.7), 0.45)
twinkle(1098); twinkle(1130); steps(1097, 1122, 5, 0.25); place(sfx, thunk(110, 0.25), F(1124), 0.6); place(sfx, cheer(1.1), F(1130), 0.16)
twinkle(1155); place(sfx, thunk(75, 0.45), F(1168), 1.2); place(sfx, splash(0.9), F(1168), 0.4); place(sfx, ting(), F(1180), 0.4); place(sfx, brass([midi(53), midi(60), midi(65), midi(69)], 0.5), F(1180), 0.3)
voice = load_voice(); GAIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.93
ve = np.abs(voice); k = int(0.05 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = (music * duck * 1.25 + sfx * 0.55 * (0.55 + 0.45 * duck)) * float(np.abs(voice).max()) / 0.85
bed = np.tanh(bed) * 0.48
# where voice + bed would pass full scale, only the bed is turned down (smoothly); the voice is never touched
w = int(0.012 * SR); room = np.clip((np.abs(voice).max() * 1.0 - np.abs(voice)) / np.maximum(np.abs(bed), 1e-6), 0, 1)
from numpy.lib.stride_tricks import sliding_window_view as sw
mn = sw(np.pad(room, (w, w), mode="edge"), 2 * w + 1).min(1); kn = np.hanning(2 * w + 1); bed = bed * np.convolve(np.pad(mn, (w, w), mode="edge"), kn / kn.sum(), "valid"); fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x[ve > ve.max() * 0.15] ** 2)))
print("speech vs bed dB:", r(voice) - r(bed), "peak", np.abs((voice + bed) * GAIN).max())
pcm = (np.clip((voice + bed) * GAIN, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
