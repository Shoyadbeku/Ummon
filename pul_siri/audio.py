"""Synthesized music bed + SFX for "Pul siri". Usage: python3 audio.py voice.wav mix.wav
The voice is only scaled by one constant gain: no compression, EQ, or timing change."""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1146 / 30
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
def scribble(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 5200), 1800) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.sin(np.pi * t / d) ** 0.5 * 0.7).astype(np.float32)
def flutter(d=0.5, r=24):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 4200), 900) * (np.mod(t * r, 1) < 0.4) * np.sin(np.pi * t / d) * 0.8).astype(np.float32)
def motor(d, f0=95, f1=None):
    n = int(d * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1 or f0, n)
    return (lp_fast((np.mod(np.cumsum(f) / SR, 1) * 2 - 1).astype(np.float32), 900) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.08) * 0.5).astype(np.float32)
def alarm(d):
    n = int(d * SR); t = np.arange(n) / SR; f = np.where(np.mod(t * 2.4, 1) < 0.5, 740, 560)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 1800) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.1) * 0.25).astype(np.float32)
def buzzer(d=0.4):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(np.sign(np.sin(2 * np.pi * 145 * t)).astype(np.float32), 1100) * np.minimum(1, (d - t) / 0.05) * 0.5).astype(np.float32)

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G: curious / mystery feel
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; root, ch = prog[(b // 4) % 4]
    if 716 <= fr < 742 or 1106 <= fr < 1114: continue          # music stops when the machine stops / before the slam
    quiet = 179 <= fr < 211 or 529 <= fr < 572; k = 0.55 if quiet else 1
    place(music, pluck(midi(root - (0 if b % 2 == 0 else 5)), 0.4, 0.4), t, 0.36 * k)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.38 if b % 2 == 0 else 0.16) * k)
    for q in range(4): place(music, pluck(midi(ch[(b + q) % 3] + (12 if q % 2 == 0 else 24)), 0.18, 0.55), t + q * beat / 4, 0.085 * k)
    if b % 4 == 0: pad(t, min(t + 4 * beat, DUR), [midi(m) for m in ch], 0.05 * k)
for f in [55, 135, 179, 211, 248, 311, 339, 386, 460, 529, 572, 622, 695, 740, 788, 882, 914, 1001, 1047]: place(sfx, whoosh(0.42), F(f) - 0.18, 0.5)
# studio
place(sfx, snap(), 0, 0.45); place(sfx, ting(), 0, 0.35); place(sfx, flutter(1.6, 18), 0.02, 0.8); place(sfx, cheer(1.3), 0.05, 0.25)
for f in range(56, 130, 10): place(sfx, scribble(0.3), F(f), 0.32)
for i in range(5): place(sfx, scribble(0.22), F(138 + i * 8), 0.45); place(sfx, dink(784 * 2 ** ([0, 2, 4, 7, 9][i] / 12), 0.4), F(144.5 + i * 8), 0.34)
for f in (181, 188, 195): place(sfx, squeak(0.12, 700, 900), F(f), 0.12)
place(sfx, ting(), F(199), 0.3)
# plaza, bank
place(sfx, flutter(0.35), F(219), 0.5); place(sfx, bell(0.35), F(234), 0.45); place(sfx, dink(1568, 0.4), F(235), 0.3)
for f in range(250, 311, 12): place(sfx, flutter(0.38, 30), F(f), 0.42)
for i in range(28): place(sfx, tick(i), F(311 + i), 0.13)
for f in (320, 329): place(sfx, pop(), F(f), 0.55); place(sfx, slide(0.2, 700, 400), F(f), 0.15)
steps(341, 384, 6, 0.26); place(sfx, wobble(1.3, 600, 800), F(343), 0.08)
# gallery
for i in range(15): place(sfx, pop(), F(412 + i * 1.7), 0.3); place(sfx, dink(659 * 2 ** ([0, 4, 7, 12, 16][i % 5] / 12), 0.35), F(412 + i * 1.7), 0.12)
place(sfx, slide(0.3, 600, 300), F(462), 0.22)
for i in range(14): place(sfx, dink(420 + (i * 97) % 260, 0.12), F(479 + i * 2.4), 0.24); place(sfx, splash(0.12), F(479 + i * 2.4), 0.12)
place(sfx, slide(0.35, 330, 240), F(506), 0.25)
# copy room
for f in range(531, 570, 9): place(sfx, thunk(150, 0.1), F(f), 0.3)
place(sfx, squeak(0.2, 420, 520), F(548), 0.1); place(sfx, motor(1.5, 70, 95), F(574), 0.28)
for i in range(4): place(sfx, pop(), F(591 + i * 5), 0.65); place(sfx, dink(523 * 2 ** ([0, 4, 7, 12][i] / 12), 0.35), F(592 + i * 5), 0.25)
place(sfx, creak(0.3, 150), F(622), 0.35); place(sfx, flutter(0.4), F(629), 0.5); place(sfx, thunk(80, 0.4), F(655), 1.0)
place(sfx, motor(1.75, 110, 150), F(660), 0.34); place(sfx, wobble(1.6, 700, 1100), F(661), 0.09); place(sfx, dink(1200, 0.2), F(678), 0.45)
place(sfx, buzzer(0.25), F(696), 0.6); place(sfx, creak(0.6, 90), F(698), 0.6); place(sfx, motor(0.7, 150, 35), F(696), 0.6); place(sfx, thunk(60, 0.5), F(716), 1.3); place(sfx, snap(), F(716), 0.35); place(sfx, alarm(0.75), F(718), 0.4)
place(sfx, scrape(0.55), F(742), 0.55); place(sfx, sting(), F(757), 0.42); place(sfx, whoosh(0.5), F(774), 1.0)
# printers around the world
for i in range(34): place(sfx, pop(), F(max(789, 784 + round(i * 1.9))), 0.34); place(sfx, dink(440 * 2 ** ([0, 3, 5, 7, 10, 12][i % 6] / 12), 0.18), F(max(789, 784 + round(i * 1.9))), 0.08)
place(sfx, motor(2.8, 85, 100), F(790), 0.12)
# photo app, chip
place(sfx, dink(1500, 0.08), F(891), 0.4); place(sfx, buzzer(0.4), F(896), 0.75); place(sfx, thunk(90, 0.3), F(896), 0.8)
place(sfx, motor(0.35, 60, 90), F(914), 0.3); place(sfx, slide(1.1, 500, 1100), F(922), 0.12)
for i in range(5): place(sfx, dink(784 * 2 ** ([0, 2, 4, 7, 9][i] / 12), 0.4), F(931 + i * 5), 0.36)
place(sfx, thunk(70, 0.45), F(963), 1.1); place(sfx, alarm(1.1), F(965), 0.36)
# rings, factory, end
for i in range(5): place(sfx, dink(784 * 2 ** ([0, 2, 4, 7, 9][i] / 12), 0.6), F(1005 + i * 3), 0.3)
place(sfx, ting(), F(1022), 0.4); place(sfx, motor(2.0, 75), F(1047), 0.2)
for f in range(1049, 1106, 10): place(sfx, thunk(110, 0.2), F(f), 0.55); place(sfx, flutter(0.2, 26), F(f + 4), 0.25)
place(sfx, laugh(0.6, 230), F(1050), 0.25); place(sfx, slide(0.4, 700, 300), F(1066), 0.2)
place(sfx, whoosh(0.35), F(1104), 1.1); place(sfx, thunk(52, 0.6), F(1112), 1.7); place(sfx, snap(), F(1112), 0.6); place(sfx, motor(0.4, 75, 25), F(1112), 0.4)
place(sfx, pop(), F(1119), 0.6); place(sfx, ting(), F(1127), 0.5); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.8), DUR - 0.82, 0.3)

voice = load_voice()
k = int(0.05 * SR); ve = np.convolve(np.abs(voice), np.ones(k) / k, "same"); act = np.clip(ve / (ve.max() * 0.25), 0, 1)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x[act > 0.5] ** 2)) + 1e-9)
music *= 1 - 0.45 * act; sfx *= 1 - 0.3 * act
vr = rms(voice); music *= 10 ** ((vr - 19 - rms(music)) / 20); sfx *= 10 ** ((vr - 16 - rms(sfx)) / 20)
lim = 0.35 * np.abs(voice).max(); sfx = lim * np.tanh(sfx / lim)       # only effects are limited, never the voice
bed = music + sfx; fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed; g = 0.84 / np.abs(mix).max(); mix = mix * g          # one constant gain for everything
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("gain", round(float(g), 3), "voice", round(vr, 1), "music", round(rms(music), 1), "sfx", round(rms(sfx), 1), "voice residual ok", np.abs(mix / g - bed - voice).max() < 1e-4)
