"""Synthesized music bed + SFX for "Katta aravacha", mixed under the untouched voice-over. usage: python3 audio.py voice.wav mix_raw.wav"""
import sys
import numpy as np, subprocess, wave

SR = 48000
DUR = 1109 / 30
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
def clang(f0=520, d=0.5):  # metal cart hit: inharmonic partials + rattle
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2*np.pi*f0*k*t + k) * np.exp(-t*(7+3*k)) / (1+0.4*i) for i, k in enumerate((1, 1.51, 2.27, 3.13, 4.41)))
    return (s * 0.35 + hp_fast(noise(d), 2500) * np.exp(-t*22) * 0.5 + np.pad(thunk(110, 0.3), (0, n))[:n] * 0.6).astype(np.float32)
def rattle(d):  # small wheels on tiles
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 4200), 900) * (np.mod(t*17, 1) < 0.35) * np.minimum(1, t/0.08) * np.minimum(1, (d-t)/0.15)).astype(np.float32)
def flutter(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(noise(d), 1800) * (0.5+0.5*np.sin(2*np.pi*24*t))**3 * np.sin(np.pi*t/d)).astype(np.float32)
def printer(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 1400) * (np.mod(t*26, 1) < 0.4) * 0.6 + np.sin(2*np.pi*620*t) * (np.mod(t*13, 1) < 0.5) * 0.08).astype(np.float32)

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
CH = [(41, [57, 60, 65]), (46, [58, 62, 65]), (38, [57, 62, 65]), (48, [55, 60, 64])]  # F Bb Dm C, bouncy off-beat
SNEAK = [(38, [57, 62, 65]), (37, [57, 61, 64])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 543 <= fr < 557: continue
    sneaky = 224 <= fr < 344 or 906 <= fr < 1030
    root, ch = SNEAK[(b // 4) % 2] if sneaky else CH[(b // 4) % 4]
    place(music, pluck(midi(root + (0 if b % 2 == 0 else 7)), 0.32, 0.45), t, 0.42)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.17) * (0.55 if sneaky else 1))
    for n_ in ch: place(music, pluck(midi(n_ + 12), 0.14, 0.55), t + beat / 2, 0.07)
    if not sneaky: place(music, pluck(midi(ch[(b * 2) % 3] + 24), 0.2, 0.3), t + beat * (0.25 if b % 4 == 3 else 0.75), 0.07)
CUTS = [44, 100, 157, 224, 274, 305, 344, 392, 444, 513, 557, 605, 653, 700, 757, 829, 876, 906, 988, 1030]
for f in CUTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, whoosh(0.6), 0, 1.0); place(sfx, clang(430), 0, 0.5); place(sfx, laugh(0.8, 210), F(2), 0.25)
for f, g in ((20, 0.8), (37, 0.8), (54, 0.7), (64, 0.7), (72, 0.75), (82, 1.1)): place(sfx, clang(380 + (f * 37) % 260), F(f), g)
for f in (5, 13, 23, 31): place(sfx, whoosh(0.4), F(f), 0.6)
place(sfx, crash(1.0), F(82), 0.5); place(sfx, dink(1300), F(94), 0.2)
place(sfx, slide(0.32, 1100, 300), F(120), 0.3); place(sfx, thunk(60, 0.5), F(131), 1.4); place(sfx, clang(300, 0.7), F(131), 0.9); place(sfx, pop(), F(136), 0.4)
place(sfx, rattle(2.1), F(158), 0.22); place(sfx, ting(), F(200), 0.45); place(sfx, cheer(0.9), F(200), 0.35)
for f in (230, 241, 252, 263): place(sfx, thunk(95, 0.3), F(f), 1.0)
place(sfx, laugh(0.7, 130), F(236), 0.18)
place(sfx, rattle(1.6), F(275), 0.25); place(sfx, squeak(0.3, 900, 1300), F(300), 0.2); place(sfx, scrape(0.4), F(313), 0.4)
place(sfx, clang(260, 0.8), F(325), 1.2); place(sfx, thunk(65, 0.4), F(325), 1.2)
for k in range(8): place(sfx, thunk(150 + 30 * (k % 4), 0.2), F(333 + k * 1.6), 0.45)
place(sfx, creak(0.4, 160), F(330), 0.35)
for f in (359, 370): place(sfx, thunk(170, 0.25), F(f), 0.7); place(sfx, dink(900, 0.35), F(f), 0.2)
place(sfx, slide(0.3, 420, 260), F(378), 0.25)
for f in (394, 402, 410): place(sfx, squeak(0.22, 700, 1000), F(f), 0.3)
place(sfx, slide(0.5, 400, 1200), F(417), 0.3); place(sfx, rattle(0.9), F(417), 0.35)
for i in range(30): place(sfx, thunk(90 + (i * 41) % 80, 0.2), F(454 + i * 1.7), 0.42)
place(sfx, thunk(60, 0.4), F(478), 0.8); place(sfx, laugh(1.3, 300), F(514), 0.32); place(sfx, laugh(1.2, 220), F(519), 0.32); place(sfx, laugh(1.1, 380), F(524), 0.2)
place(sfx, wobble(1.5, 500, 1100), F(558), 0.16)
for i, f in enumerate(range(558, 604, 4)): place(sfx, tick(i), F(f), 0.35)
place(sfx, rattle(1.4), F(560), 0.12)
place(sfx, ting(), F(604), 0.4); place(sfx, printer(1.4), F(606), 0.3); place(sfx, slide(0.35, 350, 750), F(628), 0.25)
for i in range(10): place(sfx, dink(1500 + 40 * i, 0.15), F(653 + i * 0.7), 0.14)
for i in range(4): place(sfx, dink(784 * 2 ** (i * 3 / 12), 0.4), F(667 + i * 5), 0.4); place(sfx, pop(), F(667 + i * 5), 0.5)
for i in range(14): place(sfx, dink(2000 + (i * 317) % 900, 0.18), F(681 + i * 1.3), 0.12)
place(sfx, cheer(0.8), F(676), 0.35)
place(sfx, rattle(0.45), F(700), 0.3); place(sfx, pop(), F(728), 0.8); place(sfx, ting(), F(728), 0.55)
place(sfx, rattle(0.6), F(758), 0.15)
for i, f in enumerate((784, 792, 803, 813)): place(sfx, thunk(150 + 20 * i, 0.22), F(f), 0.8); place(sfx, dink(660 * 2 ** (i * 2 / 12), 0.3), F(f), 0.25)
place(sfx, ting(), F(846), 0.35); place(sfx, pop(), F(846), 0.5); place(sfx, rattle(0.9), F(877), 0.25); place(sfx, bell(0.35), F(898), 0.2)
for i, f in enumerate((912, 918, 924, 930)): place(sfx, thunk(80, 0.45), F(f), 0.7); place(sfx, clang(500, 0.3), F(f), 0.18)
place(sfx, flutter(1.0), F(958), 0.5); place(sfx, slide(0.5, 500, 200), F(972), 0.22)
place(sfx, wobble(1.35, 300, 900), F(989), 0.3)
for i in range(38): place(sfx, thunk(130 + (i * 37) % 110, 0.16), F(1034 + i * 1.45), 0.4)
place(sfx, slide(0.3, 1300, 450), F(1084), 0.25); place(sfx, thunk(62, 0.45), F(1093), 1.3); place(sfx, clang(330, 0.5), F(1093), 0.5); place(sfx, ting(), F(1096), 0.4)
place(sfx, brass([midi(53), midi(57), midi(60), midi(65)], 0.55), F(1092), 0.3)
voice = load_voice()  # stays untouched: only one constant gain, no compression or saturation
ve = np.convolve(np.abs(voice), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same"); talk = np.clip(ve / (np.percentile(ve, 90) * 0.35), 0, 1)
rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
vr = rms(voice[talk > 0.9])
music *= vr * 10 ** (-19 / 20) / rms(music); sfx = np.tanh(sfx * 1.1) ; sfx *= vr * 10 ** (-15.5 / 20) / rms(sfx)
sfx = np.clip(sfx, -vr * 1.5, vr * 1.5)
bed = music * (1.9 - 0.9 * talk) + sfx * (1.5 - 0.5 * talk)
fade = int(0.08 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
print("bed vs voice, dB:", round(20 * np.log10(rms(bed[talk > 0.9]) / vr), 1))
mix = voice + bed
mix *= 0.93 / np.abs(mix).max()
pcm = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
