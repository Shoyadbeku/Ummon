"""Synthesized music bed + SFX for "Tez yordam", mixed under the narration."""
import os, numpy as np, subprocess, wave

SR = 48000
DUR = 1119 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.environ["VOICE"], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def siren_snd(d, f0=650, f1=950, rate=1.6):
    n = int(d * SR); t = np.arange(n) / SR; f = np.where(np.mod(t * rate, 1) < 0.5, f1, f0).astype(np.float32); f = np.convolve(f, np.ones(600) / 600, "same")
    ph = 2 * np.pi * np.cumsum(f) / SR; return lp_fast((np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)).astype(np.float32), 2200) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15).clip(0)
def screech(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; f = 1500 - 500 * t / d + 60 * np.sin(2 * np.pi * 31 * t)
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + hp_fast(noise(d), 1500) * 0.25) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def engine(d, f0=62, f1=74):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d; s = np.mod(np.cumsum(f) / SR, 1) * 2 - 1
    return (lp_fast((s + 0.6 * noise(d)[:n]).astype(np.float32), 420) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.12)).astype(np.float32)
def horn_snd(d=0.3, f=(392, 494)):
    n = int(d * SR); t = np.arange(n) / SR; return lp_fast(sum(np.sign(np.sin(2 * np.pi * q * t)) for q in f).astype(np.float32), 2400) * 0.3 * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)
def shine(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k, m in enumerate((84, 88, 91, 96, 100)): i = int(k * 0.05 * SR); s[i:] += (np.sin(2 * np.pi * midi(m) * t[: n - i]) * np.exp(-t[: n - i] * 5)).astype(np.float32)
    return s * 0.4
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 518 <= fr < 552 or 606 <= fr < 624: continue
    soft = 394 <= fr < 456 or 766 <= fr < 909; hot = fr >= 909 or fr < 34 or 670 <= fr < 766
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 12)), 0.32, 0.45), t, 0.36); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.2) * (0.45 if soft else 1))
    if hot: place(music, tick(b), t + beat / 2, 0.06); place(music, pluck(midi(prog[0]), 0.16, 0.45), t + beat / 2, 0.22)
    for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12), 0.15, 0.55), t + k * beat, 0.11 if soft else 0.14)
CUTS = [34, 70, 127, 212, 253, 300, 350, 394, 456, 489, 518, 566, 606, 670, 718, 766, 791, 823, 863, 909, 956, 1018, 1057]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.17, 0.42)
# hook
place(sfx, siren_snd(1.05), 0, 0.30); place(sfx, screech(0.55), F(3), 0.38); place(sfx, engine(0.5, 90, 60), 0, 0.5); place(sfx, thunk(70, 0.4), F(13), 1.1)
# workshop
place(sfx, pop(), F(50), 0.4)
for i in range(9): place(sfx, pop(), F(75 + i * 5), 0.45); place(sfx, dink(523 * 2 ** (i * 2 / 12), 0.25), F(76 + i * 5), 0.14)
for i in range(5): place(sfx, scrape(0.22), F(74 + i * 10), 0.12)
for i in range(9): place(sfx, whoosh(0.28), F(138 + i * 6.5), 0.35); place(sfx, dink(1175 * 2 ** (-i * 2 / 12), 0.25), F(154 + i * 6.5), 0.16)
place(sfx, ting(), F(208), 0.35); place(sfx, creak(0.45, 170), F(219), 0.35); place(sfx, shine(), F(235), 0.35)
for i in range(4): place(sfx, horn_snd(0.13, (330, 415)), F(256 + i * 9), 0.22)
place(sfx, thunk(90, 0.3), F(276), 0.7)
# crowd
steps(300, 344, 4, 0.22)
for f in (302, 308, 324, 330, 336): place(sfx, pop(), F(f), 0.35)
place(sfx, slide(0.3, 350, 700), F(341), 0.22); place(sfx, laugh(1.4, 230), F(351), 0.45); place(sfx, laugh(1.3, 330), F(354), 0.35); place(sfx, laugh(1.2, 420), F(358), 0.25); place(sfx, thunk(110, 0.25), F(352), 0.6)
for f in (396, 402, 412, 418): place(sfx, pop(), F(f), 0.5); place(sfx, dink(300, 0.2), F(f), 0.25)
place(sfx, slide(0.7, 420, 210), F(430), 0.25); place(sfx, sting()[: int(0.9 * SR)] * np.linspace(1, 0, int(0.9 * SR)), F(457), 0.35); place(sfx, wobble(0.7, 500, 700), F(472), 0.18)
place(sfx, slide(0.24, 1300, 500), F(494), 0.25); place(sfx, thunk(120, 0.3), F(502), 1.2); place(sfx, dink(880, 0.6), F(502), 0.55); place(sfx, dink(1320, 0.5), F(502), 0.35); place(sfx, laugh(0.7, 300), F(504), 0.35)
# not a mistake / clever
place(sfx, thunk(62, 0.5), F(519), 1.2)
for f in (560, 573, 585): place(sfx, thunk(100, 0.3), F(f + 7), 0.8)
place(sfx, horn_snd(0.14), F(580), 0.22); place(sfx, horn_snd(0.2, (440, 554)), F(592), 0.22)
place(sfx, creak(0.4, 120), F(608), 0.3)
for i in range(6): place(sfx, tick(i), F(609 + i * 3), 0.16)
place(sfx, snap(), F(627), 0.4); place(sfx, shine(1.1), F(627), 0.6); place(sfx, cheer(1.1), F(636), 0.3)
# road
place(sfx, engine(1.7, 58, 64), F(670), 0.32); place(sfx, siren_snd(1.6), F(670), 0.05); place(sfx, engine(1.6, 60, 96), F(718), 0.42)
s = siren_snd(1.6); place(sfx, s * np.linspace(0.25, 1, len(s)), F(718), 0.24); place(sfx, siren_snd(1.85), F(766), 0.09); place(sfx, slide(0.22, 420, 850), F(776), 0.3); place(sfx, ting(), F(781), 0.2); place(sfx, engine(1.05, 58, 60), F(791), 0.2); place(sfx, whoosh(0.7), F(800), 0.4)
place(sfx, shine(), F(828), 0.3); place(sfx, shine(), F(866), 0.4)
for i in range(9): place(sfx, dink(784 * 2 ** (i * 2 / 12), 0.22), F(869 + i * 3.6), 0.12)
place(sfx, engine(1.55, 78, 90), F(909), 0.36); place(sfx, siren_snd(1.55), F(909), 0.16)
for i in range(9): place(sfx, pop(), F(914 + i * 4.2), 0.35)
place(sfx, engine(2.0, 58, 60), F(956), 0.18); place(sfx, siren_snd(2.0), F(956), 0.07)
for i in range(9): place(sfx, dink(659 * 2 ** (i * 2 / 12), 0.28), F(972 + i * 4.6), 0.2)
place(sfx, ting(), F(1012), 0.4); place(sfx, shine(), F(1020), 0.4); place(sfx, pop(), F(1034), 0.5)
for i in range(6): place(sfx, tick(i), F(1058 + i * 5), 0.2)
place(sfx, screech(0.45), F(1068), 0.2); place(sfx, engine(2.0, 60, 105), F(1057), 0.42); s = siren_snd(2.05); place(sfx, s * np.linspace(0.3, 1, len(s)) ** 1.5, F(1057), 0.32); place(sfx, whoosh(0.7), F(1098), 0.9)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = (music * duck * 1.05 + sfx * (0.35 + 0.65 * duck) * 0.55) * 0.66  # about 3.6 dB lower: the voice leads
mix = voice + bed
mix *= 0.95 / max(np.abs(mix).max(), 1e-6)  # plain gain only: the narration is never compressed here
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
# note: write stereo before yakunla.sh (pan=stereo|c0=c0|c1=c0), otherwise ffmpeg drops the level by 3 dB
with wave.open(os.environ["OUT"], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)

if os.environ.get("CHECK"):  # how far the narration sits above music + effects while it speaks
    on = ve > ve.max() * 0.12
    for a in range(0, int(DUR), 3):
        m = np.zeros(N, bool); m[a * SR:(a + 3) * SR] = True; m &= on
        if m.sum() > 1000: print(a, "voice-bed dB", round(20 * np.log10(np.sqrt((voice[m] ** 2).mean()) / np.sqrt((bed[m] ** 2).mean())), 1), end=" | ")
