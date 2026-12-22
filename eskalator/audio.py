"""Synthesized music bed + SFX for the escalator short, mixed under the untouched voice track."""
import sys
import numpy as np, subprocess, wave

SR = 48000
DUR = 1230 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
# bed: bouncy "shopping mall" groove; darker in F minor while the danger is explained (712-1023)
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; dark = 712 <= fr < 1024
    prog = ([(41, [56, 60, 63]), (41, [56, 60, 65]), (37, [53, 56, 60]), (36, [52, 55, 60])] if dark else [(41, [57, 60, 64]), (38, [57, 60, 65]), (43, [58, 62, 65]), (36, [55, 58, 64])])[(b // 4) % 4]
    if 535 <= fr < 556 or 1099 <= fr < 1118: continue  # small stops before the turn and the jump
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.38, 0.4), t, 0.34)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.7 if dark else 1))
    if dark: place(music, pluck(midi(prog[1][b % 3] + 12), 0.3, 0.3), t + 0.5 * beat, 0.12)
    else:
        for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12), 0.15, 0.65), t + k * beat, 0.11)
pad(F(712), F(1022), [midi(41), midi(48), midi(53)], 0.10, 400)
SHOTS = [50, 109, 151, 179, 227, 289, 343, 395, 467, 535, 574, 622, 712, 804, 850, 901, 958, 1024, 1099, 1157, 1197]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
def hum(d): n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(noise(d), 260) * 1.2 * (0.8 + 0.2 * np.sin(2 * np.pi * 4.2 * t)) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def bristle(d=0.22): n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 7000), 2200) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
# hook: lace caught, sparks
place(sfx, sting(), 0, 0.45); place(sfx, scrape(0.7), 0, 0.55); place(sfx, creak(0.6, 170), F(2), 0.5); place(sfx, slide(0.4, 800, 1400), F(3), 0.22); place(sfx, whoosh(1.0), F(16), 0.8)
place(sfx, hum(11.4), 0, 0.22); place(sfx, hum(4.6), F(1099) - 0.1, 0.22)
place(sfx, dink(880), F(55), 0.35); place(sfx, dink(1175), F(62), 0.35)
for k in range(9):
    for s in (0, 2): place(sfx, thunk(170 + 14 * k, 0.16), F(118 + k * 4 + s), 0.55); place(sfx, bristle(0.1), F(116 + k * 4 + s), 0.3)
place(sfx, creak(0.9, 260), F(120), 0.18)
place(sfx, squeak(0.25, 420, 520), F(152), 0.3); place(sfx, dink(1320, 0.3), F(166), 0.25)
place(sfx, laugh(1.4, 230), F(183), 0.5); place(sfx, laugh(1.1, 330), F(194), 0.35)
place(sfx, pop(), F(240), 0.7); place(sfx, ting(), F(258), 0.35)
place(sfx, pop(), F(290), 0.9); place(sfx, cheer(1.5), F(290), 0.4); place(sfx, ting(), F(291), 0.35)
for f in range(345, 392, 5): place(sfx, bristle(0.17), F(f), 0.6)
for f in (366, 373, 380, 385): place(sfx, dink(1568 + (f - 366) * 30, 0.4), F(f), 0.22)
place(sfx, bell(0.5), F(426), 0.5); place(sfx, thunk(150, 0.2), F(427), 0.8)
for i in range(32): place(sfx, dink(1500 + (i * 137) % 900, 0.18), F(432 + i * 1.1), 0.13)
place(sfx, slide(0.5, 300, 520), F(478), 0.25); place(sfx, slide(0.5, 520, 300), F(508), 0.25)
place(sfx, thunk(70, 0.5), F(536), 1.1); place(sfx, ting(), F(557), 0.3)
for f in range(578, 604, 5): place(sfx, bristle(0.17), F(f), 0.55)
place(sfx, thunk(60, 0.5), F(611), 1.5); place(sfx, slide(0.3, 200, 140), F(612), 0.7)
place(sfx, thunk(120, 0.3), F(649), 0.9); place(sfx, thunk(120, 0.3), F(654), 0.9); place(sfx, ting(), F(664), 0.6); place(sfx, brass([midi(53), midi(57), midi(60), midi(65)], 0.9), F(664), 0.35)
place(sfx, hum(4.6), F(712), 0.45)
place(sfx, dink(740), F(771), 0.35); place(sfx, dink(988), F(790), 0.35)
place(sfx, rumble(1.6), F(804), 0.7); place(sfx, wobble(0.9, 260, 180), F(822), 0.25); place(sfx, laugh(0.5, 90), F(836), 0.4)
place(sfx, slide(0.45, 700, 300), F(856), 0.25); place(sfx, creak(0.5, 200), F(879), 0.6); place(sfx, snap(), F(881), 0.5); place(sfx, scrape(0.5), F(884), 0.4)
place(sfx, creak(0.6, 150), F(922), 0.5); place(sfx, snap(), F(935), 0.6); place(sfx, slide(0.4, 500, 1100), F(936), 0.25); place(sfx, scrape(0.5), F(945), 0.4)
place(sfx, rumble(2.4), F(958), 1.0)
for i, f in enumerate(range(959, 1022, 5)): place(sfx, thunk(210 if i % 2 else 160, 0.12), F(f), 0.5); place(sfx, dink(520 if i % 2 else 610, 0.12), F(f), 0.1)
for f in (973, 987, 1001, 1015): place(sfx, scrape(0.35), F(f), 0.3)
for f in range(1052, 1086, 6): place(sfx, bristle(0.16), F(f), 0.55)
place(sfx, pop(), F(1052), 0.6); place(sfx, whoosh(0.3), F(1084), 0.8); place(sfx, thunk(150, 0.2), F(1096), 0.6)
place(sfx, slide(0.4, 380, 950), F(1105), 0.4); place(sfx, thunk(110, 0.3), F(1120), 1.0); place(sfx, ting(), F(1122), 0.45)
place(sfx, cheer(1.3), F(1158), 0.25); place(sfx, dink(1047, 0.5), F(1165), 0.2); place(sfx, dink(1319, 0.5), F(1171), 0.2)
place(sfx, ting(), F(1212), 0.45); place(sfx, brass([midi(53), midi(57), midi(60), midi(65)], 0.8), DUR - 0.82, 0.35)
voice = load_voice()
voice = voice * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 1.05 + sfx * 0.5 * (1 - 0.35 * (1 - duck) / 0.55)
bed = np.tanh(bed * 1.1) / 1.1 * 0.64
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print('voice rms', rms(voice), 'bed rms', rms(bed))
# peak safety: only the bed is turned down where voice + bed would get too hot, the voice itself is never compressed
need = np.minimum(1, np.maximum(0.05, 0.86 - np.abs(voice)) / np.maximum(np.abs(bed), 1e-6)); h = int(0.004 * SR); m = (len(need) + h - 1) // h
blk = np.array([need[i * h:(i + 1) * h].min() for i in range(m)]); blk = np.minimum.reduce([np.roll(blk, k) for k in range(-2, 3)]); bed = bed * np.minimum(need, np.interp(np.arange(N), (np.arange(m) + 0.5) * h, blk))
mix = voice + bed
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
