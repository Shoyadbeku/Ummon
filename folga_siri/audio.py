"""Synthesized music bed + SFX for "Folga siri", mixed under the untouched voice-over."""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 969 / 30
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
def crinkle(d=0.6, k=90):  # foil rustle
    n = int(d * SR); s = np.zeros(n, np.float32); t = np.arange(n) / SR
    for _ in range(int(k * d)):
        i = rng.integers(0, max(1, n - 900)); m = int(rng.integers(150, 900)); s[i:i + m] += rng.standard_normal(m).astype(np.float32) * np.exp(-np.arange(m) / (m / 4)) * rng.uniform(0.2, 1)
    return (hp_fast(lp_fast(s, 9000), 2200) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)).astype(np.float32)
def click():
    n = int(0.09 * SR); t = np.arange(n) / SR; return (hp_fast(noise(0.09), 1500)[:n] * np.exp(-t * 130) + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60) * 0.7).astype(np.float32)
def metal():
    n = int(0.7 * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(1240, 9), (2210, 12), (3390, 15)]) * 0.35).astype(np.float32) + np.pad(click(), (0, n - int(0.09 * SR)))
def meow(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR; f = 620 + 330 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * t / d) ** 0.7 * 0.3).astype(np.float32)
def roar(d):  # roll rumbling over the floor
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(noise(d), 420) * 2.2 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
PROG = [(45, [60, 64, 69]), (50, [62, 65, 69]), (43, [59, 62, 67]), (48, [60, 64, 67])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; root, ch = PROG[(b // 4) % 4]
    if 548 <= fr < 560: continue                      # a breath before the roll bursts out
    sneaky = 373 <= fr < 556 or 628 <= fr < 736; happy = fr >= 828; tr = 3 if happy else 0
    place(music, pluck(midi(root + tr + (0 if b % 2 == 0 else 7)), 0.4, 0.35), t, 0.34)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.45 if sneaky else 1))
    for q in (0.0, 0.5) if sneaky else (0.25, 0.5, 0.75): place(music, pluck(midi(ch[(b + int(q * 4)) % 3] + 12 + tr), 0.18, 0.55), t + q * beat, 0.11)
    if happy and b % 4 == 0: place(music, brass([midi(c + tr) for c in ch], 0.5), t, 0.16)
SHOTS = [27, 76, 118, 152, 205, 263, 331, 373, 414, 456, 508, 580, 628, 694, 755, 803, 847, 924]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
# hook: the roll flies at the viewer
place(sfx, whoosh(0.9), 0, 1.0); place(sfx, crinkle(0.9, 130), 0, 0.5); place(sfx, crash(0.5), 0, 0.3); place(sfx, meow(0.35), F(10), 0.18)
place(sfx, slide(0.6, 350, 800), F(28), 0.2); place(sfx, thunk(85, 0.35), F(62), 1.0); place(sfx, pop(), F(62), 0.4)
for f in range(78, 116, 4): place(sfx, tick(f // 4), F(f), 0.14)
place(sfx, ting(), F(98), 0.35)
for f in (124, 130): place(sfx, pop(), F(f), 0.5)
for k in range(4): place(sfx, dink(900 + 120 * (k % 2), 0.2), F(124 + k * 7), 0.14)
place(sfx, creak(0.3, 160), F(160), 0.4); place(sfx, click(), F(172), 1.0); place(sfx, dink(1100, 0.3), F(172), 0.2); place(sfx, creak(0.25, 190), F(187), 0.35); place(sfx, click(), F(195), 1.0)
for f in (221, 226): place(sfx, metal(), F(f), 0.7); place(sfx, thunk(95, 0.3), F(f), 0.7)
place(sfx, click(), F(236), 0.9); place(sfx, ting(), F(239), 0.4)
place(sfx, cheer(1.0), F(264), 0.14); place(sfx, slide(0.75, 300, 900), F(296), 0.22)
for k in range(10): place(sfx, pop(), F(298 + k * 2.2), 0.3)
place(sfx, slide(0.4, 420, 190), F(320), 0.22)
for f in (334, 343, 352, 361, 370): place(sfx, thunk(210, 0.12), F(f), 0.35); place(sfx, dink(1500, 0.2), F(f), 0.1)
place(sfx, wobble(1.1, 420, 640), F(376), 0.16); place(sfx, pop(), F(396), 0.3)
place(sfx, squeak(0.3, 500, 700), F(416), 0.12); place(sfx, pop(), F(438), 0.5); place(sfx, pop(), F(443), 0.35)
for k in range(4): place(sfx, crinkle(0.28, 110), F(457 + k * 15), 0.42); place(sfx, creak(0.25, 130 + 15 * k), F(460 + k * 15), 0.3)
for k in range(12): place(sfx, thunk(120 + 30 * (k % 3), 0.14), F(510 + k * 3.7), 0.22 + 0.03 * k)
place(sfx, slide(1.2, 200, 700), F(518), 0.14)
place(sfx, snap(), F(556), 0.8); place(sfx, crash(0.9), F(556), 0.5); place(sfx, crinkle(0.9, 150), F(556), 0.6); place(sfx, slide(0.6, 350, 1300), F(557), 0.2)
place(sfx, thunk(65, 0.5), F(590), 1.3); place(sfx, roar(1.25), F(590), 0.5); place(sfx, crinkle(1.2, 90), F(590), 0.35); place(sfx, meow(), F(600), 0.22); steps(584, 626, 4, 0.25)
for f in (634, 678): place(sfx, ting(), F(f), 0.3)
place(sfx, whoosh(0.6), F(656), 0.6)
place(sfx, slide(0.7, 260, 420), F(700), 0.12); place(sfx, creak(0.35, 170), F(722), 0.35); place(sfx, click(), F(735), 1.1); place(sfx, thunk(130, 0.2), F(736), 0.6); place(sfx, ting(), F(739), 0.35)
place(sfx, creak(0.6, 150), F(762), 0.3); place(sfx, click(), F(784), 1.1); place(sfx, dink(1320, 0.5), F(785), 0.25)
for k in range(8): place(sfx, thunk(170 + 40 * (k % 2), 0.13), F(804 + k * 3), 0.35)
place(sfx, metal(), F(828), 0.9); place(sfx, thunk(80, 0.4), F(828), 1.0); place(sfx, ting(), F(831), 0.4)
for f in (850, 888, 907): place(sfx, crinkle(0.7, 60), F(f), 0.3)
for k, m in enumerate((72, 76, 79)): place(sfx, dink(midi(m), 0.5), F(892 + k * 5), 0.14)
place(sfx, crinkle(0.35, 160), F(930), 0.6); place(sfx, snap(), F(935), 0.45); place(sfx, ting(), F(938), 0.5); place(sfx, meow(0.35), F(946), 0.16)
place(sfx, brass([midi(c) for c in (51, 63, 67, 70)], 0.75), DUR - 0.85, 0.3)
# voice: full length, constant gain only (no compression, no limiting); music and effects duck under it
voice = load_voice(); ve = np.abs(voice); k = int(0.08 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = np.clip(ve / (ve.max() * 0.25), 0, 1)
bed = music * 0.55 * (1 - 0.55 * duck) + sfx * 0.42 * (1 - 0.35 * duck)
bed = np.tanh(bed * 1.1) / 1.1
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
G = 0.9; mix = voice * G + bed * G; room = 0.945                 # bed gives way where voice + bed would exceed the ceiling
over = np.clip((np.abs(mix) - room) / np.maximum(np.abs(bed * G), 1e-6), 0, 1); w_ = int(0.004 * SR); over = np.lib.stride_tricks.sliding_window_view(np.pad(over, (w_, w_)), 2 * w_ + 1)[:, ::16].max(1)[:N]
mix = voice * G + bed * G * (1 - over)
sp = voice[:N] != 0; rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); act = duck > 0.6
print("voice/bed dB while speaking:", round(rms(voice[act]), 1), round(rms(bed[act]), 1), "peak", round(float(np.abs(mix).max()), 3))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
