"""Synthesized music bed + SFX for "Mebel labirint", mixed under the unchanged voice."""
import numpy as np, subprocess, wave, os

SR = 48000
DUR = 1153 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.environ.get("VOICE", "../work/full3.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def bass(f, d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; return lp_fast(((np.mod(f * t, 1) * 2 - 1) * 0.6 + np.sin(2 * np.pi * f * t)).astype(np.float32) * env(n, 0.005, d * 0.5).astype(np.float32), 420)
def shaker(): return (hp_fast(noise(0.06), 6000) * np.exp(-np.arange(int(0.06 * SR)) / 700)).astype(np.float32)
PROG = [(45, [57, 60, 64, 67]), (50, [57, 62, 65, 69]), (43, [55, 59, 62, 65]), (48, [55, 60, 64, 67])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; root, ch = PROG[(b // 4) % 4]
    if 508 <= fr < 532 or 960 <= fr < 1010 or 874 <= fr < 890: continue  # little breaks before the turns
    sad = 421 <= fr < 508; big = 1058 <= fr or 690 <= fr < 874; g = 0.6 if sad else 1.0; tr = -3 if sad else 0
    place(music, bass(midi(root + tr + (0 if b % 2 == 0 else 7) - 5 + 5)), t, 0.30 * g); place(music, bass(midi(root + tr + 12), 0.2), t + beat * 0.75, 0.16 * g)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.17) * g)
    for k in range(4): place(music, shaker(), t + k * beat / 4, 0.05 if k % 2 else 0.09)
    for k, o in enumerate((0.5, 0.75) if not big else (0.25, 0.5, 0.75)): place(music, pluck(midi(ch[(b + k * 2) % 4] + 12 + tr), 0.2, 0.55), t + o * beat, 0.12 * g)
    if big: place(music, brass([midi(n) for n in ch[:3]], 0.16), t + beat * 0.5, 0.10)
SHOTS = [46, 103, 163, 258, 308, 378, 421, 467, 508, 584, 653, 690, 756, 874, 960, 1024, 1058, 1100]
for f in SHOTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.42)
# hook: the armchair slams into the maze
place(sfx, slide(0.3, 900, 260), 0, 0.5); place(sfx, thunk(62, 0.55), F(9), 1.5); place(sfx, crash(0.6), F(9), 0.45); place(sfx, laugh(0.9, 180), F(17), 0.4); place(sfx, squeak(0.25, 900, 1400), F(12), 0.2)
steps(48, 103, 3, 0.26); place(sfx, bell(0.3), F(74), 0.16)
place(sfx, slide(0.26, 1100, 300), F(105), 0.35); place(sfx, thunk(55, 0.6), F(113), 1.6); place(sfx, rumble(0.9), F(113), 0.5); place(sfx, pop(), F(128), 0.5); place(sfx, laugh(0.7, 190), F(141), 0.32)
for i in range(34): place(sfx, thunk(150 + (i * 37) % 120, 0.14), F(168 + i * 1.95), 0.26)
for i in range(14): place(sfx, dink(523 * 2 ** (i / 12), 0.2), F(188 + i * 3.6), 0.10)
place(sfx, ting(), F(240), 0.3); place(sfx, wobble(0.6, 500, 300), F(241), 0.14)
for f, h in ((260, 260), (272, 330), (286, 230)): place(sfx, laugh(0.9, h), F(f), 0.32)
place(sfx, pop(), F(322), 0.5); place(sfx, creak(0.3, 150), F(342), 0.2); place(sfx, slide(0.35, 600, 320), F(362), 0.25)
for f in (378, 386, 394): place(sfx, hp_fast(noise(0.3), 2500) * np.exp(-np.arange(int(0.3 * SR)) / 5000), F(f), 0.22)
place(sfx, thunk(70, 0.4), F(386), 0.8); steps(399, 421, 5, 0.42)
steps(423, 466, 9, 0.34); place(sfx, wobble(0.8, 420, 260), F(444), 0.2)
for f in (426, 438, 450, 462): place(sfx, squeak(0.14, 320, 420), F(f), 0.12)
for f in (469, 480, 491): place(sfx, slide(0.18, 230, 175), F(f), 0.45)
place(sfx, thunk(60, 0.5), F(509), 1.1); place(sfx, pop(), F(536), 0.5); place(sfx, snap(), F(573), 0.6); place(sfx, ting(), F(574), 0.3)
for i, f in enumerate((588, 596, 604, 613, 622, 631, 641)): place(sfx, pop(), F(f), 0.4); place(sfx, dink(660 * 2 ** (i * 2 / 12), 0.3), F(f), 0.16)
place(sfx, ting(), F(670), 0.6); place(sfx, laugh(0.5, 190), F(676), 0.25)
steps(692, 756, 6, 0.3)
for i in range(11): place(sfx, dink(784 if i % 2 else 988, 0.18), F(692 + i * 6), 0.10)
steps(758, 873, 6, 0.24)
for f in (822, 846): place(sfx, whoosh(0.4), F(f) - 0.15, 0.5); place(sfx, ting(), F(f), 0.25)
place(sfx, creak(0.4, 110), F(876), 0.2); place(sfx, wobble(0.6, 500, 1200), F(884), 0.2)
for i, f in enumerate((893, 897, 903, 908, 913, 918, 922, 925, 928)): place(sfx, pop(), F(f), 0.6); place(sfx, dink(523 * 2 ** ([0, 2, 4, 5, 7, 9, 11, 12, 14][i] / 12), 0.35), F(f), 0.2)
place(sfx, cheer(1.0), F(929), 0.28)
place(sfx, hp_fast(noise(0.35), 1800) * np.exp(-np.arange(int(0.35 * SR)) / 4500), F(961), 0.3); place(sfx, ting(), F(984), 0.55)
place(sfx, bell(0.35), F(1025), 0.3); place(sfx, pop(), F(1029), 0.45)
for f in range(1027, 1099, 9): place(sfx, squeak(0.12, 1500, 1800), F(f), 0.045)
steps(1058, 1099, 3, 0.24)
for i, f in enumerate((1070, 1077, 1084, 1091, 1098)): place(sfx, whoosh(0.28), F(f - 8), 0.4); place(sfx, thunk(150 - i * 8, 0.24), F(f), 0.85); place(sfx, dink(1175 + i * 120, 0.25), F(f), 0.18)
for i in range(26): place(sfx, thunk(130 + (i * 37) % 110, 0.16), F(1100 + i * 1.25), 0.36)
for i in range(16): place(sfx, dink(1900 + (i * 531) % 1100, 0.2), F(1112 + i * 2.4), 0.09)
place(sfx, thunk(80, 0.4), F(1132), 1.0); place(sfx, ting(), F(1132), 0.5); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.62), DUR - 0.66, 0.34)
# the voice only gets one constant gain; everything else is ducked and limited around it
voice = load_voice() * 0.86
ve = np.abs(voice); k = int(0.06 * SR); ve = np.convolve(ve, np.ones(k) / k, "same")
talk = np.clip(ve / max(ve.max() * 0.2, 1e-6), 0, 1)
hit = np.convolve(np.abs(sfx), np.ones(k) / k, "same"); sfx = sfx * np.minimum(1, 0.16 / np.maximum(hit, 1e-6)) ** 0.5
bed = music * (1 - 0.66 * talk) * 1.05 + sfx * (1 - 0.5 * talk) * 0.46
room = np.maximum(0, 0.89 - np.abs(voice)); need = np.minimum(1, room / np.maximum(np.abs(bed), 1e-6))
w = int(0.004 * SR); g = np.lib.stride_tricks.sliding_window_view(np.pad(need, w, mode="edge"), 2 * w + 1).min(axis=1)
g = np.convolve(np.pad(g, w, mode="edge"), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), "valid")
bed = bed * g; fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed
sp = talk > 0.5; print("voice over bed: %.1f dB" % (10 * np.log10((voice[sp] ** 2).mean() / (bed[sp] ** 2).mean())))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(os.environ.get("OUT", "../work/mix3_raw.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
