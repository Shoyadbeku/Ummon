"""Synthesized music bed + SFX for "Tennis koptogi". usage: python3 audio.py voice.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 43.05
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
def hit(p=1.0):  # racket "tok"
    n = int(0.16 * SR); t = np.arange(n) / SR; return ((np.sin(2*np.pi*620*p*t) * 0.7 + np.sin(2*np.pi*1240*p*t) * 0.25) * np.exp(-t*38) + lp_fast(noise(0.16), 2600) * np.exp(-t*70) * 0.6).astype(np.float32)
def bounce(p=1.0):
    n = int(0.2 * SR); t = np.arange(n) / SR; f = 210*p*(1 + 0.8*np.exp(-t*50)); return (np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*24)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 122
PROG = [(48, [64, 67, 72]), (43, [62, 67, 71]), (45, [60, 64, 69]), (41, [60, 65, 69])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; root, ch = PROG[(b // 4) % 4]
    if 335 <= fr < 457: continue                      # sacred ball: choir pad only
    sneaky = 681 <= fr < 915; tr = -3 if sneaky else 0
    place(music, pluck(midi(root + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.45 if sneaky else 1))
    for k in (0.5, 0.75) if b % 2 else (0.5,): place(music, pluck(midi(ch[(b + int(k * 4)) % 3] + 12 + tr), 0.18, 0.6), t + k * beat, 0.13)
    if fr >= 1092: place(music, pluck(midi(ch[b % 3] + 24), 0.22, 0.5), t, 0.08)
pad(F(335), F(396), [midi(m) for m in (60, 64, 67, 72)], 0.10); pad(F(394), F(458), [midi(m) for m in (57, 60, 65, 72)], 0.10)
SHOTS = [41, 98, 176, 212, 254, 335, 403, 457, 503, 572, 604, 681, 731, 796, 842, 915, 1003, 1092, 1189]
for f in SHOTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
place(sfx, splash(1.2), 0, 0.9); place(sfx, laugh(0.9, 190), F(3), 0.35); place(sfx, water(1.3), F(4), 0.5)
for k in range(6): place(sfx, hit(1 + 0.06 * (k % 2)), F(41 + 9.5 * k), 0.75)
for f in (60, 79): place(sfx, pop(), F(f), 0.7)
place(sfx, rumble(2.4), F(98), 0.35); place(sfx, water(2.4), F(99), 0.35)
for k in range(11): place(sfx, bounce(1.2 + 0.05 * k), F(101 + k * 7), 0.25)
place(sfx, ting(), F(148), 0.3)
place(sfx, thunk(70, 0.5), F(197), 1.4); place(sfx, crash(0.5), F(198), 0.3)
place(sfx, slide(0.4, 300, 760), F(213), 0.3); place(sfx, thunk(120, 0.2), F(232), 0.6); place(sfx, thunk(120, 0.2), F(242), 0.6)
steps(256, 284, 4, 0.35); place(sfx, whoosh(0.4), F(300), 0.5); place(sfx, hit(0.85), F(314), 1.4); place(sfx, slide(0.5, 700, 1500), F(315), 0.15)
place(sfx, ting(), F(337), 0.4); place(sfx, ting(), F(405), 0.35)
place(sfx, slide(0.28, 1100, 420), F(458), 0.25)
for i, f in enumerate((466, 477, 488, 496)): place(sfx, bounce(1.1 + i * 0.1), F(f), 0.9 / (1 + i * 0.6))
for k in range(8): place(sfx, bounce(1.6), F(503 + k * 9.8), 0.45); place(sfx, squeak(0.1, 1500, 2100), F(505 + k * 9.8), 0.05)
place(sfx, bell(0.35), F(507), 0.2); place(sfx, squeak(0.25, 600, 900), F(540), 0.25)
place(sfx, laugh(1.05, 250), F(573), 0.45); place(sfx, laugh(1.0, 180), F(575), 0.4)
place(sfx, hp_fast(noise(1.2), 2500) * 0.12, F(606), 0.35)
place(sfx, snap(), F(642), 0.4); place(sfx, slide(0.5, 400, 1800), F(643), 0.3); place(sfx, ting(), F(652), 0.45); place(sfx, cheer(0.8), F(648), 0.25)
place(sfx, slide(0.7, 620, 240), F(699), 0.3)
place(sfx, hit(), F(733), 0.7); place(sfx, bounce(), F(748), 0.6); place(sfx, wobble(0.7, 420, 300), F(757), 0.22)
place(sfx, hit(), F(797), 0.7); place(sfx, hit(1.1), F(819), 0.7); place(sfx, cheer(1.3), F(798), 0.15)
place(sfx, squeak(0.3, 420, 640), F(858), 0.25); place(sfx, slide(0.6, 500, 220), F(886), 0.3)
for i in range(6): place(sfx, whoosh(0.25), F(921 + i * 8), 0.45); place(sfx, dink(600 + 70 * i, 0.2), F(926 + i * 8), 0.14)
place(sfx, ting(), F(977), 0.5); place(sfx, bounce(), F(983), 0.6)
for i, f in enumerate(range(1003, 1030, 4)): place(sfx, tick(i), F(f), 0.35)
for i, f in enumerate((1015, 1021, 1027, 1034)): place(sfx, dink(520 * 2 ** (i / 6), 0.3), F(f), 0.25)
place(sfx, sting()[:int(0.5 * SR)] * np.linspace(1, 0, int(0.5 * SR)), F(1046), 0.2); place(sfx, ting(), F(1047), 0.7); place(sfx, cheer(1.3), F(1048), 0.45)
for i in range(34): place(sfx, pop(), F(1097 + i * 2.5), 0.28); place(sfx, dink(440 * 2 ** ((i % 12) * 2 / 12), 0.18), F(1097 + i * 2.5), 0.05)
place(sfx, cheer(1.8), F(1130), 0.3)
for f in (1200, 1212, 1223): place(sfx, bounce(), F(f), 0.7)
place(sfx, slide(0.4, 350, 1300), F(1223), 0.25); place(sfx, thunk(80, 0.4), F(1236), 1.1); place(sfx, cheer(1.8), F(1236), 0.55); place(sfx, brass([midi(60), midi(64), midi(67), midi(72)], 1.1), F(1237), 0.4)
place(sfx, hit(0.8), F(1277), 1.0); place(sfx, whoosh(0.5), F(1277), 0.9)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
sd = 1 - 0.35 * (1 - duck) / 0.55
mix = voice + music * duck * 0.62 + sfx * sd * 0.34   # bed stays ~10 dB under the voice; the voice itself is untouched
mix = mix * min(1, 0.97 / np.abs(mix).max())
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
