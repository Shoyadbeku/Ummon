"""Synthesized music bed + SFX for "Shina tukchalari". The voice is only scaled by one constant: no compression, EQ or cuts.
usage: python3 audio.py voice.wav mix.wav"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1174 / 30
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
def heart():
    return np.concatenate([thunk(52, 0.22), np.zeros(int(0.06 * SR), np.float32), thunk(46, 0.3) * 0.7])
def fire(d):
    n = int(d * SR); s = lp_fast(noise(d), 500) * 0.8; c = np.zeros(n, np.float32)
    for k in range(int(d * 26)):
        i = int(rng.uniform(0, d - 0.03) * SR); g = noise(0.012) * np.exp(-np.arange(int(0.012 * SR)) / 120); c[i:i + len(g)] += g * rng.uniform(0.3, 1)
    t = np.arange(n) / SR; return ((s + hp_fast(c, 1200)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def jetpass(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR; return ((lp_fast(noise(d), 900) + 0.12 * np.sin(2 * np.pi * np.cumsum(700 - 260 * t / d) / SR)) * np.sin(np.pi * t / d) ** 1.5).astype(np.float32)
def chime():  # cabin "bing-bong"
    return np.concatenate([dink(880, 0.32), dink(660, 0.7)])
def clank():
    n = int(0.6 * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((523, 14), (1310, 11), (2170, 13), (3390, 18))) * 0.3 + np.pad(thunk(95, 0.3), (0, n - int(0.3 * SR)))).astype(np.float32)
def sizzle(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 4500) * np.exp(-t * 6) * 0.5).astype(np.float32)
def engine(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; ph = np.cumsum(f0 + (f1 - f0) * (t / d)) / SR
    return (lp_fast((np.mod(ph, 1) * 2 - 1 + 0.5 * np.sign(np.sin(np.pi * ph))).astype(np.float32), 900) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.12) * 0.5).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 118
PROG = [(43, [55, 59, 62]), (40, [55, 59, 64]), (36, [55, 60, 64]), (38, [54, 57, 62])]
S = lambda sig, f, g: place(sfx, sig, F(f), g)
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 574 <= fr < 624 or 905 <= fr < 938: continue                      # "yo'q!" and the blow-out: music drops out
    sneaky = 710 <= fr < 850; root, ch = PROG[(b // 4) % 4]; tr = -3 if sneaky else 0
    place(music, pluck(midi(root + tr + (0, 7, 12, 7)[b % 4]), 0.4, 0.45), t, 0.36)
    if not sneaky: place(music, drum("kick" if b % 2 == 0 else "snare"), t, 0.4 if b % 2 == 0 else 0.17)
    for k, st in ((0.5, 0), (0.75, 1)) if not sneaky else ((0.5, 2),): place(music, pluck(midi(ch[(b + st) % 3] + 12 + tr), 0.18, 0.55), t + k * beat, 0.13)
    if sneaky and b % 2: place(music, tick(b), t, 0.10)
pad(F(574), F(626), [midi(35), midi(42), midi(47)], 0.18, 500)
pad(F(712), F(850), [midi(36), midi(43), midi(44)], 0.14, 500)
CUTS = [45, 97, 152, 215, 259, 311, 332, 391, 425, 482, 549, 575, 625, 671, 712, 762, 850, 897, 940, 1004, 1052, 1102, 1135]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.4)
S(rumble(0.9), 0, 0.8); S(slide(0.45, 260, 820), 2, 0.3); S(cheer(0.8), 6, 0.2); steps(14, 42, 5, 0.2)          # hook
S(scrape(0.4), 52, 0.15); S(ting(), 66, 0.35); S(rumble(1.2), 98, 0.4)
for i, f in enumerate(range(156, 206, 6)): S(pop(), f, 0.55); S(dink(560 + 45 * i, 0.2), f, 0.12)               # hairs popping out
S(clank(), 222, 0.5); S(ting(), 238, 0.35); S(bell(0.4), 260, 0.22); steps(262, 300, 6, 0.2); S(clank(), 318, 0.3); S(ting(), 320, 0.3)
S(creak(0.9, 150), 343, 0.35); S(slide(0.9, 260, 620), 343, 0.12); S(snap(), 374, 0.7)                          # stretching a hair
S(laugh(1.0, 270), 391, 0.3); S(laugh(0.9, 200), 396, 0.24)
S(engine(1.6, 70, 45), 425, 0.3); steps(446, 476, 5, 0.2)
for a_, b_ in ((484, 497), (499, 510), (512, 519), (521, 530), (532, 540)): S(creak((b_ - a_) / 30, 190), a_, 0.3); S(pop(), b_ + 1, 0.95); S(dink(900, 0.18), b_ + 1, 0.2)
S(ting(), 552, 0.5); S(squeak(0.3, 600, 900), 558, 0.25)
S(sting(), 576, 0.42); S(thunk(60, 0.5), 576, 0.8)
S(slide(0.4, 900, 240), 630, 0.2); S(clank(), 642, 0.8); S(thunk(58, 0.6), 642, 1.3); S(squeak(0.3, 300, 520), 647, 0.2)
S(ting(), 676, 0.35); S(wobble(0.9, 420, 760), 680, 0.12)
S(creak(0.4, 120), 713, 0.35); S(clank(), 726, 0.8); S(thunk(70, 0.4), 726, 1.0); S(sizzle(1.0), 728, 0.6); S(fire(1.2), 728, 0.5)
S(wobble(1.6, 240, 420), 764, 0.14)
for f in (770, 788, 800, 815, 829): S(pop(), f, 0.4)
S(thunk(60, 0.5), 780, 0.9); S(creak(0.5, 110), 781, 0.3)
S(engine(2.05, 85, 190), 850, 0.5); S(squeak(0.5, 420, 760), 884, 0.16)
S(slide(0.45, 400, 1300), 898, 0.25)
S(snap(), 912, 1.2); S(thunk(48, 0.8), 912, 1.5); S(crash(0.9), 913, 0.45); S(slide(0.8, 900, 200), 917, 0.2)
S(ting(), 942, 0.4)
for i, f in enumerate((950, 960, 970, 980, 990)): S(pop(), f, 0.55); S(dink(620 + 70 * i, 0.25), f, 0.16)
for f in range(1006, 1048, 8): S(whoosh(0.25), f, 0.5); S(squeak(0.16, 700, 1150), f, 0.12)                    # air escaping
S(wobble(1.0, 160, 260), 1053, 0.22); S(sizzle(0.6), 1084, 0.45); S(slide(0.5, 300, 700), 1084, 0.2)
for i, f in enumerate((1087, 1091, 1095, 1099)): S(pop(), f, 0.6); S(dink(523 * 2 ** (i * 2 / 12), 0.25), f, 0.18)
S(creak(0.4, 130), 1103, 0.35); S(pop(), 1117, 1.0); S(thunk(75, 0.4), 1117, 0.9); S(cheer(1.2), 1136, 0.28); S(ting(), 1138, 0.4)
S(rumble(0.5), 1160, 0.5); place(sfx, brass([midi(43), midi(55), midi(59), midi(62)], 0.6), DUR - 0.65, 0.25)
voice = load_voice(); ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = (music * duck * 0.55 + np.tanh(sfx * 0.55) * (0.45 + 0.55 * duck) * 0.42) * 0.72
fade = int(0.08 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed; g = 0.86 / np.abs(mix).max(); mix *= g   # one constant gain for everything
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print("gain", round(20 * np.log10(g), 2), "dB; voice over bed", round(db(voice) - db(bed), 1), "dB")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat(pcm, 2).tobytes())  # stereo: a mono file would lose 3 dB in yakunla.sh
np.save(sys.argv[2] + ".bed.npy", bed * g)
