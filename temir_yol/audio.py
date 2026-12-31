"""Synthesized music bed + SFX for the "Temir yo'l ostidagi toshlar" short, mixed under the voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1118 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../../work/full3.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def horn(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(sum(np.mod(f * t, 1) - 0.5 for f in (311, 370, 466)).astype(np.float32), 1500) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.25) * 0.5).astype(np.float32)
def passby(d=2.4, peak=0.55):  # train rushing past, with wheel clatter
    n = int(d * SR); t = np.arange(n) / SR; e = np.exp(-((t - d * peak) / (d * 0.22)) ** 2)
    s = lp_fast(noise(d), 700) * 1.6 + hp_fast(lp_fast(noise(d), 3500), 900) * 0.4
    return (s * e * (0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 9 * t)))).astype(np.float32)
def stones(d=1.6, rate=34):  # gravel pouring
    n = int(d * SR); s = np.zeros(n, np.float32)
    for _ in range(int(d * rate)):
        g = (hp_fast(noise(0.05), 700) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90) + dink(rng.uniform(500, 1500), 0.05) * 0.25) * rng.uniform(0.3, 1); i = int(rng.uniform(0, n)); m = min(n - i, len(g)); s[i:i + m] += g[:m]
    return s
def rainfx(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 7000), 1200) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.4) * 0.5).astype(np.float32)
def trumpet(d=0.7):  # elephant
    n = int(d * SR); t = np.arange(n) / SR; f = 420 + 300 * np.sin(np.pi * t / d) + 35 * np.sin(2 * np.pi * 24 * t)
    return (lp_fast((np.mod(np.cumsum(f) / SR, 1) - 0.5).astype(np.float32), 3000) * np.sin(np.pi * t / d) ** 0.6 * 0.6).astype(np.float32)
def sizzle(d): return (hp_fast(noise(d), 4500) * np.sin(np.pi * np.arange(int(d * SR)) / SR / d) * 0.3).astype(np.float32)

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 540 <= fr < 590: continue  # breath before "lekin aynan osha qirrali toshlar"
    dream = 334 <= fr < 445; tense = 619 <= fr < 655 or 681 <= fr < 729 or 1007 <= fr < 1088; tr = 12 if dream else -3 if tense else 0
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.4 if dream else 1))
    for k in (0.25, 0.5, 0.75): place(music, drum("snare")[:1600], t + k * beat, 0.05)  # train-like chug
    for k in (0.34, 0.67): place(music, pluck(midi(prog[1][(b + int(k * 3)) % 3] + 12 + tr), 0.16, 0.6), t + k * beat, 0.12)
SHOTS = [32, 81, 107, 158, 223, 259, 283, 334, 397, 445, 526, 552, 619, 681, 729, 775, 827, 872, 918, 956, 1007, 1059, 1088]
for f in SHOTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.5)
place(sfx, horn(0.8), 0, 0.5); place(sfx, passby(1.5, 0.75), 0, 0.8)
place(sfx, passby(1.9, 0.45), F(32), 0.8)
for i in range(9): place(sfx, dink(1500 + 130 * (i * 5 % 7), 0.25), F(36 + i * 4.5), 0.2)
place(sfx, creak(0.7, 90), F(82), 0.35); place(sfx, ting(), F(92), 0.35)
place(sfx, slide(0.5, 500, 1100), F(110), 0.18); place(sfx, snap(), F(144), 0.6); place(sfx, slide(0.3, 210, 130), F(146), 0.7)
place(sfx, creak(0.6, 70), F(158), 0.3); place(sfx, stones(2.1, 40), F(162), 0.8); place(sfx, rumble(1.8), F(166), 0.5)
place(sfx, slide(0.4, 1100, 300), F(224), 0.25); place(sfx, thunk(60, 0.5), F(236), 1.4); place(sfx, crash(0.6), F(236), 0.35)
place(sfx, slide(0.35, 330, 720), F(262), 0.28); place(sfx, pop(), F(286), 0.4); place(sfx, slide(0.4, 700, 280), F(311), 0.25)
for i in range(6): place(sfx, dink(1047 * 2 ** ([0, 4, 7, 12, 16, 19][i] / 12), 0.4), F(336 + i * 2.5), 0.2)
for f in (352, 363, 374, 385): place(sfx, squeak(0.14, 900, 1500), F(f), 0.12)
place(sfx, rumble(0.7), F(398), 0.3); place(sfx, thunk(160, 0.35), F(419), 1.2); place(sfx, bell(0.5), F(419), 0.35); place(sfx, wobble(0.5, 300, 240), F(420), 0.25)
place(sfx, horn(0.5), F(458), 0.22); place(sfx, passby(2.6, 0.6), F(450), 0.9); place(sfx, stones(1.2, 45), F(490), 0.9)
for f in (497, 505, 513): place(sfx, thunk(220, 0.12), F(f), 0.7)
place(sfx, laugh(0.9, 260), F(526), 0.45); place(sfx, laugh(0.8, 340), F(529), 0.35)
place(sfx, ting(), F(588), 0.5); place(sfx, whoosh(0.5), F(576), 0.4)
place(sfx, passby(1.9, 0.6), F(620), 0.5); place(sfx, creak(0.8, 110), F(630), 0.55); place(sfx, scrape(0.6), F(634), 0.25); place(sfx, thunk(70, 0.5), F(655), 1.3); place(sfx, cheer(0.8), F(657), 0.3); place(sfx, ting(), F(658), 0.3)
for i in range(12): place(sfx, pop(), F(704 + i * 1.7), 0.5)
place(sfx, crash(0.7), F(709), 0.5); place(sfx, slide(0.45, 900, 250), F(706), 0.3)
place(sfx, ting(), F(740), 0.35); place(sfx, ting(), F(762), 0.3)
for i in range(16): place(sfx, thunk(150 + (i * 37) % 120, 0.14), F(776 + i * 1.9), 0.55)
place(sfx, stones(1.0, 30), F(775), 0.4); place(sfx, thunk(80, 0.4), F(809), 1.3); place(sfx, snap(), F(810), 0.5); place(sfx, dink(1900, 0.4), F(811), 0.3)
place(sfx, rumble(1.6), F(827), 0.7); place(sfx, trumpet(0.8), F(836), 0.22)
for f in range(828, 916, 7): place(sfx, thunk(95, 0.16), F(f), 0.5); place(sfx, thunk(110, 0.12), F(f + 2), 0.4)
for i, f in enumerate((880, 890, 900)): place(sfx, wobble(0.35, 260 - 50 * i, 90), F(f), 0.4 - 0.1 * i)
place(sfx, rainfx(3.1), F(917), 0.5); place(sfx, crash(0.9), F(919), 0.25)
for i in range(18): place(sfx, dink(700 + 90 * (i * 7 % 9), 0.09), F(958 + i * 2.6), 0.22)
place(sfx, water(1.5), F(962), 0.35)
place(sfx, sizzle(1.7), F(1009), 0.6); place(sfx, slide(1.0, 260, 620), F(1022), 0.14)
place(sfx, creak(0.7, 170), F(1059), 0.6); place(sfx, wobble(0.6, 180, 420), F(1062), 0.35)
place(sfx, stones(0.6, 60), F(1086), 0.8); place(sfx, thunk(70, 0.45), F(1092), 1.2); place(sfx, horn(0.5), F(1100), 0.3); place(sfx, passby(1.2, 0.85), F(1086), 0.4); place(sfx, brass([midi(45), midi(57), midi(60), midi(64)], 0.7), DUR - 0.75, 0.3)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
# effects are ducked under speech too; the voice itself stays untouched (no saturation, no dynamic processing)
sfx = np.tanh(sfx * 0.8) / 0.8
mix = voice + music * duck * 0.72 + sfx * (0.35 + 0.65 * (duck - 0.45) / 0.55) * 0.3
mix = mix / np.abs(mix).max() * 0.98
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../../work/mix3_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
