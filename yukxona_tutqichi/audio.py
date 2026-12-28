"""Synthesized music bed + SFX for the "Yukxona tutqichi" short. usage: audio.py voice.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1218 / 30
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
def heartbeat():
    return np.concatenate([thunk(62, 0.2), np.zeros(int(0.06 * SR), np.float32), thunk(52, 0.28)])
def hiss(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 3500) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.2) * 0.25).astype(np.float32)
def lid_shut(at):
    place(sfx, whoosh(0.3), F(at) - 0.25, 0.7); place(sfx, thunk(70, 0.45), F(at), 1.3); place(sfx, dink(420, 0.2), F(at) + 0.02, 0.25)
def lid_open(at):
    place(sfx, dink(700, 0.15), F(at), 0.35); place(sfx, slide(0.3, 260, 620), F(at), 0.3); place(sfx, thunk(120, 0.25), F(at) + 0.28, 0.6)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
DARK = [(109, 194), (588, 640), (679, 712), (779, 948)]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [64, 67, 72]), (41, [60, 65, 69]), (48, [64, 67, 72]), (43, [62, 67, 71])][(b // 4) % 4]
    if 922 <= fr < 948 or 533 <= fr < 545: continue
    dark = any(a <= fr < c for a, c in DARK); g = 0.5 if dark else 1
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7) - (5 if dark else 0)), 0.38, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * g)
    for k in ((0.5,) if dark else (0.0, 0.5, 0.75)): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (0 if dark else 12)), 0.18, 0.6), t + k * beat, 0.12)
pad(F(779), F(922), [midi(45), midi(52), midi(56)], 0.12); pad(F(922), F(1013), [midi(45), midi(52), midi(60)], 0.13)
SHOTS = [56, 118, 194, 240, 272, 310, 339, 375, 439, 485, 533, 588, 640, 679, 712, 779, 866, 898, 922, 948, 1013, 1105, 1164]
for f in SHOTS: place(sfx, whoosh(0.42), F(f) - 0.17, 0.45)
# hook: the inventor bursts out of the trunk; welding sparks in the plant
place(sfx, crash(0.7), 0, 0.4); place(sfx, slide(0.45, 260, 900), 0, 0.45); place(sfx, cheer(1.4), F(2), 0.4); place(sfx, thunk(100, 0.3), F(20), 0.8)
for f in (9, 27, 41, 199, 226, 252): place(sfx, crunch(), F(f), 0.25)
place(sfx, creak(0.35, 130), F(97), 0.35); lid_shut(109)
place(sfx, wobble(0.8, 300, 700), F(142), 0.3); place(sfx, ting(), F(147), 0.6); place(sfx, pop(), F(161), 0.4)
place(sfx, bell(0.35), F(199), 0.35); place(sfx, thunk(130, 0.3), F(208), 0.9); place(sfx, ting(), F(210), 0.35)
for k in range(3): place(sfx, pop(), F(241 + k * 6), 0.5); place(sfx, squeak(0.14, 700, 1000), F(273 + k * 5), 0.25)
place(sfx, slide(0.5, 300, 800), F(311), 0.35)
for f in (382, 412): place(sfx, slide(0.28, 900, 300), F(f) - 0.28, 0.3); place(sfx, thunk(85, 0.4), F(f), 1.2)
place(sfx, squeak(0.3, 380, 700), F(456), 0.4); lid_open(466); place(sfx, laugh(0.5, 420), F(471), 0.35)
place(sfx, laugh(0.9, 200), F(507), 0.45); place(sfx, laugh(0.8, 300), F(510), 0.35)
place(sfx, sting(), F(533), 0.4); place(sfx, ting(), F(538), 0.4)
steps(588, 604, 5, 0.3); place(sfx, slide(0.5, 700, 350), F(596), 0.2); lid_shut(632)
place(sfx, slide(0.4, 300, 900), F(640), 0.35); place(sfx, thunk(110, 0.25), F(652), 0.6); place(sfx, laugh(0.4, 480), F(655), 0.25); lid_shut(668)
place(sfx, ting(), F(690), 0.35)
steps(714, 776, 9, 0.18); place(sfx, pop(), F(734), 0.6); place(sfx, ting(), F(736), 0.25)
for f in (800, 812, 824, 836): place(sfx, thunk(75, 0.35), F(f), 1.2); place(sfx, creak(0.2, 110), F(f) + 0.05, 0.25)
place(sfx, slide(0.6, 420, 180), F(842), 0.25)
place(sfx, hiss(1.8), F(866), 0.5); place(sfx, slide(1.2, 300, 1200), F(868), 0.14)
for f in (898, 910): place(sfx, heartbeat(), F(f), 0.9)
place(sfx, dink(440, 1.4), F(922), 0.3); place(sfx, dink(330, 1.4), F(934), 0.3)
place(sfx, wobble(0.9, 400, 800), F(960), 0.18); place(sfx, ting(), F(984), 0.3)
place(sfx, squeak(0.3, 300, 600), F(1026), 0.45); place(sfx, dink(900, 0.2), F(1035), 0.5); place(sfx, thunk(160, 0.2), F(1036), 0.8)
place(sfx, slide(0.35, 300, 1000), F(1050), 0.35); lid_open(1062); place(sfx, crash(0.5), F(1064), 0.25); place(sfx, cheer(1.4), F(1066), 0.55); place(sfx, thunk(120, 0.25), F(1084), 0.6)
for i, d in enumerate((0, 5, 9, 14, 18, 23, 28, 33, 37)): place(sfx, thunk(140 + i * 8, 0.18), F(1110 + d), 0.6); place(sfx, dink(523 * 2 ** (i * 2 / 12), 0.35), F(1112 + d), 0.28)
place(sfx, cheer(1.7), F(1166), 0.45); place(sfx, pop(), F(1194), 0.5); place(sfx, ting(), F(1194), 0.45); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.8), DUR - 0.85, 0.35)
voice = load_voice()
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 0.44 + sfx * (0.35 + 0.65 * duck) * 0.27
mix *= 0.89 / np.abs(mix).max()  # one constant gain: the voice itself is never compressed or reshaped
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
