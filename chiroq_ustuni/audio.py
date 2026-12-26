"""Synthesized music bed + SFX for the "Chiroq ustuni" short. usage: python3 audio.py voice.wav raw.wav"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1240 / 30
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
def boing(d=0.5, f0=220):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.35 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.8).astype(np.float32)
def clang(f0=420, d=0.8):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f0 * k * t) * np.exp(-t * (5 + 2 * k)) / k ** 0.6 for k in (1, 2.76, 5.4, 8.9)) * 0.35).astype(np.float32)
def motor(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d
    return (lp_fast((np.mod(np.cumsum(f) / SR, 1) < 0.4).astype(np.float32) - 0.4 + noise(d) * 0.1, 500) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.06)).astype(np.float32)
def skid(d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * np.cumsum(1150 - 300 * t / d + 60 * np.sin(2 * np.pi * 31 * t)) / SR) * 0.3 + hp_fast(noise(d), 1500) * 0.2) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
# bouncy town tune; storm and night crash drop to a dark pad, the rescue lifts to a major key
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 326 <= fr < 356 or 808 <= fr < 1036: continue
    dark = 357 <= fr < 411 or 601 <= fr < 808; win = fr >= 1036; tr = 2 if win else -3 if dark else 0
    prog = [(48, [64, 67, 72]), (53, [65, 69, 72]), (45, [60, 64, 69]), (43, [62, 67, 71])] if not dark else [(45, [60, 64, 69]), (41, [60, 65, 69]), (38, [62, 65, 69]), (40, [59, 64, 68])]
    root, ch = prog[(b // 4) % 4]
    place(music, pluck(midi(root + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.45 if dark else 1))
    for k in ((0.5,) if dark else (0.25, 0.5, 0.75)): place(music, pluck(midi(ch[(b + int(k * 4)) % 3] + 12 + tr), 0.16, 0.6), t + k * beat, 0.11)
pad(F(812), F(916), [midi(38), midi(45), midi(53)], 0.10); pad(F(916), F(984), [midi(57), midi(60), midi(64), midi(69)], 0.07, 1200); pad(F(984), F(1040), [midi(43), midi(50), midi(59)], 0.09)
for i, m in enumerate((76, 72, 69, 64)): place(music, dink(midi(m), 0.9), F(922 + i * 15), 0.16)
for f in (29, 85, 149, 217, 278, 326, 411, 481, 535, 601, 671, 757, 837, 916, 982, 1129, 1174): place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, crash(0.8), F(2), 0.8); place(sfx, clang(300, 1.0), F(3), 0.9); place(sfx, thunk(70, 0.5), F(3), 1.2); place(sfx, whoosh(0.8), F(6), 0.9)
place(sfx, thunk(80, 0.4), F(40), 1.0)
for i in range(9): place(sfx, thunk(100 + 8 * i, 0.25), F(44 + i * 4.2), 0.6 - 0.04 * i)
place(sfx, ting(), F(70), 0.4)
for i in range(6): place(sfx, clang(520 + 30 * i, 0.4), F(121 + i * 2.2), 0.45)
for f in (129, 135, 140): place(sfx, creak(0.15, 260), F(f), 0.3)
place(sfx, whoosh(0.4), F(142), 0.7); place(sfx, pop(), F(143), 0.6)
place(sfx, clang(700, 0.4), F(190), 0.5); place(sfx, snap(), F(197), 0.8); place(sfx, dink(1500, 0.4), F(198), 0.25); place(sfx, creak(0.4, 110), F(200), 0.3)
place(sfx, ting(), F(222), 0.3); place(sfx, slide(0.35, 350, 700), F(249), 0.25)
place(sfx, laugh(1.5, 210), F(280), 0.4); place(sfx, laugh(1.3, 330), F(288), 0.25); place(sfx, laugh(1.6, 170), F(306), 0.35); place(sfx, laugh(0.9, 240), F(328), 0.18); place(sfx, slide(0.7, 420, 200), F(328), 0.3)
wn = int(F(54) * SR); wt = np.arange(wn) / SR; place(sfx, (lp_fast(noise(F(54) + 0.01)[:wn], 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * wt)) * np.minimum(1, wt / 0.2) * np.minimum(1, (wt[-1] - wt) / 0.2)).astype(np.float32), F(357), 1.0); place(sfx, rumble(1.6), F(358), 0.5)
place(sfx, creak(0.4, 90), F(382), 0.5); place(sfx, crash(0.8), F(396), 0.8); place(sfx, thunk(65, 0.5), F(396), 1.2)
place(sfx, motor(0.6, 55, 40), F(411), 0.35); place(sfx, pop(), F(428), 0.6); place(sfx, slide(0.6, 900, 300), F(430), 0.3); place(sfx, clang(380, 0.6), F(447), 0.6); place(sfx, boing(0.5, 200), F(449), 0.4)
for f in (492, 510, 528): place(sfx, boing(0.5, 260), F(f), 0.55); place(sfx, thunk(180, 0.15), F(f), 0.5)
place(sfx, slide(0.35, 900, 250), F(545), 0.25); place(sfx, thunk(48, 0.7), F(556), 1.5); place(sfx, crash(0.6), F(556), 0.5)
for f in (568, 579, 590): place(sfx, clang(330, 0.6), F(f), 0.45)
for i in range(6): place(sfx, squeak(0.12, 700, 1000), F(684 + 6 * i), 0.3); place(sfx, dink(600 + 60 * i, 0.3), F(684 + 6 * i), 0.2)
place(sfx, ting(), F(728), 0.6); place(sfx, clang(200, 1.0), F(758), 0.4)
place(sfx, motor(F(24), 60, 130), F(788), 0.6); place(sfx, skid(0.35), F(802), 0.4); place(sfx, sting()[: int(1.2 * SR)], F(812), 0.8); place(sfx, crash(1.0), F(812), 1.0); place(sfx, clang(150, 1.4), F(812), 0.7)
place(sfx, rumble(0.5), F(839), 0.7); place(sfx, motor(F(18), 70, 140), F(852), 0.5); place(sfx, thunk(50, 0.7), F(870), 1.5); place(sfx, crash(1.0), F(870), 1.0)
place(sfx, snap(), F(886), 1.0); place(sfx, creak(0.6, 100), F(888), 0.5); place(sfx, crash(0.7), F(896), 0.4)
place(sfx, wobble(1.8, 500, 1000), F(922), 0.12); place(sfx, ting(), F(926), 0.25)
for i in range(6): place(sfx, squeak(0.1, 900, 1300), F(985 + 3.6 * i), 0.25); place(sfx, dink(800 * 2 ** (i / 6), 0.3), F(993 + 3.6 * i), 0.22)
place(sfx, ting(), F(1018), 0.4)
place(sfx, motor(F(21), 60, 120), F(1037), 0.5); place(sfx, clang(300, 0.7), F(1058), 0.7); place(sfx, thunk(80, 0.4), F(1058), 1.0)
place(sfx, creak(0.9, 80), F(1071), 0.55)
for i in range(6): place(sfx, snap()[: int(0.15 * SR)], F(1099 + i * 0.8), 0.6); place(sfx, dink(1300 + 120 * i, 0.4), F(1100 + i * 2.5), 0.2)
place(sfx, whoosh(1.0), F(1106), 0.8); place(sfx, whoosh(1.3), F(1131), 1.1); place(sfx, slide(1.2, 300, 900), F(1131), 0.15)
place(sfx, clang(260, 0.9), F(1172), 0.6); place(sfx, skid(0.45), F(1176), 0.3); place(sfx, slide(0.35, 350, 900), F(1196), 0.3); place(sfx, pop(), F(1208), 0.7); place(sfx, cheer(1.0), F(1207), 0.45); place(sfx, ting(), F(1208), 0.4)
place(sfx, brass([midi(50), midi(62), midi(66), midi(69)], 0.8), DUR - 0.85, 0.35)
voice = load_voice(); voice = voice / max(np.abs(voice).max(), 1e-6) * 0.80  # the voice only gets a constant gain
def rms_env(x, w=0.12): k = int(w * SR); c = np.cumsum(np.r_[np.zeros(k), x.astype(np.float64) ** 2]); return np.sqrt(np.roll((c[k:] - c[:-k]) / k, -k // 2).clip(0))
ve = rms_env(voice, 0.3); bed = music * 1.25 + sfx * 0.55
g = np.minimum(1, np.maximum(ve * 0.33, 0.045) / np.maximum(rms_env(bed), 1e-5))  # bed sits ~10 dB below the voice at every moment
k = int(0.06 * SR); g = np.convolve(g, np.hanning(k) / np.hanning(k).sum(), "same"); bed = np.tanh(bed * g * 2.2) / 2.2
act = ve > ve.max() * 0.2; db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2))); print("voice/bed dB while speaking:", round(db(voice[act]) - db(bed[act]), 1))
sec = [db(voice[a:a + SR]) - db(bed[a:a + SR]) for a in range(0, N - SR, SR) if act[a:a + SR].mean() > 0.5]; print("per second:", [round(x) for x in sec])
mix = voice + bed; mix *= 0.84 / np.abs(mix).max()
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
