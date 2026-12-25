"""Synthesized music bed + SFX for "Paxta pul", mixed under the voice."""
import numpy as np, subprocess, wave, sys  # python3 audio.py ovoz.wav mix.wav

SR = 48000
DUR = 1248 / 30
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
def ripping(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 1800) * (0.4 + 0.6 * (np.mod(t * 90, 1) < 0.4)) * np.minimum(1, t / 0.02) * np.exp(-t * 5)).astype(np.float32)
def bubble(f0=400): return slide(0.09, f0, f0 * 2.1)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
# mood by section: 0 bright, 1 tense (economists, washing disaster), 2 silence for the punch line
def mood(fr): return 2 if 590 <= fr < 612 or 783 <= fr < 800 else 1 if 252 <= fr < 490 or 750 <= fr < 910 else 0
BR = [(43, [59, 62, 67]), (48, [60, 64, 67]), (45, [60, 64, 69]), (50, [62, 66, 69])]; TE = [(40, [59, 64, 67]), (45, [60, 64, 69]), (40, [59, 64, 67]), (47, [59, 63, 66])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; m = mood(fr)
    if m == 2: continue
    prog = (TE if m else BR)[(b // 4) % 4]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.38, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.6 if m else 1))
    for k in ((0.5,) if m else (0.25, 0.5, 0.75)): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12), 0.18, 0.6), t + k * beat, 0.12)
SHOTS = [39, 76, 127, 157, 206, 252, 305, 354, 401, 490, 517, 561, 597, 638, 690, 750, 805, 854, 910, 964, 1017, 1060, 1087, 1139, 1168, 1200]
for f in SHOTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
place(sfx, ripping(0.4), 0, 0.9); place(sfx, thunk(90, 0.4), 0, 0.8); place(sfx, snap(), F(9), 0.6); place(sfx, cheer(1.0), F(10), 0.3)
for f in range(41, 76, 6): place(sfx, thunk(120, 0.15), F(f), 0.4); place(sfx, whoosh(0.18), F(f + 3), 0.3)
place(sfx, scrape(0.35), F(78), 0.5); place(sfx, creak(0.35, 120), F(86), 0.4); place(sfx, crash(0.5), F(95), 0.5); place(sfx, pop(), F(98), 0.7); place(sfx, thunk(70, 0.45), F(118), 1.2)
for f in range(128, 157, 3): place(sfx, tick(f), F(f), 0.3)
place(sfx, pop(), F(158), 0.9); place(sfx, dink(1047), F(159), 0.3); place(sfx, pop(), F(183), 0.9); place(sfx, dink(1319), F(184), 0.3); place(sfx, slide(0.5, 500, 1000), F(192), 0.2)
place(sfx, thunk(65, 0.5), F(211), 1.4); place(sfx, ting(), F(220), 0.45); place(sfx, cheer(0.9), F(226), 0.3)
for f in (283, 296): place(sfx, thunk(80, 0.35), F(f), 1.2); place(sfx, crash(0.25), F(f), 0.25)
place(sfx, slide(0.35, 900, 350), F(318), 0.2); place(sfx, thunk(75, 0.4), F(329), 1.0); place(sfx, creak(0.3, 150), F(331), 0.35); place(sfx, dink(700), F(344), 0.25)
for i in range(3): place(sfx, dink(1500 + 100 * i, 0.2), F(346 + i * 5), 0.25)
for i in range(46): place(sfx, dink(900 + 28 * i, 0.16), F(361 + i * 0.75), 0.13)
for f in range(404, 488, 4): place(sfx, dink(1300 + (f * 37) % 500, 0.18), F(f), 0.13)
for f in range(402, 488, 7): place(sfx, thunk(110, 0.14), F(f), 0.3)
place(sfx, slide(1.4, 250, 1100), F(404), 0.16); place(sfx, crash(0.6), F(446), 0.45); place(sfx, bell(0.8), F(448), 0.35); place(sfx, thunk(70, 0.4), F(462), 0.9)
place(sfx, laugh(0.6, 260), F(500), 0.4); place(sfx, ting(), F(519), 0.4)
for f in range(524, 558, 8): place(sfx, squeak(0.12, 700, 1000), F(f), 0.12)
place(sfx, laugh(1.2, 240), F(562), 0.5); place(sfx, laugh(1.1, 330), F(566), 0.35); place(sfx, slide(0.7, 500, 200), F(574), 0.22)
place(sfx, thunk(60, 0.5), F(602), 0.9); steps(599, 616, 6, 0.3); place(sfx, ting(), F(618), 0.3)
place(sfx, creak(0.5, 170), F(640), 0.45); place(sfx, ripping(0.35), F(654), 1.0); place(sfx, thunk(85, 0.3), F(655), 0.7); place(sfx, dink(1047), F(668), 0.3); place(sfx, ting(), F(674), 0.6); place(sfx, cheer(0.5), F(674), 0.25)
place(sfx, pop(), F(704), 0.5); 
for f in range(714, 738, 5): place(sfx, squeak(0.1, 400, 600), F(f), 0.18); place(sfx, thunk(150, 0.12), F(f), 0.4)
for f in (753, 764, 775): place(sfx, whoosh(0.2), F(f), 0.5); place(sfx, crunch(), F(f + 4), 0.7)
place(sfx, ripping(0.45), F(783), 1.1); place(sfx, slide(0.45, 420, 160), F(790), 0.3)
place(sfx, whoosh(0.4), F(815), 0.5); place(sfx, splash(0.5), F(829), 0.5); place(sfx, thunk(80, 0.3), F(834), 0.8); place(sfx, water(1.1), F(835), 0.7); place(sfx, rumble(1.0), F(836), 0.5)
place(sfx, bell(0.25), F(860), 0.3); place(sfx, thunk(80, 0.3), F(868), 0.9); place(sfx, splash(0.9), F(870), 0.7)
for i in range(8): place(sfx, bubble(140 + 30 * (i % 3)), F(872 + i * 4), 0.4)
place(sfx, slide(0.6, 380, 150), F(886), 0.28)
place(sfx, ting(), F(911), 0.6); place(sfx, brass([midi(55), midi(59), midi(62), midi(67)], 0.9), F(911), 0.35)
for i in range(8): place(sfx, pop(), F(921 + i * 1.5), 0.35)
for i in range(18): place(sfx, whoosh(0.09), F(967 + i * 2), 0.35); place(sfx, tick(i), F(967 + i * 2), 0.2)
place(sfx, snap(), F(1004), 0.5); place(sfx, ting(), F(1005), 0.45)
place(sfx, water(1.35), F(1017), 0.7)
for i in range(10): place(sfx, bubble(350 + 60 * (i * 3 % 5)), F(1019 + i * 4), 0.3)
place(sfx, whoosh(0.3), F(1063), 0.5); place(sfx, ting(), F(1068), 0.45)
for i in range(7): place(sfx, pop(), F(1108 + i * 2), 0.4)
place(sfx, creak(0.2, 200), F(1141), 0.25); place(sfx, ting(), F(1149), 0.45)
place(sfx, crunch(), F(1169), 0.8); place(sfx, crunch(), F(1173), 0.7); place(sfx, thunk(90, 0.35), F(1187), 1.1); place(sfx, whoosh(0.4), F(1188), 0.9)
for f in (1204, 1226): place(sfx, wobble(0.4, 220, 420), F(f), 0.35); place(sfx, squeak(0.2, 300, 700), F(f), 0.15)
place(sfx, cheer(1.0), F(1214), 0.22); place(sfx, ting(), F(1230), 0.4); place(sfx, brass([midi(55), midi(59), midi(62), midi(67)], 0.55), DUR - 0.6, 0.35)
voice = load_voice()
# the voice stays exactly as recorded (0 dB, no processing)
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = np.tanh((music * duck * 0.62 + sfx * (0.5 + 0.5 * duck) * 0.24) * 1.0)
w = int(0.006 * SR); room = 0.97 - np.abs(voice); need = np.minimum(1, np.maximum(room, 0) / np.maximum(np.abs(bed), 1e-6))  # peak-safe gain for the bed only
pad_ = np.pad(need, (w, w), "edge"); need = np.lib.stride_tricks.sliding_window_view(pad_, 2 * w + 1)[:N].min(1); need = np.minimum(need, np.convolve(need, np.ones(w) / w, "same")); bed = bed * need
if len(sys.argv) > 3: voice = voice * 0
mix = voice + bed
fade = int(0.05 * SR); mix[-fade:] = voice[-fade:] + (mix[-fade:] - voice[-fade:]) * np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
