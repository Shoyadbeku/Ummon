"""Synthesized music bed + SFX, mixed under the untouched voice-over.
usage: python3 audio.py <voice.wav> <mix.wav>"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1142 / 30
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
def boing(d=0.6, f0=180):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.9 * t / d) * (1 + 0.28 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 4)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.8).astype(np.float32)
def glass(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR; s = hp_fast(noise(d), 3500) * np.exp(-t * 14) * 0.8
    for k in range(16):
        i = int(rng.uniform(0, 0.4) * SR); f = rng.uniform(2200, 6500); m = n - i; s[i:] += (np.sin(2 * np.pi * f * t[:m]) * np.exp(-t[:m] * rng.uniform(12, 30)) * 0.25)
    return s.astype(np.float32)
def engine(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d; ph = np.cumsum(f) / SR
    return (lp_fast((np.mod(ph, 1) - 0.5 + 0.5 * (np.mod(ph / 2, 1) - 0.5)).astype(np.float32), 420) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15)).astype(np.float32)
def skid(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR; f = 1150 - 250 * t / d + 35 * np.sin(2 * np.pi * 23 * t); return ((np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.51) / SR)) * np.sin(np.pi * t / d) ** 0.5 * 0.3 + hp_fast(noise(d), 1500) * 0.12 * np.sin(np.pi * t / d)).astype(np.float32)
def horn(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (311, 392)).astype(np.float32), 1800) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06) * 0.3).astype(np.float32)
def shimmer(d, up=True):
    n = int(d * SR); s = np.zeros(n + SR, np.float32); K = int(d * 14)
    for k in range(K): g = dink(midi([72, 76, 79, 83, 84, 88, 91, 95][k % 8] + (12 * k // K if up else 0)), 0.5); i = int(k / K * n); s[i:i + len(g)] += g * 0.3
    return s

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 470 <= fr < 500 or 895 <= fr < 906: continue   # breath before the turn and before the light
    dark = fr < 87 or 804 <= fr < 903; big = fr >= 903
    prog = ([(45, [60, 64, 69]), (41, [60, 65, 69]), (38, [62, 65, 69]), (40, [59, 64, 68])] if dark else [(48, [64, 67, 72]), (43, [62, 67, 71]), (45, [60, 64, 69]), (41, [60, 65, 69])])[(b // 4) % 4]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.4, 0.4), t, 0.36); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.18) * (0.6 if dark else 1))
    for k in (0, 0.5) if dark else (0, 0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (0 if dark else 12)), 0.2, 0.6), t + k * beat, 0.11)
    if b % 4 == 0: n4 = min(DUR, t + 4 * beat); pad(t, n4, [midi(m) for m in prog[1]], 0.05 if not big else 0.11, 900)
S_ = [35, 87, 140, 170, 229, 269, 311, 365, 427, 477, 499, 536, 584, 665, 748, 804, 860, 948, 1043, 1091]
for f in S_: place(sfx, whoosh(0.42), F(f) - 0.17, 0.5)
# hook + crash
place(sfx, engine(1.5, 70, 110), 0, 0.7); place(sfx, horn(0.4), F(2), 0.45); place(sfx, skid(0.75), F(12), 0.55); place(sfx, skid(0.5), F(35), 0.55)
for f, g in ((50, 1.0), (62, 0.8), (72, 0.8)): place(sfx, crash(0.9), F(f), 0.7 * g); place(sfx, thunk(60, 0.4), F(f), 1.0 * g)
place(sfx, laugh(0.7, 150), F(64), 0.3)
place(sfx, ting(), F(90), 0.35); place(sfx, pop(), F(109), 0.5)
place(sfx, slide(0.3, 1100, 400), F(141), 0.3); place(sfx, thunk(120, 0.25), F(149), 0.8); place(sfx, dink(988), F(151), 0.3)
place(sfx, pop(), F(172), 0.6)
for f in (191, 207): place(sfx, squeak(0.18, 420, 300), F(f), 0.4); place(sfx, boing(0.6, 200), F(f + 6), 0.6)
place(sfx, slide(0.7, 500, 1300), F(231), 0.18)
for f in (252, 258): place(sfx, pop(), F(f), 0.9); place(sfx, dink(1760), F(f), 0.35)
place(sfx, squeak(0.12, 600, 800), F(262), 0.3)
for i, f in enumerate((275, 282, 289, 296, 303)): place(sfx, thunk(110, 0.25), F(f), 0.95); place(sfx, dink(660 * 2 ** (i * 2 / 12), 0.35), F(f), 0.25)
for f, p in ((312, 230), (319, 180), (328, 260), (340, 205)): place(sfx, laugh(1.0, p), F(f), 0.32)
place(sfx, slide(0.7, 420, 200), F(330), 0.2)
place(sfx, engine(2.2, 38, 62), F(365), 0.6); place(sfx, rumble(2.4), F(372), 0.3); place(sfx, horn(0.5), F(404), 0.25)
for f in (400, 410, 419): place(sfx, thunk(55, 0.35), F(f), 0.5)
place(sfx, engine(0.9, 60, 45), F(427), 0.45); place(sfx, thunk(48, 0.5), F(451), 1.6); place(sfx, snap(), F(451), 0.6); place(sfx, glass(1.0), F(451), 0.75)
for i in range(5): place(sfx, dink(2400 + 300 * i, 0.2), F(462 + i * 3), 0.12)
place(sfx, thunk(140, 0.2), F(480), 0.5)
place(sfx, ting(), F(503), 0.45); place(sfx, dink(1319), F(523), 0.35)
place(sfx, slide(0.45, 350, 1100), F(541), 0.28); place(sfx, shimmer(0.6), F(552), 0.25); place(sfx, whoosh(0.3), F(566), 0.6); place(sfx, thunk(90, 0.35), F(576), 1.1); place(sfx, dink(1568), F(577), 0.3)
place(sfx, rumble(2.2), F(584), 0.7); place(sfx, engine(1.6, 45, 38), F(586), 0.7); place(sfx, squeak(0.6, 380, 200), F(613), 0.5); place(sfx, thunk(65, 0.4), F(626), 0.8)
place(sfx, squeak(0.6, 300, 520), F(680), 0.45); place(sfx, scrape(0.35), F(686), 0.2)
for i in range(4): place(sfx, pop(), F(698 + i * 4), 0.3)
for f, n in ((719, 1568), (725, 1976), (732, 2349), (738, 2637)): place(sfx, dink(n, 0.6), F(f), 0.35)
place(sfx, rumble(1.3), F(748), 0.6); place(sfx, boing(0.9, 150), F(784), 0.95); place(sfx, ting(), F(789), 0.35)
place(sfx, leaves(3.0), F(804), 0.25); place(sfx, engine(1.8, 42, 46), F(804), 0.5); place(sfx, engine(1.4, 46, 70), F(862), 0.5); place(sfx, tick(0), F(864), 0.5); place(sfx, shimmer(1.0), F(870), 0.25)
place(sfx, brass([midi(60), midi(64), midi(67), midi(72)], 1.2), F(906), 0.45); place(sfx, ting(), F(906), 0.6); place(sfx, thunk(60, 0.5), F(906), 0.9)
for i in range(74):
    if i % 2 == 0: place(sfx, dink(midi([72, 74, 76, 79, 81][(i // 2) % 5] + 12 * (i // 26)), 0.3), F(952 + i * 1.02), 0.16)
place(sfx, whoosh(1.6), F(960), 0.6)
place(sfx, engine(1.6, 60, 75), F(1043), 0.55); place(sfx, whoosh(0.5), F(1073), 0.8); place(sfx, horn(0.18), F(1058), 0.25); place(sfx, horn(0.18), F(1065), 0.25)
place(sfx, cheer(1.6), F(1091), 0.4); place(sfx, dink(2093), F(1119), 0.3); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.8), DUR - 0.85, 0.4)
# the voice is used as recorded (sample-exact, no gain, no limiter); only the bed is ducked and levelled around it
voice = load_voice(); ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.5 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.42 + np.tanh(sfx * 0.42) * (0.25 + 0.5 * duck)
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
# where voice + bed would pass the ceiling the bed (never the voice) dips smoothly
room = np.clip((0.9 - np.abs(voice)) / np.maximum(np.abs(bed), 1e-6), 0, 1); m = int(0.004 * SR)
room = np.lib.stride_tricks.sliding_window_view(np.pad(room, (m, m), mode="edge"), 2 * m + 1).min(axis=1); room = np.convolve(np.pad(room, (m // 2, m // 2), mode="edge"), np.ones(m // 2 * 2 + 1) / (m // 2 * 2 + 1), "valid"); bed *= room
mix = voice + bed; rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
on = ve > ve.max() * 0.1; print("voice peak %.2f  mix peak %.2f  voice %.1f dB  bed under voice %.1f dB" % (np.abs(voice).max(), np.abs(mix).max(), rms(voice[on]), rms(bed[on])))
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
