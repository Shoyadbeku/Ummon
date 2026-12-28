"""Synthesized music bed + SFX for "Klaviatura chiziqlari". The voice is only scaled by one constant: no compression, EQ or cuts.
usage: python3 audio.py voice.wav mix.wav"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1268 / 30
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
def scrape(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    s = noise(d) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) * np.sin(np.pi * t / d)
    s = hp_fast(lp_fast(s, 5000), 1500)
    ring = np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 3) * 0.2
    return (s * 0.6 + ring).astype(np.float32)
def ting():
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 4), (3136, 6), (4186, 8)]) * 0.3).astype(np.float32)
def creak(d=0.6, f0=140):
    n = int(d * SR); t = np.arange(n) / SR
    rate = f0 * (1 + 0.35 * np.sin(2 * np.pi * 1.3 * t / d))
    ph = np.cumsum(rate) / SR; pulses = (np.mod(ph, 1) < 0.08).astype(np.float32)
    s = lp_fast(pulses * (0.6 + 0.4 * rng.random(n).astype(np.float32)), 2200) * np.sin(np.pi * t / d)
    return hp_fast(s, 200) * 2.5
def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)

F = lambda f: f / 30
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)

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
def heart():
    return np.concatenate([thunk(52, 0.22), np.zeros(int(0.06 * SR), np.float32), thunk(46, 0.3) * 0.7])
def fire(d):
    n = int(d * SR); s = lp_fast(noise(d), 500) * 0.8; c = np.zeros(n, np.float32)
    for k in range(int(d * 26)):
        i = int(rng.uniform(0, d - 0.03) * SR); g = noise(0.012) * np.exp(-np.arange(int(0.012 * SR)) / 120); c[i:i + len(g)] += g * rng.uniform(0.3, 1)
    t = np.arange(n) / SR; return ((s + hp_fast(c, 1200)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def chime():  # cabin "bing-bong"
    return np.concatenate([dink(880, 0.32), dink(660, 0.7)])
def clank():
    n = int(0.6 * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((523, 14), (1310, 11), (2170, 13), (3390, 18))) * 0.3 + np.pad(thunk(95, 0.3), (0, n - int(0.3 * SR)))).astype(np.float32)
def sizzle(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 4500) * np.exp(-t * 6) * 0.5).astype(np.float32)
def key(k=0, g=1.0):  # one keyboard click: down + up
    n = int(0.11 * SR); t = np.arange(n) / SR; s = hp_fast(noise(0.11), 1400) * np.exp(-t * 110) * 0.9 + np.sin(2 * np.pi * (240 + 35 * (k % 4)) * t) * np.exp(-t * 60) * 0.8
    m = int(0.055 * SR); s[m:] += hp_fast(noise(0.11), 2600)[: n - m] * np.exp(-t[: n - m] * 160) * 0.35; return (s * g).astype(np.float32)
def paper(d=0.22):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 7000), 2000) * np.sin(np.pi * t / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))).astype(np.float32)
def typing(a, b, gap, g):
    f = a; k = 0
    while f < b: place(sfx, key(int(rng.integers(0, 4))), F(f), g * rng.uniform(0.75, 1.1)); f += gap * rng.uniform(0.8, 1.2); k += 1

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 120
PROG = [(48, [60, 64, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67])]
# bouncy marimba; blueprint/"lekin" sections turn sneaky, the night scene is bare, the finale is brightest
QUIET = lambda fr: 555 <= fr < 584 or 1004 <= fr < 1055
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if QUIET(fr): continue
    sneaky = 462 <= fr < 555 or 775 <= fr < 932 or 1055 <= fr < 1113; root, ch = PROG[(b // 4) % 4]; hi = fr >= 1113
    place(music, pluck(midi(root - 12 + (0, 7, 0, 7)[b % 4]), 0.4, 0.4), t, 0.36)
    if not sneaky: place(music, drum("kick" if b % 2 == 0 else "snare"), t, 0.4 if b % 2 == 0 else 0.16)
    for k, st in ((0, 0), (0.5, 1), (0.75, 2)) if not sneaky else ((0.5, b % 3),): place(music, pluck(midi(ch[(b + st) % 3] + 12), 0.2, 0.35), t + k * beat, 0.13)
    if hi: place(music, pluck(midi(ch[(b * 2) % 3] + 24), 0.25, 0.3), t + 0.25 * beat, 0.09)
    if sneaky: place(music, tick(b), t + 0.5 * beat, 0.06)
pad(F(553), F(586), [midi(38), midi(45), midi(50)], 0.20, 500)
pad(F(1002), F(1058), [midi(36), midi(43), midi(51)], 0.20, 600)
for f in (1022, 1044): place(music, heart(), F(f), 0.3)
CUTS = [49, 85, 148, 201, 243, 274, 316, 347, 371, 407, 462, 502, 555, 584, 615, 669, 715, 775, 859, 900, 932, 1004, 1055, 1113, 1154, 1223]
for f in CUTS: place(sfx, whoosh(0.36), F(f) - 0.16, 0.38)
S = lambda sig, f, g: place(sfx, sig, F(f), g)
# hook: two huge finger slams, the hero is bounced off the key
S(whoosh(0.25), 0, 0.7)
for f in (7, 33): S(thunk(58, 0.5), f, 1.4); S(key(1), f, 1.2); S(rumble(0.5), f, 0.4)
S(slide(0.35, 300, 820), 8, 0.28); S(thunk(150, 0.2), 22, 0.6); S(slide(0.3, 340, 760), 34, 0.22)
# factory presses
for f in range(58, 371, 33):
    if f < 85 or 274 <= f: S(clank(), f, 0.5); S(thunk(70, 0.4), f, 0.9); S(sizzle(0.35), f + 4, 0.25)
S(slide(1.2, 950, 380), 85, 0.24); S(slide(0.45, 700, 190), 122, 0.26); S(thunk(75, 0.4), 137, 0.9)
for f, n in ((163, 784), (173, 988)): S(key(2), f, 0.8); S(dink(n, 0.5), f, 0.45)
for f in (217, 230): S(thunk(82, 0.35), f, 1.0); S(clank(), f, 0.55); S(ting(), f + 1, 0.3)
S(chime(), 246, 0.22); S(paper(0.3), 258, 0.3)
S(ting(), 322, 0.35); S(creak(0.3, 150), 334, 0.2)
S(laugh(0.7, 240), 347, 0.3); S(laugh(0.65, 320), 351, 0.22); S(laugh(0.6, 190), 354, 0.22)
for i, f in enumerate(range(364, 397, 3)): S(key(i), f, 0.55); S(pop(), f, 0.3)
S(crash(0.7), 378, 0.3)
for i, f in enumerate((416, 432, 446)): S(thunk(140, 0.2), f, 0.8); S(dink((523, 659, 784)[i], 0.35), f, 0.4)
S(wobble(1.1, 420, 760), 464, 0.2); S(ting(), 478, 0.35)
S(whoosh(0.35), 529, 0.6); S(paper(0.2), 524, 0.5); S(pop(), 542, 0.7)
S(creak(0.35, 130), 566, 0.55); S(thunk(46, 0.8), 577, 1.5); S(clank(), 577, 0.8); S(rumble(0.8), 577, 0.6); S(ting(), 579, 0.4)
for i, f in enumerate((587, 592, 597, 602)): S(pop(), f, 0.6); S(dink(600 + 90 * i, 0.25), f, 0.2)
typing(615, 713, 2.0, 0.5); S(fire(1.4), 638, 0.45)
for f in range(670, 713, 6): S(paper(0.2), f, 0.35)
for f, n in ((733, 784), (741, 988)): S(key(1), f, 0.7); S(dink(n, 0.6), f, 0.45)
S(whoosh(0.25), 774, 0.4)
for f, n in ((779, 784), (795, 988)): S(thunk(120, 0.25), f, 0.9); S(ting(), f + 1, 0.4)
for i, f in enumerate((822, 828, 834)): S(key(i), f, 0.7); S(dink(523 * 2 ** (i * 4 / 12), 0.3), f, 0.22)
S(thunk(110, 0.3), 866, 0.6); S(ting(), 876, 0.3)
S(slide(0.4, 330, 560), 902, 0.2); S(thunk(130, 0.2), 920, 0.6)
S(slide(0.35, 700, 330), 955, 0.2); S(pop(), 966, 0.6); typing(968, 1003, 3.2, 0.45); S(creak(0.25, 170), 979, 0.18)
S(key(0), 1019, 1.0); S(slide(0.4, 420, 130), 1020, 0.2); typing(1036, 1054, 3.0, 0.45)
S(thunk(120, 0.25), 1066, 0.8); S(scrape(0.3), 1074, 0.08)
for f, n in ((1090, 784), (1096, 988)): S(key(2), f, 0.8); S(ting(), f, 0.35); S(dink(n, 0.5), f, 0.3)
for k, f in enumerate(range(1114, 1138, 4)): S(tick(k), f, 0.45)
S(bell(0.45), 1138, 0.4); S(ting(), 1138, 0.6); S(cheer(0.5), 1139, 0.15)
typing(1154, 1252, 2.0, 0.42)
for f in range(1230, 1262, 6): S(paper(0.2), f, 0.35)
S(ting(), 1246, 0.45); S(cheer(0.7), 1246, 0.2); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.7), DUR - 0.75, 0.3)
voice = load_voice(); ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.55 + np.tanh(sfx * 0.55) * (0.45 + 0.55 * duck) * 0.42
fade = int(0.08 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed; g = 0.86 / np.abs(mix).max(); mix *= g   # one constant gain for everything
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print("gain", round(20 * np.log10(g), 2), "dB; voice over bed", round(db(voice) - db(bed), 1), "dB")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
np.save(sys.argv[2] + ".bed.npy", bed * g)
