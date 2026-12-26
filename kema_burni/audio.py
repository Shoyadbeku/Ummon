"""Synthesized music bed + SFX for 'Kema burni', mixed under the untouched voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1812480 / 48000
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/voice.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def horn(d=1.1, f0=110):
    n = int(d * SR); t = np.arange(n) / SR; s = sum(np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for f in (f0, f0 * 1.26) for k in range(7))
    return (lp_fast(s.astype(np.float32), 900) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25) * 0.3).astype(np.float32)
def saw_noise(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 210 + 30 * np.sin(2 * np.pi * 3 * t)
    return ((hp_fast(noise(d), 2500) * 0.35 + lp_fast((np.mod(np.cumsum(f) / SR, 1) - 0.5).astype(np.float32), 2600)) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.12) * 0.7).astype(np.float32)
def clang():
    n = int(1.6 * SR); t = np.arange(n) / SR; s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(196, 3), (331, 4), (523, 5), (811, 7), (1290, 9)]) * 0.35; s[:int(0.4 * SR)] += thunk(60, 0.4)[:int(0.4 * SR)]; return s.astype(np.float32)
def gull(): return np.concatenate([slide(0.16, 1500, 1050), np.zeros(1500, np.float32), slide(0.2, 1450, 950)]).astype(np.float32)
def bubbles(a, b, g=0.2):
    for f in np.arange(a, b, 4.3): k = rng.uniform(280, 700); place(sfx, slide(0.09, k, k * 1.9), F(f + rng.uniform(0, 3)), g)
def sea(a, b, g): 
    d = (b - a) / 30; w = water(d); e = np.minimum(1, np.arange(len(w)) / 2400) * np.minimum(1, (len(w) - np.arange(len(w))) / 2400); place(sfx, (w * e).astype(np.float32), F(a), g)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 120
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [60, 64, 69]), (41, [57, 60, 65]), (48, [60, 64, 67]), (43, [59, 62, 67])][(b // 4) % 4]
    if 598 <= fr < 640: continue
    under = 641 <= fr < 700; tense = 778 <= fr < 871 or 466 <= fr < 526; win = fr >= 871
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.18) * (0.25 if under else 0.6 if tense else 1))
    for k in (0.0, 0.5) if not win else (0.0, 0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (12 if not tense else 0)), 0.18, 0.6), t + k * beat, 0.12)
    if win and b % 4 == 0: place(music, brass([midi(m) for m in prog[1]], 0.9), t, 0.10)
pad(F(596), F(700), [midi(57), midi(64), midi(69)], 0.10); pad(F(778), F(871), [midi(45), midi(51)], 0.12)
SHOTS = [59, 112, 193, 220, 264, 292, 322, 367, 403, 466, 526, 595, 641, 696, 778, 842, 893, 970, 1022, 1063, 1103]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, saw_noise(1.95), 0, 0.30); place(sfx, crash(0.5), 0, 0.2); place(sfx, saw_noise(1.15), F(60), 0.38); place(sfx, creak(0.4, 90), F(92), 0.5); place(sfx, clang(), F(105), 0.8); place(sfx, rumble(1.0), F(105), 0.7)
place(sfx, slide(1.5, 900, 260), F(116), 0.16); place(sfx, creak(0.5, 160), F(150), 0.25); place(sfx, clang(), F(181), 0.95); place(sfx, thunk(55, 0.5), F(181), 0.9); place(sfx, thunk(120, 0.2), F(206), 0.6)
steps(220, 238, 3, 0.25); place(sfx, laugh(1.2, 250), F(243), 0.35); place(sfx, laugh(1.0, 190), F(250), 0.3); place(sfx, squeak(0.25, 420, 700), F(268), 0.35); place(sfx, laugh(1.0, 220), F(270), 0.28); place(sfx, laugh(0.95, 280), F(293), 0.38); place(sfx, laugh(0.9, 180), F(296), 0.3); place(sfx, squeak(0.2, 500, 900), F(300), 0.35)
sea(322, 403, 0.5); place(sfx, splash(1.0), F(323), 0.45); place(sfx, gull(), F(334), 0.18); place(sfx, ting(), F(369), 0.5); place(sfx, scrape(0.5), F(368), 0.4); place(sfx, splash(1.1), F(371), 0.55)
place(sfx, gull(), F(408), 0.12); place(sfx, slide(0.6, 300, 620), F(428), 0.2); place(sfx, pop(), F(449), 0.9); place(sfx, dink(700, 0.3), F(449), 0.3)
sea(466, 526, 0.3); place(sfx, slide(1.2, 420, 160), F(470), 0.3); 
for f in range(478, 524, 12): place(sfx, splash(0.25), F(f), 0.18); place(sfx, dink(420, 0.15), F(f), 0.12)
place(sfx, horn(1.2), F(528), 0.45); sea(526, 596, 0.5); place(sfx, splash(1.2), F(528), 0.4); place(sfx, gull(), F(560), 0.18); place(sfx, gull(), F(577), 0.14)
place(sfx, sting(), F(598), 0.45); place(sfx, wobble(1.2, 500, 950), F(604), 0.2)
place(sfx, splash(0.9), F(641), 0.5); sea(641, 696, 0.25); bubbles(644, 694, 0.22); bubbles(700, 868, 0.07)
place(sfx, slide(0.8, 260, 780), F(712), 0.3); place(sfx, pop(), F(740), 0.6); place(sfx, ting(), F(742), 0.25)
place(sfx, rumble(1.6), F(794), 0.8); place(sfx, slide(0.7, 220, 90), F(796), 0.55); place(sfx, splash(0.9), F(808), 0.4); place(sfx, laugh(0.6, 120), F(822), 0.2)
place(sfx, creak(0.3, 120), F(843), 0.3); place(sfx, slide(0.6, 300, 1100), F(852), 0.25); place(sfx, clang(), F(871), 0.4); place(sfx, splash(1.3), F(871), 0.95); place(sfx, pop(), F(872), 0.9); place(sfx, cheer(0.8), F(875), 0.35)
for f in range(896, 942, 8): place(sfx, dink(980, 0.12), F(f), 0.22)
place(sfx, slide(0.75, 900, 240), F(926), 0.35); 
for i, m in enumerate((72, 76, 79, 84)): place(sfx, dink(midi(m), 0.5), F(944 + i * 3), 0.3)
place(sfx, cheer(0.9), F(946), 0.35); sea(970, 1063, 0.45); place(sfx, horn(1.3, 98), F(973), 0.42); place(sfx, horn(0.9, 147), F(990), 0.2); place(sfx, gull(), F(1005), 0.15)
for f in (1024, 1037, 1050): place(sfx, splash(0.5), F(f), 0.4); place(sfx, slide(0.14, 1800, 2600), F(f + 3), 0.10)
place(sfx, thunk(65, 0.4), F(1063), 1.0); place(sfx, whoosh(1.2), F(1064), 0.7)
for i in range(22): place(sfx, dink(1300 + (i * 311) % 900, 0.2), F(1066 + i * 1.8), 0.16)
place(sfx, cheer(1.6), F(1070), 0.35); place(sfx, ting(), F(1116), 0.5); place(sfx, squeak(0.2, 450, 800), F(1108), 0.25); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.9), DUR - 0.95, 0.4)
voice = load_voice(); peak = np.abs(voice).max()
ve = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = (music * duck * 1.25 + sfx * 0.55 * (0.45 + 0.55 * duck)) * 0.6 * peak / 0.85
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); talk = ve > ve.max() * 0.15
print("voice/bed while talking, dB:", round(rms(voice[talk]) - rms(bed[talk]), 1))
bed[-1440:] *= np.linspace(1, 0, 1440); mix = voice + bed; mix *= 0.98 / max(np.abs(mix).max(), 0.98)
np.save("work/bed.npy", bed.astype(np.float32))
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", len(mix) / SR)
