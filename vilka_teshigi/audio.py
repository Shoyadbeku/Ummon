"""Synthesized music bed + SFX for the plug short. usage: python3 audio.py <voice.wav> <mix_raw.wav>"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 34.11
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
def zap(d=0.3, f0=70):
    n = int(d * SR); t = np.arange(n) / SR; g = (rng.random(n // 400 + 1) > 0.35).repeat(400)[:n]
    return ((hp_fast(noise(d), 1800) * 0.5 + np.sign(np.sin(2 * np.pi * f0 * t)) * 0.18) * lp_fast(g.astype(np.float32), 300) * np.minimum(1, (d - t) / 0.08)).astype(np.float32)
def drillS(d, f0=180):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (0.6 + 0.4 * np.minimum(1, t / 0.12)) + 9 * np.sin(2 * np.pi * 21 * t); ph = np.cumsum(f) / SR
    return (lp_fast((np.mod(ph, 1) - 0.5).astype(np.float32) + 0.3 * noise(d), 3200) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.08)).astype(np.float32)
def coinS(f0=2100): n = int(0.35 * SR); t = np.arange(n) / SR; return ((np.sin(2*np.pi*f0*t) + 0.7*np.sin(2*np.pi*f0*1.51*t)) * np.exp(-t*14)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 122
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [64, 67, 72]), (43, [59, 62, 67])][(b // 4) % 4]
    if 607 <= fr < 646 or 752 <= fr < 770: continue
    sneaky = 646 <= fr < 752; tr = -5 if sneaky else 0
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.5 if sneaky else 1))
    for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12 + tr), 0.15, 0.6), t + k * beat, 0.1)
for f in (38, 81, 140, 191, 220, 254, 287, 343, 404, 481, 563, 607, 690, 798, 834, 875, 938, 974): place(sfx, whoosh(0.4), F(f) - 0.16, 0.5)
for f in (0, 7, 14, 21, 28): place(sfx, zap(0.2, 60 + f), F(f), 0.55)
place(sfx, sting() * 0.5, 0, 0.5); place(sfx, laugh(0.8, 230), F(6), 0.3)
place(sfx, whoosh(0.8), F(46), 0.9); place(sfx, thunk(95, 0.35), F(70), 1.2); place(sfx, ting(), F(72), 0.35)
place(sfx, ting(), F(98), 0.3); place(sfx, ting(), F(112), 0.3); place(sfx, squeak(0.4, 700, 900), F(84), 0.05)
for f in (143, 160): place(sfx, drillS(0.45, 170 + f / 4), F(f), 0.34); place(sfx, pop(), F(f + 9), 0.6); place(sfx, dink(1500, 0.3), F(f + 9), 0.2)
place(sfx, thunk(70, 0.45), F(209), 1.2); place(sfx, slide(0.3, 320, 650), F(211), 0.2)
place(sfx, pop(), F(222), 0.5); place(sfx, pop(), F(239), 0.5); place(sfx, slide(0.35, 330, 760), F(243), 0.25); place(sfx, pop(), F(256), 0.7); place(sfx, slide(0.5, 300, 800), F(262), 0.25)
for k, f in enumerate(range(288, 342, 4)): place(sfx, thunk(210 + 40 * (k % 2), 0.1), F(f), 0.25)
place(sfx, zap(0.5), F(296), 0.25); place(sfx, ting(), F(319), 0.35)
place(sfx, slide(1.0, 900, 300), F(345), 0.22); place(sfx, ting(), F(385), 0.5); place(sfx, dink(1047, 0.5), F(386), 0.25)
r2 = np.random.default_rng(3)
for i in range(46): place(sfx, coinS(r2.uniform(1700, 2900)), F(405 + i * 1.6), 0.11)
for f in (409, 426, 443, 460): place(sfx, thunk(150, 0.2), F(f), 0.35)
for f in range(482, 562, 10): place(sfx, dink(420 + (f % 20) * 8, 0.12), F(f), 0.16); place(sfx, thunk(120, 0.15), F(f + 5), 0.3)
place(sfx, rumble(2.7), F(481), 0.3); place(sfx, dink(1250, 0.5), F(541), 0.4); place(sfx, thunk(140, 0.25), F(541), 0.7)
place(sfx, pop(), F(568), 0.8); place(sfx, dink(880, 0.3), F(571), 0.2); place(sfx, dink(1175, 0.3), F(577), 0.2)
place(sfx, whoosh(1.2), F(612), 1.2); place(sfx, thunk(60, 0.5), F(645), 0.9); place(sfx, rumble(1.6), F(646), 0.35); place(sfx, creak(0.5, 120), F(660), 0.35)
for f in (694, 700, 707): place(sfx, pop(), F(f), 0.35)
place(sfx, ting(), F(712), 0.45); place(sfx, squeak(0.3, 400, 700), F(716), 0.14); place(sfx, squeak(0.3, 500, 800), F(734), 0.12)
place(sfx, scrape(0.35), F(755), 0.3); place(sfx, snap(), F(770), 1.0); place(sfx, thunk(80, 0.45), F(770), 1.4); place(sfx, dink(1600, 0.6), F(771), 0.4)
for f in (799, 810, 821): place(sfx, creak(0.35, 130 + f % 7 * 8), F(f), 0.4); place(sfx, slide(0.25, 260, 200), F(f + 3), 0.2)
place(sfx, thunk(65, 0.45), F(836), 1.3)
for k in range(4): place(sfx, dink(700 * 2 ** (k * 3 / 12), 0.25), F(842 + k * 8), 0.25)
for f in range(876, 904, 4): place(sfx, thunk(220, 0.1), F(f), 0.25)
place(sfx, slide(0.4, 250, 600), F(905), 0.35); place(sfx, squeak(0.5, 300, 420), F(908), 0.2)
for f in (938, 944, 949): place(sfx, zap(0.25, 80), F(f), 0.5)
place(sfx, thunk(85, 0.4), F(956), 1.3); place(sfx, pop(), F(958), 0.6)
n_ = int(0.9 * SR); fire = (lp_fast(noise(0.9), 700) * (0.6 + 0.4 * np.abs(lp_fast(noise(0.9), 30)) * 20).clip(0, 1.5) * np.linspace(1, 0, n_)).astype(np.float32); place(sfx, fire, F(974), 0.9); place(sfx, slide(0.55, 700, 160), F(984), 0.22)
place(sfx, hp_fast(noise(0.35), 2500) * np.exp(-np.arange(int(0.35 * SR)) / SR * 9), F(999), 0.3); place(sfx, cheer(0.9), F(1000), 0.4); place(sfx, brass([midi(45), midi(57), midi(61), midi(64)], 0.75), DUR - 0.8, 0.3)
voice = load_voice()  # the voice is never processed: same gain from start to end, effects and music stay under it
peak = np.abs(voice).max(); ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1); fx = 1 - 0.3 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = np.tanh(music * duck * 1.1 + sfx * 0.5 * fx) * 0.8
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
bed = bed * 0.9 * peak / 0.85
need = np.minimum(1, np.maximum(0, 0.86 - np.abs(voice)) / np.maximum(np.abs(bed), 1e-6))  # only the bed gives way at peaks
h = int(0.004 * SR); pad_ = np.pad(need, h, constant_values=1); low = np.lib.stride_tricks.sliding_window_view(pad_, 2 * h + 1)[::1].min(axis=1)
bed = bed * np.convolve(np.pad(low, h // 2, mode="edge"), np.ones(h // 2 * 2 + 1) / (h // 2 * 2 + 1), "valid")
mix = voice + bed
rms = lambda x: 20 * np.log10(np.sqrt((x[ve > ve.max() * 0.1] ** 2).mean()) + 1e-9); print("voice over bed, dB:", round(rms(voice) - rms(bed), 1))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR, "peak", np.abs(mix).max())
