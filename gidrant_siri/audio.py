"""Synthesized music bed + SFX for "Gidrant siri", mixed under the untouched voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1252 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/full.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def hiss(d, a=0.05, r=0.25):  # pressurised water
    n = int(d * SR); t = np.arange(n) / SR
    return ((hp_fast(lp_fast(noise(d), 7000), 700) * 0.55 + lp_fast(noise(d), 300) * 1.2) * np.minimum(1, t / a) * np.minimum(1, (d - t) / r)).astype(np.float32)
def clang(f0=620, d=0.7):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f0 * k * t) * np.exp(-t * q) for k, q in [(1, 7), (2.76, 9), (5.4, 13), (8.9, 20)]) * 0.35 + np.pad(thunk(110, 0.3), (0, n - int(0.3 * SR))) * 0.6).astype(np.float32)
def siren(d):
    n = int(d * SR); t = np.arange(n) / SR; f = np.where(np.mod(t, 0.8) < 0.4, 660, 495)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 1800) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.3) * 0.3).astype(np.float32)
def fire(d):
    n = int(d * SR); t = np.arange(n) / SR; c = (rng.random(n) < 0.0012).astype(np.float32) * 6
    return ((lp_fast(noise(d), 500) * 0.9 + hp_fast(lp_fast(np.convolve(c, np.exp(-np.arange(400) / 60), "same").astype(np.float32), 6000), 800) * 0.5) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def ratchet(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d / 0.045)): i = int(k * 0.045 * SR); m = tick(k)[: len(s) - i]; s[i:i + len(m)] += m * 0.6
    return s
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 1003 <= fr < 1030: continue  # silence when the hose is dry
    sneaky = 160 <= fr < 214 or 608 <= fr < 739; tense = 930 <= fr < 1003; tr = -5 if sneaky else 0
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.45), t, 0.34)
    place(music, drum("kick" if b % 2 == 0 or tense else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.45 if sneaky else 1))
    for k in ((0.25, 0.5, 0.75) if tense else (0.34, 0.67)): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12 + tr), 0.16, 0.6), t + k * beat, 0.12)
for f in (47, 98, 160, 214, 245, 265, 341, 400, 458, 503, 566, 608, 666, 739, 794, 857, 930, 965, 1003, 1030, 1090, 1136, 1203, 1227): place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, hiss(0.78, 0.005, 0.08), 0, 0.55); steps(1, 20, 4, 0.3); place(sfx, slide(0.7, 900, 1300), 0, 0.1); place(sfx, clang(520), F(22), 0.9); place(sfx, slide(0.5, 1100, 260), F(22), 0.3); place(sfx, thunk(80, 0.35), F(37), 1.1); place(sfx, ting(), F(40), 0.25)
for i in range(8): place(sfx, dink(520 * 2 ** (i / 12), 0.25), F(52 + i * 6), 0.2); place(sfx, pop(), F(52 + i * 6), 0.35)
for i in range(6): place(sfx, dink(880 * 2 ** (i * 2 / 12), 0.3), F(116 + i * 4), 0.24)
place(sfx, ratchet(0.4), F(141), 0.35); place(sfx, pop(), F(153), 0.8)
place(sfx, wobble(0.6, 300, 700), F(160), 0.25)
for i in range(5): place(sfx, dink(988 * 2 ** (i * 2 / 12), 0.4), F(183 + i * 5), 0.28)
place(sfx, fire(2.8), F(160), 0.22)
for f in (218, 228, 238): place(sfx, clang(700), F(f), 1.0)
place(sfx, slide(0.2, 1200, 400), F(245), 0.3); place(sfx, clang(420, 0.9), F(251), 1.1); place(sfx, ting(), F(253), 0.4)
for k in range(265, 340, 12): place(sfx, thunk(150, 0.12), F(k), 0.25)
place(sfx, slide(0.4, 320, 640), F(285), 0.3); place(sfx, slide(0.4, 640, 380), F(312), 0.3)
for i in range(9): place(sfx, dink(1300 + (i * 311) % 900, 0.3), F(346 + i * 3), 0.16)
place(sfx, clang(900, 0.4), F(414), 0.45); place(sfx, ratchet(0.95), F(421), 0.35); place(sfx, bell(0.25), F(437), 0.2); place(sfx, ting(), F(438), 0.4)
for f in (470, 480, 490): place(sfx, clang(480, 0.35), F(f), 0.6); place(sfx, slide(0.18, 240, 170), F(f + 2), 0.45)
place(sfx, ting(), F(506), 0.35)
for i in range(26): place(sfx, dink(1800 + (i * 377) % 1300, 0.2), F(536 + i * 1.1), 0.16)
place(sfx, creak(0.4, 130), F(538), 0.4); place(sfx, thunk(75, 0.4), F(550), 0.9)
for d, f0 in ((0, 240), (0.12, 300), (0.25, 190)): place(sfx, laugh(1.25, f0), F(567) + d, 0.4)
place(sfx, lp_fast(sting(), 1500), F(609), 0.24)
place(sfx, ting(), F(652), 0.3); steps(666, 682, 6, 0.2)
for f in (690, 700, 710): place(sfx, clang(520, 0.3), F(f), 0.5); place(sfx, squeak(0.25, 700, 1100), F(f - 5), 0.3)
place(sfx, slide(0.45, 350, 1300), F(716), 0.35); place(sfx, thunk(70, 0.45), F(729), 1.1)
place(sfx, wobble(0.9, 1500, 1200), F(742), 0.12); place(sfx, slide(0.9, 700, 300), F(757), 0.15); place(sfx, splash(0.3), F(785), 0.15)
steps(794, 806, 4, 0.25)
for k in range(4): place(sfx, ratchet(0.25), F(804 + k * 11), 0.35)
place(sfx, hiss(0.7, 0.4, 0.05), F(836), 0.3); place(sfx, crash(0.6), F(857), 0.35); place(sfx, hiss(2.42, 0.01, 0.15), F(857), 0.6); place(sfx, cheer(2.0), F(862), 0.35); place(sfx, squeak(0.15, 900, 1300), F(886), 0.35); place(sfx, squeak(0.15, 900, 1300), F(908), 0.3)
place(sfx, fire(3.3), F(930), 0.55); place(sfx, siren(1.25), F(930), 0.3); place(sfx, creak(0.3, 300), F(955), 0.3)
place(sfx, slide(0.85, 900, 160), F(968), 0.35); place(sfx, lp_fast(hiss(0.9, 0.02, 0.6), 1200), F(967), 0.5); place(sfx, thunk(60, 0.5), F(993), 1.0)
place(sfx, creak(0.3, 90), F(1003), 0.35)
for f in (1016, 1027): place(sfx, dink(1500, 0.35), F(f), 0.55); place(sfx, pop(), F(f), 0.4)
for k, f in enumerate((1034, 1041, 1048, 1055, 1062, 1069, 1076, 1083)): place(sfx, clang(430 + 90 * (k % 3), 0.3), F(f), 0.6)
place(sfx, creak(0.3, 200), F(1090), 0.4); place(sfx, wobble(0.75, 300, 900), F(1097), 0.45); place(sfx, slide(0.55, 500, 1700), F(1118), 0.4); place(sfx, pop(), F(1118), 0.7)
place(sfx, brass([midi(57), midi(64), midi(69)], 0.6), F(1138), 0.55); place(sfx, siren(0.8), F(1136), 0.12); place(sfx, brass([midi(60), midi(67), midi(72)], 0.9), F(1171), 0.6); place(sfx, ting(), F(1171), 0.5)
place(sfx, clang(980, 0.5), F(1210), 0.6); place(sfx, ratchet(0.4), F(1212), 0.4); place(sfx, hiss(0.95, 0.05, 0.25), F(1221), 0.5); place(sfx, cheer(0.75), F(1229), 0.4); place(sfx, ting(), F(1239), 0.35); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.7), DUR - 0.75, 0.35)
# The voice is only scaled by one constant (-1 dB); music and effects are ducked and limited around it.
voice = load_voice(); GV = 0.89; dry = voice * GV
ve = np.abs(voice); k = int(0.05 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = 0.62 * np.tanh((music * duck * 0.95 + sfx * (0.45 + 0.55 * duck) * 0.42) * 1.1) / 1.1
room = np.clip(0.90 - np.abs(dry), 0, None); g = np.minimum(1, room / np.maximum(np.abs(bed), 1e-6)); w = int(0.003 * SR)
g = np.lib.stride_tricks.sliding_window_view(np.pad(g, w, mode="edge"), 2 * w + 1).min(axis=1); g = np.convolve(np.pad(g, w // 2, mode="edge"), np.ones(w) / w, "same")[w // 2: w // 2 + N]
bed *= g; bed[-1500:] *= np.linspace(1, 0, 1500); mix = dry + bed
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
act = ve > ve.max() * 0.1; print("voice", round(db(dry[act]), 1), "bed under voice", round(db(bed[act]), 1), "peak", np.abs(mix).max())
with wave.open("../work/mix.wav", "wb") as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
