"""Synthesized music bed + SFX for "Elektromobil ovozi". usage: python3 audio.py ovoz.wav mix_raw.wav."""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1167 / 30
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
def hum(d, f0=180, f1=420):  # spaceship-like EV sound
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(2 * np.pi * t / d)); ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) + 0.6 * np.sin(1.5 * ph + 2 * np.sin(2 * np.pi * 5 * t)) + 0.4 * np.sin(2.01 * ph)) * np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.2) * 0.3).astype(np.float32)
def engine(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 55 + 45 * np.abs(np.sin(2 * np.pi * 1.4 * t)); s = np.mod(np.cumsum(f) / SR, 1) * 2 - 1
    return (lp_fast(s.astype(np.float32), 900) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.15) * 0.5).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 51 <= fr < 115 or 379 <= fr < 441:  # silence jokes: soft lullaby only
        place(music, pluck(midi([76, 79, 84, 79][b % 4]), 0.9, 0.25), t, 0.16); continue
    if 640 <= fr < 691 or 835 <= fr < 886:  # danger: heartbeat + low drone
        place(music, drum("kick"), t, 0.5); place(music, pluck(midi(38 + (b % 2)), 0.6, 0.5), t, 0.4); continue
    prog = [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])][(b // 4) % 4]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, 0.4 if b % 2 == 0 else 0.17)
    for k in (0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12), 0.16, 0.6), t + k * beat, 0.12)
for f in [51, 115, 149, 204, 237, 309, 379, 441, 492, 524, 557, 640, 691, 732, 775, 835, 872, 946, 1001, 1039, 1075, 1121]: place(sfx, whoosh(0.45), F(f) - 0.18, 0.45)
place(sfx, brass([midi(41), midi(53), midi(57)], 0.7), 0, 0.9)
for f in (0, 13, 26, 39): place(sfx, thunk(60, 0.4), F(f), 1.3); place(sfx, wobble(0.35, 260, 140), F(f), 0.35)
for f in (56, 84): place(sfx, snore(0.9), F(f), 0.22)
place(sfx, squeak(0.3, 500, 900), F(126), 0.25); place(sfx, thunk(140, 0.25), F(137), 0.6)
place(sfx, creak(0.7, 120), F(151), 0.3); place(sfx, thunk(70, 0.45), F(178), 1.4); place(sfx, dink(1300), F(179), 0.25); place(sfx, wobble(0.6, 220, 160), F(184), 0.35)
for f in (214, 217): place(sfx, pop(), F(f), 0.5)
place(sfx, thunk(90, 0.3), F(206), 0.6)
steps(252, 268, 4, 0.22); place(sfx, slide(0.45, 300, 850), F(282), 0.35)
for i in range(4): place(sfx, dink(784 * 2 ** (i * 4 / 12), 0.4), F(311 + i * 8), 0.2)
place(sfx, ting(), F(343), 0.5); place(sfx, cheer(1.3), F(343), 0.45); place(sfx, brass([midi(60), midi(64), midi(67)], 0.7), F(343), 0.4)
place(sfx, snore(0.9), F(388), 0.2); place(sfx, snore(0.9), F(420), 0.2)
place(sfx, engine(1.6), F(442), 0.75)
place(sfx, creak(0.55, 90), F(494), 0.35); place(sfx, thunk(110, 0.3), F(510), 0.9); place(sfx, slide(0.4, 900, 300), F(511), 0.2)
place(sfx, laugh(1.0, 300), F(525), 0.4); place(sfx, laugh(0.9, 210), F(529), 0.35)
for i in range(12): place(sfx, pop(), F(567 + i * 5.2), 0.55); place(sfx, dink(523 * 2 ** (i / 12), 0.25), F(567 + i * 5.2), 0.12)
place(sfx, sting(), F(642), 0.5); place(sfx, thunk(70, 0.4), F(661), 1.1); place(sfx, rumble(1.5), F(645), 0.5)
for f in (706, 721): place(sfx, squeak(0.16, 500, 1000), F(f), 0.15)
steps(694, 731, 6, 0.2)
for f in (736, 746, 757, 768, 780, 791, 802, 814, 825): place(sfx, tick(1), F(f), 0.35)
place(sfx, slide(1.6, 90, 170), F(838), 0.25)
place(sfx, squeak(0.35, 1500, 900), F(873), 0.4); place(sfx, crash(1.1), F(885), 1.0); place(sfx, splash(1.6), F(887), 0.4)
for f in (891, 906, 914, 922, 930): place(sfx, crash(0.5), F(f), 0.75); place(sfx, thunk(80, 0.3), F(f), 0.9)
for f in (957, 970, 983): place(sfx, thunk(130, 0.35), F(f), 1.5); place(sfx, snap(), F(f), 0.45)
for i in range(6): place(sfx, thunk(150, 0.2), F(1006 + i * 5), 0.7); place(sfx, dink(660 * 2 ** (i * 2 / 12), 0.25), F(1006 + i * 5), 0.2)
place(sfx, hum(1.2, 120, 180), F(1040), 0.4)
for f in (1044, 1056, 1068): place(sfx, squeak(0.15, 300, 420), F(f), 0.12)
place(sfx, hum(1.6, 200, 620), F(1075), 1.0); place(sfx, hum(1.45, 240, 480), F(1122), 0.7); place(sfx, pop(), F(1138), 0.5); place(sfx, ting(), F(1148), 0.35); place(sfx, brass([midi(45), midi(57), midi(61), midi(64)], 0.6), DUR - 0.62, 0.35)
voice = load_voice()  # the narration is never processed, only the bed is ducked under it
ve = np.abs(voice); k = int(0.05 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); lvl = np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
vr = np.sqrt(np.mean(voice[np.abs(voice) > 0.02] ** 2)) / 0.17; bed = np.tanh((music * (1 - 0.55 * lvl) * 1.05 + sfx * (1 - 0.35 * lvl) * 0.5) * vr * 0.95) * 0.42
# hard rule: while the narrator speaks the bed stays at least ~9 dB below the local speech level
hop = 480; rms = lambda x: np.sqrt(np.array([np.mean(x[i:i + 2 * hop] ** 2) for i in range(0, N, hop)]) + 1e-10)
rv, rb = rms(voice), rms(bed); near = np.array([np.median(rv[max(0, i - 15):i + 16]) for i in range(len(rv))]); g = np.where(near > 0.02, np.minimum(1, 0.30 * near / rb), 1)
g = np.array([g[max(0, i - 3):i + 4].min() for i in range(len(g))]); bed = bed * np.interp(np.arange(N), np.arange(len(g)) * hop, np.convolve(np.pad(g, 2, "edge"), np.ones(5) / 5, "valid"))
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade); mix = voice + bed
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); print("voice", round(r(voice), 1), "dB  bed", round(r(bed), 1), "dB  peak", round(float(np.abs(mix).max()), 2))
mix *= 10 ** (-1.5 / 20) / np.abs(mix).max()
pcm = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat(pcm, 2).tobytes())
print("ok", len(pcm) / SR)
