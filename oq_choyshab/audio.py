"""Synthesized music bed + SFX for the "Oq choyshab" short, mixed under the untouched voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1191 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/oq_choyshab_ovoz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def flap(d=0.35, k=22):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(hp_fast(noise(d), 250), 2600) * (0.45 + 0.55 * np.abs(np.sin(2 * np.pi * k * t))) * np.sin(np.pi * t / d) ** 0.7 * 0.8).astype(np.float32)
def bubbles(d, dens=16):
    out = np.zeros(int(d * SR), np.float32)
    for _ in range(int(d * dens)):
        m = int(0.07 * SR); t = np.arange(m) / SR; f0 = rng.uniform(500, 1500); g = np.sin(2 * np.pi * (f0 * t + f0 * 5 * t * t)) * np.exp(-t * 45) * rng.uniform(0.3, 1); i = rng.integers(0, max(1, len(out) - m)); out[i:i + m] += g
    return out
def machine(d):
    n = int(d * SR); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * 58 * t) * 0.5 + lp_fast(noise(d), 300) * 1.6) * (0.6 + 0.4 * np.sin(2 * np.pi * 4.5 * t)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def wow(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * midi(m) * t) * np.clip((t - k * 0.05) / 0.02, 0, 1) * np.exp(-np.maximum(0, t - k * 0.05) * 4) for k, m in enumerate((72, 76, 79, 84, 88))) * 0.25).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(50, [66, 69, 74]), (47, [62, 66, 71]), (43, [62, 67, 71]), (45, [61, 64, 69])][(b // 4) % 4]
    if 466 <= fr < 500: continue  # silence for the coffee drop
    tense = 245 <= fr < 334 or 410 <= fr < 579; tr = -3 if tense else 0; big = fr >= 621
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.4, 0.4), t, 0.36); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.5 if tense else 1))
    for k in (0, 0.5): place(music, pluck(midi(prog[1][(b + int(k * 2)) % 3] + 12 + tr - (1 if tense and k else 0)), 0.2, 0.55), t + k * beat, 0.13)
    if big and b % 4 == 0: place(music, brass([midi(m) for m in prog[1]], beat * 1.6), t, 0.16)
S_ = [65, 116, 167, 220, 245, 298, 334, 410, 448, 526, 579, 621, 701, 764, 830, 868, 922, 976, 1041, 1097, 1153]
for f in S_: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
place(sfx, flap(0.55, 18), 0, 1.3); place(sfx, whoosh(0.5), 0, 0.9); place(sfx, ting(), F(11), 0.35)
for i, f in enumerate((25, 31, 37, 43)): place(sfx, pop(), F(f), 0.6); place(sfx, dink(523 * 2 ** (i * 3 / 12), 0.3), F(f), 0.22)
for i in range(12): place(sfx, pop(), F(66 + i * 2.4), 0.35)
for i in range(12): place(sfx, flap(0.3, 20 + i), F(114 + i * 3.6), 0.75)
place(sfx, cheer(1.4), F(118), 0.25)
place(sfx, flap(0.4), F(171), 1.1); place(sfx, slide(0.55, 1100, 420), F(190), 0.22); place(sfx, flap(0.4, 12), F(192), 0.6); place(sfx, thunk(85, 0.4), F(207), 1.1); place(sfx, ting(), F(210), 0.35)
place(sfx, thunk(70, 0.4), F(229), 0.9)
for i in range(12): place(sfx, thunk(120 + (i * 37) % 60, 0.15), F(248 + i * 1.4), 0.3)
place(sfx, slide(0.45, 300, 760), F(268), 0.28); place(sfx, sting(), F(298), 0.4); steps(302, 334, 3, 0.28)
for i in range(8): place(sfx, pop(), F(366 + i * 3.2), 0.3)
place(sfx, ting(), F(390), 0.35)
for f in range(431, 447, 4): place(sfx, dink(1500, 0.12), F(f), 0.14)
place(sfx, creak(0.4, 110), F(450), 0.25); place(sfx, pop(), F(462), 0.5); place(sfx, slide(0.5, 1500, 380), F(469), 0.34); place(sfx, splash(0.8), F(484), 1.2); place(sfx, thunk(60, 0.5), F(484), 1.2)
place(sfx, brass([midi(45), midi(51), midi(57)], 0.7), F(499), 0.5); place(sfx, slide(0.5, 500, 260), F(502), 0.25)
place(sfx, machine(1.7), F(526), 0.16)
for i in range(13): place(sfx, dink(1700 + 130 * (i % 4), 0.2), F(528 + i * 3.8), 0.13)
place(sfx, flap(1.2, 9), F(580), 0.5); place(sfx, ting(), F(600), 0.4)
for i in range(16): place(sfx, pop(), F(637 + i * 3.6), 0.45); place(sfx, dink(587 * 2 ** ((i % 8) * 2 / 12), 0.3), F(640 + i * 3.6), 0.13)
steps(702, 730, 5, 0.25); place(sfx, wow(1.1), F(737), 0.5)
place(sfx, pop(), F(767), 0.6); place(sfx, wobble(1.0, 700, 1100), F(768), 0.1); place(sfx, bubbles(2.0, 9), F(766), 0.2); place(sfx, ting(), F(790), 0.35)
place(sfx, wow(1.0), F(832), 0.45); place(sfx, dink(2200, 0.6), F(846), 0.16)
for i in range(6): place(sfx, tick(i), F(872 + i * 8), 0.2)
place(sfx, slide(0.4, 700, 300), F(900), 0.25)
for i in range(4): place(sfx, thunk(110 + 20 * i, 0.3), F(930 + i * 7), 1.0); place(sfx, slide(0.35, 420 + 80 * i, 1300), F(930 + i * 7), 0.22)
place(sfx, cheer(1.1), F(942), 0.25)
for i in range(16): place(sfx, flap(0.22, 24), F(978 + i * 3.6), 0.45)
for i in range(9): place(sfx, thunk(150, 0.15), F(992 + i * 5), 0.3)
place(sfx, thunk(70, 0.4), F(1042), 1.3); place(sfx, machine(1.75), F(1043), 0.3); place(sfx, water(0.95), F(1054), 0.35); place(sfx, bubbles(1.3, 20), F(1057), 0.3); place(sfx, ting(), F(1076), 0.4)
place(sfx, brass([midi(50), midi(62), midi(66), midi(69)], 0.8), F(1099), 0.4)
for i in range(26): place(sfx, dink(1800 + 170 * (i % 5), 0.22), F(1098 + i * 2.1), 0.12); place(sfx, thunk(140, 0.12), F(1098 + i * 1.5), 0.22)
place(sfx, bell(0.5), F(1153), 0.35)
for i in range(6): place(sfx, tick(i), F(1155 + i * 3), 0.25)
place(sfx, ting(), F(1170), 0.45); place(sfx, dink(2637, 0.5), F(1171), 0.2); place(sfx, brass([midi(50), midi(62), midi(66), midi(74)], 0.6), DUR - 0.62, 0.3)
voice = load_voice()  # used as is: the voice itself gets no processing, only the bed ducks under it
ve = np.abs(voice); k = int(0.08 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); act = np.clip(ve / (ve.max() * 0.2), 0, 1)
bed = np.tanh(music * (1 - 0.62 * act) * 0.62 + sfx * (1 - 0.42 * act) * 0.36)
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x[act > 0.6] ** 2)))
print("voice minus bed while speaking: %.1f dB" % (r(voice) - r(bed)))
mix = (voice + bed) * 0.7  # headroom, no clipping
print("ok", N / SR, "peak", np.abs(mix).max())
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../work/oq_choyshab_mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
