"""Synthesized music bed + SFX for "Tish cho'tkasi", mixed under the narrator's voice (untouched, full length)."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1106 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/ovoz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def boing(d=0.5, f0=180):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.5 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 6)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.7).astype(np.float32)
def scrub(d=0.16):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 6500), 2200) * np.sin(np.pi * t / d) ** 2 * 0.5).astype(np.float32)
def squelch(f0=300):
    n = int(0.2 * SR); t = np.arange(n) / SR; f = f0 * (1 + 1.4 * np.exp(-t * 20)) + 60 * np.sin(2 * np.pi * 24 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.01) * np.exp(-t * 16) * 0.8).astype(np.float32)
def paper():
    return (hp_fast(noise(0.14), 1800) * np.exp(-np.arange(int(0.14 * SR)) / SR * 22) * 0.6).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(50, [66, 69, 74]), (47, [62, 66, 71]), (43, [62, 67, 71]), (45, [61, 64, 69])][(b // 4) % 4]
    if 496 <= fr < 541: continue
    dark = 729 <= fr < 868; spy = fr >= 1020; soft = 541 <= fr < 608; tr = -3 if dark or spy else 0
    if spy: # tiptoe bass line for the secret timer
        place(music, pluck(midi([38, 38, 41, 43][b % 4] + 0), 0.4, 0.45), t, 0.42); place(music, pluck(midi([62, 65, 68, 67][b % 4]), 0.18, 0.6), t + beat / 2, 0.14); place(music, drum("snare"), t + beat / 2, 0.07); continue
    place(music, pluck(midi(prog[0] + tr - (12 if dark else 0) + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.5 if soft else 1))
    for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12 + tr), 0.16, 0.6), t + k * beat, 0.10)
pad(496/30, 541/30, [midi(50), midi(57), midi(62)], 0.10); pad(541/30, 608/30, [midi(62), midi(66), midi(69), midi(74)], 0.07, 1500)
SHOTS = [44, 113, 178, 218, 296, 392, 419, 456, 496, 541, 608, 658, 729, 783, 824, 868, 951, 1020]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.26, 0.42)
place(sfx, whoosh(0.7), 0, 1.1); place(sfx, thunk(70, 0.5), F(13), 1.3); place(sfx, boing(0.7, 150), F(14), 0.5); place(sfx, ting(), F(16), 0.3)
place(sfx, rumble(1.6), F(20), 0.25)
place(sfx, squeak(0.4, 900, 1200), F(44), 0.12); place(sfx, slide(0.3, 900, 350), F(57), 0.3); place(sfx, thunk(110, 0.25), F(66), 0.8)
for i in range(9): place(sfx, squelch(260 + 45 * i), F(68 + i * 2.5), 0.38)
place(sfx, slide(0.3, 350, 900), F(92), 0.25); place(sfx, ting(), F(98), 0.3)
for i, f in enumerate((116, 128, 140)): place(sfx, paper(), F(f), 0.8); place(sfx, dink(700 + 130 * i, 0.4), F(f), 0.3)
place(sfx, wobble(1.2, 1100, 420), F(134), 0.18); place(sfx, ting(), F(172), 0.25)
place(sfx, brass([midi(50), midi(62), midi(69)], 0.35), F(180), 0.25); steps(184, 216, 6, 0.25)
for f in (190, 203): place(sfx, thunk(240, 0.15), F(f), 0.3)
place(sfx, wobble(1.0, 700, 380), F(224), 0.12); place(sfx, sting(), F(254), 0.55); place(sfx, crash(0.7), F(255), 0.25)
for i in range(8): place(sfx, paper(), F(256 + i * 4), 0.35)
for f in (254, 269, 284): place(sfx, boing(0.3, 240), F(f), 0.25)
place(sfx, wobble(0.9, 1000, 400), F(318), 0.18); place(sfx, slide(0.35, 330, 720), F(323), 0.25); place(sfx, slide(0.3, 260, 170), F(373), 0.4)
place(sfx, whoosh(0.4), F(399), 0.8); place(sfx, crash(0.5), F(411), 0.4); place(sfx, bell(0.25), F(412), 0.2)
steps(428, 455, 4, 0.25); place(sfx, slide(0.35, 420, 300), F(424), 0.25); place(sfx, slide(0.45, 320, 190), F(438), 0.25)
place(sfx, laugh(1.3, 270), F(457), 0.5); place(sfx, laugh(1.2, 190), F(461), 0.45); place(sfx, laugh(1.1, 340), F(464), 0.35)
place(sfx, thunk(60, 0.6), F(497), 1.2); place(sfx, ting(), F(523), 0.4)
place(sfx, pop(), F(541), 0.8); place(sfx, ting(), F(550), 0.4)
for i in range(4): place(sfx, thunk(65, 0.25), F(552 + i * 15), 0.7); place(sfx, thunk(58, 0.25), F(556 + i * 15), 0.5)
for f in (560, 565, 570): place(sfx, pop(), F(f), 0.5)
place(sfx, cheer(1.3), F(566), 0.3)
for f in np.arange(609, 727, 5.7): place(sfx, scrub(), F(f), 0.42 if f < 658 else 0.3)
for i in range(12): place(sfx, paper(), F(660 + i * 5), 0.5); place(sfx, tick(i), F(660 + i * 5), 0.25)
for f in (673, 688, 703): place(sfx, whoosh(0.25), F(f) - 0.1, 0.5)
for i, f in enumerate((742, 749, 756)): place(sfx, paper(), F(f), 0.8); place(sfx, dink(560 - 60 * i, 0.4), F(f), 0.3)
place(sfx, creak(0.7, 110), F(746), 0.35); place(sfx, whoosh(0.8), F(770), 1.0)
for i, d in enumerate((0, 5, 10, 15, 19, 23, 27, 30)): place(sfx, squelch(220 + 60 * ((i * 3) % 5)), F(783 + d), 0.55)
place(sfx, laugh(1.0, 420), F(797), 0.3)
for f in np.arange(825, 867, 7.5): place(sfx, scrub(0.22), F(f), 0.55)
place(sfx, laugh(0.9, 460), F(838), 0.28); place(sfx, squelch(200), F(850), 0.4)
place(sfx, ting(), F(890), 0.25); place(sfx, wobble(1.3, 1100, 500), F(901), 0.16); place(sfx, dink(1300, 0.5), F(943), 0.3)
place(sfx, whoosh(0.4), F(971), 0.8); place(sfx, crash(0.4), F(983), 0.35); place(sfx, pop(), F(990), 0.7); place(sfx, ting(), F(992), 0.55); place(sfx, cheer(0.8), F(992), 0.2)
place(sfx, pop(), F(1048), 0.8); place(sfx, thunk(80, 0.4), F(1056), 1.0)
for i, f in enumerate(range(1024, 1076, 5)): place(sfx, tick(i), F(f), 0.35 if f < 1056 else 0.5)
place(sfx, bell(0.75), F(1076), 0.42); place(sfx, ting(), F(1098), 0.4)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
vs = np.convolve(ve, np.ones(int(0.14 * SR)) / int(0.14 * SR), "same"); sd = 1 - 0.68 * np.clip(vs / max(ve.max() * 0.16, 1e-6), 0, 1)
bed = music * duck * 0.72 + sfx * sd * 0.46
bed = np.tanh(bed / 0.42) * 0.42  # only the bed is limited; the voice stays linear
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed
mix *= 0.98 / np.abs(mix).max()
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
