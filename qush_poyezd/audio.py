"""Synthesized music bed + SFX for "Qush va poyezd", mixed under the untouched voice track."""
import numpy as np, subprocess, sys, wave
# usage: python3 audio.py <voice.wav> <mix_out.wav>

SR = 48000
DUR = 1357 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 126
def chirp(f0=2600, n=3):
    out = []
    for k in range(n):
        m = int(0.07 * SR); t = np.arange(m) / SR; f = f0 + 900 * np.sin(np.pi * t / 0.07) + 120 * k; out += [np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.07) * 0.5, np.zeros(int(0.035 * SR))]
    return np.concatenate(out).astype(np.float32)
def train(d, f0=95, rate=9.0):  # rushing air + wheel clatter
    n = int(d * SR); t = np.arange(n) / SR; s = lp_fast(noise(d), 700) * 1.6 + hp_fast(lp_fast(noise(d), 3200), 900) * 0.35; s *= 0.8 + 0.2 * np.sin(2 * np.pi * rate * t); s += 0.18 * np.sin(2 * np.pi * f0 * t) + 0.1 * np.sin(2 * np.pi * f0 * 2.01 * t)
    return (s * np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.18)).astype(np.float32)
def horn(d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * t)) for f in (370, 466, 554)) / 3 * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.15)).astype(np.float32)
def boom(d=2.4):
    n = int(d * SR); t = np.arange(n) / SR; f = 34 + 85 * np.exp(-t * 9); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * 1.5 + lp_fast(noise(d), 1400) * np.exp(-t * 6) * 1.5 + lp_fast(noise(d), 260) * np.exp(-t * 1.6) * 1.8).astype(np.float32)
def bubbles(d=1.2):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 14)):
        m = int(0.05 * SR); t = np.arange(m) / SR; i = int(rng.uniform(0, d - 0.06) * SR); s[i:i + m] += (np.sin(2 * np.pi * np.cumsum(500 + rng.uniform(0, 500) + 9000 * t) / SR) * np.sin(np.pi * t / 0.05) * 0.4).astype(np.float32)
    return s
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])][(b // 4) % 4]
    if 585 <= fr < 728 or 860 <= fr < 940: continue  # tension / silence under water
    soft = 802 <= fr < 860 or 1090 <= fr < 1193; g = 0.45 if soft else 1
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.45), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.18) * g)
    for k in (0, 0.5): place(music, pluck(midi(prog[1][(b * 2 + int(k * 2)) % 3] + 12), 0.2, 0.55), t + k * beat, 0.13)
    if fr >= 976 and b % 4 == 0 and not soft: place(music, brass([midi(m) for m in prog[1]], 1.5), t, 0.16)
pad(585 / 30, 658 / 30, [midi(33), midi(40), midi(45), midi(48)], 0.10, 500); pad(860 / 30, 940 / 30, [midi(57), midi(64), midi(69), midi(72)], 0.05, 1400)
CUTS = [59, 98, 132, 183, 241, 292, 334, 401, 446, 481, 531, 585, 626, 728, 760, 802, 860, 936, 976, 1090, 1149, 1193, 1266, 1327]
for f in CUTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
# hook: the train roars past the bird
place(sfx, train(3.2), 0, 0.55); place(sfx, horn(0.55), F(1), 0.28); place(sfx, chirp(3000, 4), F(3), 0.3); place(sfx, whoosh(0.9), F(12), 1.0)
place(sfx, ting(), F(76), 0.35); place(sfx, creak(0.3, 130), F(104), 0.2)
place(sfx, whoosh(0.8), F(132), 1.0); place(sfx, slide(0.6, 500, 900), F(134), 0.12); place(sfx, thunk(70, 0.45), F(169), 1.3); place(sfx, slide(0.25, 200, 150), F(170), 0.5)
place(sfx, chirp(), F(188), 0.4); place(sfx, chirp(2900, 4), F(214), 0.4); place(sfx, ting(), F(246), 0.35); place(sfx, dink(1200), F(262), 0.15)
place(sfx, laugh(1.4, 240), F(294), 0.42); place(sfx, laugh(1.3, 330), F(299), 0.3); place(sfx, laugh(1.1, 200), F(337), 0.35); place(sfx, slide(0.7, 420, 190), F(350), 0.25)
place(sfx, train(1.1), F(370), 0.45); place(sfx, train(1.5, 120, 12), F(401), 0.22); place(sfx, slide(0.7, 200, 900), F(402), 0.22); place(sfx, train(1.2), F(446), 0.45); place(sfx, horn(0.4), F(448), 0.18)
place(sfx, chirp(3100, 2), F(484), 0.4); place(sfx, pop(), F(499), 0.7); place(sfx, slide(0.6, 900, 300), F(503), 0.2); place(sfx, chirp(3000, 2), F(546), 0.25); place(sfx, laugh(0.8, 330), F(560), 0.25)
place(sfx, sting(), F(585), 0.55); place(sfx, train(2.0, 70, 14), F(626), 0.4); place(sfx, slide(1.7, 90, 420), F(628), 0.35)
place(sfx, boom(), F(680), 1.5); place(sfx, crash(1.2), F(681), 0.5); place(sfx, rumble(2.4), F(684), 0.7)
for i in range(16): place(sfx, tick(i), F(729 + i * 4.4), 0.2); place(sfx, thunk(170 + (i * 47) % 90, 0.12), F(730 + i * 4.4), 0.35)
place(sfx, rumble(2.0), F(728), 0.5); place(sfx, snap(), F(769), 0.35)
for a in (782, 787): place(sfx, dink(2300, 0.4), F(a), 0.35); place(sfx, snap(), F(a), 0.4)
place(sfx, leaves(1.9), F(802), 0.12); place(sfx, chirp(2700, 3), F(812), 0.35); place(sfx, chirp(2900, 3), F(836), 0.3)
place(sfx, whoosh(0.8), F(864), 0.7); place(sfx, splash(0.35), F(888), 0.14); place(sfx, bubbles(1.3), F(897), 0.22); place(sfx, dink(880, 0.4), F(913), 0.25)
place(sfx, ting(), F(938), 0.55); place(sfx, chirp(3000, 3), F(948), 0.3)
for i, f in enumerate(range(980, 1036, 7)): place(sfx, dink(700 + 90 * (i % 3), 0.18), F(f), 0.3); place(sfx, thunk(180, 0.12), F(f), 0.45); place(sfx, hp_fast(noise(0.15), 3000) * np.linspace(1, 0, int(0.15 * SR)), F(f + 2), 0.07)
place(sfx, slide(0.8, 220, 1100), F(1036), 0.4); place(sfx, whoosh(1.0), F(1037), 0.9); place(sfx, ting(), F(1064), 0.5); place(sfx, cheer(0.9), F(1060), 0.28)
place(sfx, train(2.0, 85, 6) * 0.4, F(1096), 0.22); place(sfx, slide(0.3, 300, 520), F(1119), 0.22); place(sfx, slide(0.35, 500, 200), F(1137), 0.2); place(sfx, pop(), F(1146), 0.6)
place(sfx, chirp(2700, 3), F(1156), 0.22); place(sfx, chirp(3000, 2), F(1178), 0.2); place(sfx, dink(1500, 0.4), F(1166), 0.1)
place(sfx, train(2.4, 130, 12), F(1193), 0.4); place(sfx, whoosh(0.9), F(1218), 0.9); place(sfx, chirp(3000, 3), F(1228), 0.3)
for i in range(7): place(sfx, tick(i), F(1268 + i * 4), 0.15)
place(sfx, slide(0.9, 1200, 320), F(1298), 0.22)
for i in range(5): place(sfx, pop(), F(1300 + i * 5), 0.5)
place(sfx, ting(), F(1325), 0.45); place(sfx, cheer(1.0), F(1327), 0.4); place(sfx, chirp(3000, 3), F(1340), 0.3); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.9), DUR - 0.95, 0.35)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.6 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = np.tanh((music * duck * 1.1 + sfx * 0.5 * (0.45 + 0.55 * duck)) * 0.95)
mix = voice * 0.85 + bed * 0.4; mix /= max(1, np.abs(mix).max() / 0.98)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
