"""Synthesized music bed + SFX for "Ko'zgu richagi".  python3 audio.py ovoz.wav mix.wav"""
import numpy as np, subprocess, wave, sys

SR = 48000
DUR = 1352 / 30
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

def engine(d, f0, f1, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / d); ph = np.cumsum(f) / SR
    s = (np.mod(ph, 1) - 0.5) + 0.6 * (np.mod(ph * 0.5, 1) - 0.5) + 0.15 * noise(d)[:n]
    return (lp_fast(s.astype(np.float32), 900) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.12) * g).astype(np.float32)
def skid(d, f0=1500):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 - 0.25 * t / d) + 40 * np.sin(2 * np.pi * 23 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return ((0.5 * np.sin(ph) + 0.3 * np.sin(1.51 * ph) + 0.35 * hp_fast(noise(d), 1800)[:n]) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.12) * 0.5).astype(np.float32)
def honk(d=0.35, f=390):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast((np.sign(np.sin(2*np.pi*f*t)) + np.sign(np.sin(2*np.pi*f*1.26*t))).astype(np.float32), 2200) * np.minimum(1, t/0.01) * np.minimum(1, (d-t)/0.04) * 0.3).astype(np.float32)
def riser(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1/f0) ** (t/d); return ((np.sin(2*np.pi*np.cumsum(f)/SR) * 0.4 + 0.4 * hp_fast(noise(d), 1500)[:n] * (t/d)) * (t/d) ** 1.2 * np.minimum(1, (d-t)/0.03)).astype(np.float32)

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 118
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; night = 710 <= fr < 1030
    prog = ([(45, [57, 60, 64]), (41, [57, 60, 65]), (43, [58, 62, 65]), (40, [56, 59, 64])] if night else [(48, [60, 64, 67]), (45, [60, 64, 69]), (41, [60, 65, 69]), (43, [59, 62, 67])])[(b // 4) % 4]
    if 930 <= fr < 985: continue
    soft = 284 <= fr < 326 or 622 <= fr < 710; bright = fr >= 1159
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34)
    if not (710 <= fr < 806): place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.5 if soft or night else 1))
    for k in (0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (24 if bright else 12)), 0.16, 0.6), t + k * beat, 0.12)
def click(): return np.concatenate([tick(0) * 0.8, np.zeros(900, np.float32), thunk(320, 0.08)]).astype(np.float32)
def crickets(d):
    n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2*np.pi*4300*t) * (np.sin(2*np.pi*28*t) > 0) * (np.mod(t, 0.9) < 0.4) * np.minimum(1, t/0.3) * np.minimum(1, (d-t)/0.3) * 0.2).astype(np.float32)
def glass(d=1.0):
    n = int(d * SR); s = hp_fast(noise(d), 3000)[:n] * np.exp(-np.arange(n) / SR * 9) * 0.8
    for k in range(26):
        i = int(rng.uniform(0, 0.55) ** 1.5 * SR); m = int(0.25 * SR); tt = np.arange(m) / SR; g = np.sin(2*np.pi*rng.uniform(2200, 6500)*tt) * np.exp(-tt * 22) * 0.35; s[i:i+m] += g[:max(0, n-i)]
    return s.astype(np.float32)
SH = [75, 130, 188, 248, 284, 326, 376, 430, 490, 519, 553, 622, 676, 710, 755, 806, 842, 878, 930, 974, 1015, 1046, 1127, 1159, 1204, 1246, 1301]
for f in SH: place(sfx, whoosh(0.42), F(f) - 0.17, 0.42)
place(sfx, whoosh(0.35), F(4), 0.9); place(sfx, glass(1.3), F(13), 1.3); place(sfx, thunk(80, 0.4), F(12.5), 1.2)
for i, f in enumerate((31, 36, 40, 45, 51)): place(sfx, dink(2600 + 300 * (i % 3), 0.2), F(f), 0.12)
place(sfx, squeak(0.25, 500, 800), F(78), 0.4); place(sfx, pop(), F(86), 0.9); place(sfx, whoosh(0.6), F(87), 0.8); place(sfx, thunk(110, 0.3), F(112), 1.2); place(sfx, ting(), F(112), 0.45)
place(sfx, hp_fast(engine(0.95, 420, 520), 500), F(137), 0.55); place(sfx, scrape(0.95), F(137), 0.5); place(sfx, slide(0.5, 900, 350), F(168), 0.25); place(sfx, thunk(130, 0.35), F(183), 0.9); place(sfx, ting(), F(170), 0.35)
place(sfx, slide(0.75, 250, 800), F(197), 0.25); place(sfx, click(), F(220), 1.2); place(sfx, ting(), F(221), 0.4); place(sfx, click(), F(234), 0.8); place(sfx, click(), F(245), 0.8)
place(sfx, thunk(65, 0.5), F(257), 1.8); place(sfx, snap(), F(257), 0.5)
for k in range(3): place(sfx, pop(), F(286 + k * 3), 0.6)
place(sfx, slide(0.4, 320, 620), F(300), 0.25); place(sfx, click(), F(292), 0.5); place(sfx, click(), F(307), 0.5)
place(sfx, engine(1.7, 85, 110), F(326), 0.35); place(sfx, honk(0.16, 520), F(352), 0.22); place(sfx, honk(0.16, 520), F(358), 0.22); place(sfx, ting(), F(394), 0.4)
for i in range(14): place(sfx, tick(i), F(431 + i * 2.8), 0.4); place(sfx, creak(0.12, 170), F(431 + i * 2.8), 0.16)
place(sfx, crash(0.6), F(471), 0.7); place(sfx, wobble(0.6, 800, 400), F(473), 0.2)
place(sfx, laugh(1.1, 300), F(519), 0.42); place(sfx, laugh(1.1, 200), F(523), 0.42); place(sfx, laugh(0.9, 250), F(528), 0.38)
for i, f in enumerate((556, 566, 571, 583, 590, 598, 607)): place(sfx, honk(0.18 + 0.05 * (i % 3), [390, 470, 330, 520][i % 4]), F(f), 0.24 - 0.018 * i)
place(sfx, engine(2.2, 70, 90), F(553), 0.3); place(sfx, slide(0.35, 300, 480), F(640), 0.18); place(sfx, slide(0.35, 480, 300), F(657), 0.18); place(sfx, creak(0.5, 120), F(678), 0.2); place(sfx, pop(), F(695), 0.6); place(sfx, whoosh(0.3), F(696), 0.6)
place(sfx, crickets(3.1), F(710), 0.3); place(sfx, engine(3.0, 75, 85), F(712), 0.32); place(sfx, engine(2.0, 55, 120), F(757), 0.6); place(sfx, honk(0.4, 260), F(787), 0.25)
place(sfx, click(), F(811), 1.0); place(sfx, click(), F(819), 1.0); place(sfx, sting() * 0.8, F(819), 0.4); place(sfx, engine(1.2, 110, 130), F(806), 0.5)
place(sfx, riser(1.2, 500, 2600), F(842), 0.35); place(sfx, wobble(1.6, 1900, 2300), F(879), 0.08); place(sfx, riser(1.7, 200, 900), F(879), 0.35)
for i in range(9): place(sfx, thunk(58, 0.2), F(880 + i * 5.6), 0.8)
place(sfx, skid(0.55), F(929), 0.8); place(sfx, crash(1.1), F(946), 1.0); place(sfx, thunk(55, 0.5), F(946), 1.5); place(sfx, leaves(0.9), F(948), 0.5); place(sfx, wobble(0.7, 900, 600), F(954), 0.12)
place(sfx, dink(880, 0.6), F(976), 0.2); place(sfx, dink(1108, 0.6), F(989), 0.2); place(sfx, dink(1318, 0.6), F(1001), 0.2)
place(sfx, click(), F(1030), 1.9); place(sfx, ting(), F(1031), 0.45); place(sfx, slide(0.4, 1500, 350), F(1031), 0.2)
place(sfx, riser(0.3, 400, 1200), F(1046), 0.4); place(sfx, dink(1500, 0.3), F(1054), 0.2); place(sfx, slide(0.6, 350, 1100), F(1058), 0.28); place(sfx, ting(), F(1078), 0.45); place(sfx, dink(1760, 0.4), F(1092), 0.18)
place(sfx, slide(0.45, 1600, 400), F(1129), 0.25); place(sfx, ting(), F(1142), 0.35); place(sfx, engine(4.6, 65, 70), F(1160), 0.22); place(sfx, honk(0.14, 520), F(1222), 0.18); place(sfx, honk(0.14, 520), F(1228), 0.18)
place(sfx, click(), F(1307), 1.0); place(sfx, cheer(1.5), F(1303), 0.4); place(sfx, ting(), F(1330), 0.4); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.7), DUR - 0.75, 0.32)
for i in range(16): place(sfx, hp_fast(noise(0.04), 1200) * 0.5, F(1303 + i * 2.7) , 0.3)
# the voice itself is only multiplied by one constant gain; everything else ducks under it
voice = load_voice(); X = np.abs(voice); k = int(0.05 * SR); ve = np.convolve(X, np.ones(k) / k, "same"); act = np.clip(ve / max(ve.max() * 0.22, 1e-6), 0, 1); act = np.convolve(act, np.ones(k * 2) / (k * 2), "same")
G0 = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
bed = (music * 1.05 * (1 - 0.62 * act) + sfx * 0.5 * (1 - 0.42 * act)) * float(sys.argv[4] if len(sys.argv) > 4 else 1.0); lim = 0.5; bed = np.tanh(bed / lim) * lim
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
room = np.maximum(0.0, 0.93 - np.abs(voice * G0)); bed = np.clip(bed, -room, room)
mix = voice * G0 + bed; rms = lambda a: 20 * np.log10(np.sqrt(np.mean(a[act > 0.6] ** 2)) + 1e-9)
print(f"voice peak {X.max()*G0:.3f}  mix peak {np.abs(mix).max():.3f}  voice-over-bed {rms(voice*G0)-rms(bed):.1f} dB")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
