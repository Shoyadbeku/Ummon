"""Synthesized music bed + SFX for the Wald / bombers short, mixed under the voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1137 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/voice_raw.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
def engine(d, f0=92, gain_env=None):
    n = int(d * SR); t = np.arange(n) / SR
    saw = 2 * np.mod(f0 * t, 1) - 1; s = lp_fast((saw + 0.6 * np.sign(np.sin(2 * np.pi * f0 * 1.5 * t))).astype(np.float32), 700)
    s = s * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t)); return (s * (gain_env(t) if gain_env else 1)).astype(np.float32)
def chirp():
    n = int(0.18 * SR); t = np.arange(n) / SR; f = 3200 + 1400 * np.sin(np.pi * t / 0.18)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.18) * 0.25).astype(np.float32)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)
def sigh(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * np.sin(np.pi * t / d) ** 2 * 0.5).astype(np.float32)
def cheer(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = hp_fast(lp_fast(noise(d), 3000), 500) * np.minimum(1, t / 0.15) * np.exp(-t * 1.4)
    for k in range(5):
        f0 = rng.uniform(380, 620); s += np.sin(2 * np.pi * f0 * t * (1 + 0.05 * np.sin(2 * np.pi * 6 * t))) * np.exp(-t * 2.2) * 0.08
    return s.astype(np.float32)
def cash():
    return np.concatenate([thunk(160, 0.12) * 0.6, ting()])

def laugh(d=1.4, f0=260):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(int(d / 0.2)):
        i = int(k * 0.2 * SR + rng.uniform(0, 0.03) * SR); m = int(0.14 * SR)
        if i + m > n: break
        tt = np.arange(m) / SR; f = f0 * (1 - 0.15 * k / (d / 0.2)) * (1 + 0.1 * np.exp(-tt * 20))
        buzz = (np.mod(np.cumsum(f) / SR, 1) < 0.35).astype(np.float32)
        s[i:i + m] += lp_fast(buzz + noise(0.14)[:m] * 0.3, 1600) * np.sin(np.pi * tt / 0.14) ** 2
    return s * np.exp(-t * 0.8)
def hiss(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 2500) * np.sin(np.pi * t / d) * 0.5).astype(np.float32)
def squeak(d=0.5, f0=500, f1=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 40 * np.sin(2 * np.pi * 9 * t)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) * 0.25).astype(np.float32)
def bang(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 3000) * np.exp(-t * 9) * 1.4 + lp_fast(noise(d), 180) * np.exp(-t * 2.5) * 3 + np.sin(2 * np.pi * 45 * t) * np.exp(-t * 4)
    return s.astype(np.float32)
def flap(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = 70 + 40 * np.exp(-t * 3)
    s = (np.mod(np.cumsum(f) / SR, 1) < 0.25).astype(np.float32)
    return (lp_fast(s + noise(d) * 0.3, 900) * np.exp(-t * 2.2) * 0.7).astype(np.float32)
def crickets(d):
    n = int(d * SR); t = np.arange(n) / SR
    g = (np.mod(t * 2.6, 1) < 0.18) * (np.mod(t * 60, 1) < 0.5)
    return (np.sin(2 * np.pi * 4300 * t) * g * 0.12).astype(np.float32)
def tankroar(d):
    n = int(d * SR); t = np.arange(n) / SR
    e = engine(d, 46, lambda t: np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5).clip(0)) * 1.2
    tracks = hp_fast(lp_fast(noise(d), 2500), 600) * (np.mod(t * 9, 1) < 0.3) * 0.5
    return (e + tracks * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5).clip(0) + rumble(d) * 0.6).astype(np.float32)
def drone(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(engine(d, f0) for f0 in (62, 63.3, 64.9)) / 3
    return (s * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 0.8).clip(0)).astype(np.float32)
def birds(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 2)): place_into(s, chirp(), rng.uniform(0, d - 0.2), rng.uniform(0.3, 0.7))
    return s
def place_into(buf, sig, t0, g):
    i = int(t0 * SR); j = min(len(buf), i + len(sig)); buf[i:j] += sig[: j - i] * g


def pad(t0, t1, fs, gain, cutoff=700):
    dn = int((t1 - t0) * SR); td = np.arange(dn) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.6) * np.minimum(1, (dn / SR - td) / 0.3).clip(0)
    place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
def arp(t0, t1, chords, bpm, gain, oct=0, bright=0.5, snare=0.0, kick=0.0):
    b = 60 / bpm; k = 0; tt = t0
    while tt < t1 - 0.05:
        ch = chords[(k // 8) % len(chords)]
        place(music, pluck(midi(ch[[0, 1, 2, 1][k % 4]] + oct), 0.3, bright), tt, gain)
        if k % 4 == 0: place(music, pluck(midi(ch[0] - 24 + oct), 0.5, 0.3), tt, gain * 1.4)
        if kick and k % 4 == 0: place(music, drum("kick"), tt, kick)
        if snare and k % 4 == 2: place(music, drum("snare"), tt, snare)
        k += 1; tt += b / 2
def clang(pitch=1.0):
    d = 1.1; n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * pitch * t) * np.exp(-t * k) * a for f, k, a in [(523, 5, 0.5), (1290, 7, 0.35), (2210, 9, 0.25), (3380, 12, 0.15)])
    s += np.pad(thunk(150 * pitch, 0.3), (0, n - int(0.3 * SR))) * 0.9
    s += hp_fast(noise(d), 2000) * np.exp(-t * 40) * 0.6
    return s.astype(np.float32)
def ping(f0=2600):
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 - 0.35 * t / d)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.5 + hp_fast(noise(d), 3000) * np.exp(-t * 60) * 0.5).astype(np.float32)
def chalk(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = hp_fast(lp_fast(noise(d), 6500), 1800) * (0.55 + 0.45 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * t / d) ** 0.5
    return (s * 0.6).astype(np.float32)
def screech(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR; f = 1500 + 300 * np.sin(2 * np.pi * 3 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + hp_fast(noise(d), 1500) * 0.5
    return (s * np.minimum(1, t / 0.03) * np.exp(-t * 3)).astype(np.float32)
def whistle(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR; f = 1400 * np.exp(-t * 1.2) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.2) * 0.35).astype(np.float32)
def scratch():
    d = 0.45; n = int(d * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 6) + 120
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + hp_fast(noise(d), 1200) * 0.4
    return (lp_fast(s.astype(np.float32), 3500) * np.exp(-t * 4)).astype(np.float32)
def gasp():
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 3500), 600) * np.sin(np.pi * np.minimum(1, t / 0.35)) ** 2 * 0.6).astype(np.float32)
def flyby(d, f0=58, peak=0.6):
    n = int(d * SR); t = np.arange(n) / SR; u = t / d
    s = sum(engine(d, f0 * k) for k in (1, 1.013, 1.027, 0.988)) / 4
    g = np.exp(-((u - peak) ** 2) / 0.08) * 0.8 + 0.2 * np.minimum(1, u * 4)
    return (s * g * np.minimum(1, (d - t) / 0.3).clip(0) + rumble(d) * 0.3 * g).astype(np.float32)

# ---- music ----
Am, F_, C_, E_ = [57, 60, 64], [53, 57, 60], [48, 52, 55], [52, 56, 59]
# 0-14 s: curious minor pulse under the story set-up
pad(0, F(424), [55, 82.4, 110], 0.05, 500)
arp(0.0, F(424), [Am, F_, C_, E_], 100, 0.10, 12, 0.55, snare=0.10, kick=0.22)
# the mathematician: lighter, clever pizzicato, lifts at the circles
arp(F(424), F(661), [[62, 65, 69], [58, 62, 65], [60, 64, 67], [57, 61, 64]], 112, 0.11, 12, 0.7, kick=0.18)
place(music, sting(), F(556) - 0.05, 0.05)
# the officers laugh: bouncy oom-pah
k = 0; b = 60 / 128
while F(661) + k * b < F(800) - 0.1:
    tb = F(661) + k * b; ch = [[60, 64, 67], [55, 59, 62]][(k // 4) % 2]
    place(music, pluck(midi(ch[0] - 24), 0.3, 0.4) if k % 2 == 0 else pluck(midi(ch[1]), 0.2, 0.7), tb, 0.2 if k % 2 == 0 else 0.1)
    if k % 2 == 1: place(music, drum("snare"), tb, 0.12)
    k += 1
place(music, brass([midi(48), midi(52), midi(55)], 1.2), F(661), 0.06)
# one sentence: tension drone, then the cut to silence
pad(F(800), F(859), [41.2, 61.7, 82.4], 0.12, 400)
for k in range(5): place(music, drum("kick"), F(805) + k * 0.4, 0.25)
# the proof: heartbeat + drone, brass hits on the crash
pad(F(898), F(1085), [55, 82.4, 65.4], 0.10, 500)
for k in range(int((F(1084) - F(898)) / 0.85)): place(music, drum("kick"), F(898) + k * 0.85, 0.2); place(music, drum("kick"), F(898) + k * 0.85 + 0.2, 0.12)
place(music, brass([midi(45), midi(52), midi(57)], 1.0), F(964), 0.12)
place(music, sting(), F(1015) - 0.03, 0.09); place(music, sting(), F(1076) - 0.03, 0.12)
# ending: reflective chord
pad(F(1085), DUR, [110, 138.6, 164.8, 220], 0.07, 1200)
for k, m in enumerate([69, 72, 76, 81]): place(music, pluck(midi(m), 0.9, 0.5), F(1090) + k * 0.28, 0.12)

# ---- SFX ----
for f in (113, 172, 251, 315, 379, 424, 491, 556, 591, 661, 749, 800, 898, 989, 1085): place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
for f, p in ((3, 2900), (11, 2400), (20, 3200), (29, 2600)): place(sfx, ping(p), F(f), 0.5)
place(sfx, clang(1.0), F(79), 0.9); place(sfx, clang(1.12), F(93), 0.8)
place(sfx, gasp(), F(118), 0.6); place(sfx, gasp(), F(124), 0.5); place(sfx, gasp(), F(130), 0.45)
place(sfx, flyby(F(252 - 172), 56, 0.75), F(172), 0.6)
for f in (205, 228): place(sfx, thunk(70, 0.4) * 0.6, F(f), 0.4)
place(sfx, leaves(F(314 - 251)), F(251), 0.4)
for f in (262, 275, 289, 301): place(sfx, ping(3000), F(f), 0.2)
for i in range(9): place(sfx, clang(0.85 + 0.04 * (i % 4)), F(379 + i * 5), 0.42)
place(sfx, ting(), F(467), 0.25)
for i in range(5): place(sfx, chalk(0.45), F(515 + i * 8.4), 0.5)
place(sfx, ting(), F(556), 0.3); place(sfx, ting(), F(597), 0.3)
place(sfx, laugh(1.8, 230), F(668), 0.75); place(sfx, laugh(1.6, 300), F(676), 0.6); place(sfx, laugh(1.5, 190), F(690), 0.6); place(sfx, laugh(1.4, 260), F(712), 0.45)
place(sfx, ting(), F(813), 0.35)
place(sfx, scratch(), F(857), 0.7); place(sfx, crickets(F(897 - 859)), F(859), 0.9)
place(sfx, flyby(F(990 - 898), 60, 0.72), F(898), 0.55)
place(sfx, screech(0.9), F(966), 0.4); place(sfx, thunk(80, 0.4), F(966), 0.5); place(sfx, thunk(70, 0.35), F(975), 0.4)
place(sfx, drone(F(1076 - 989)), F(989), 0.3)
place(sfx, bang(1.4), F(1015), 0.45)
place(sfx, whistle(F(1076 - 1042)), F(1042), 0.5)
place(sfx, bang(1.6), F(1076), 0.6); place(sfx, rumble(1.6), F(1076), 0.4)
place(sfx, leaves(DUR - F(1085)), F(1085), 0.35)

voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.6 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 1.1 + sfx * duck ** 0.5 * 0.5
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
# stems for a loudness check
for nm, x in (("voice", voice), ("bed", music * duck * 1.1 + sfx * duck ** 0.5 * 0.5)):
    with wave.open(f"work/{nm}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
print("ok", len(pcm) / SR)
