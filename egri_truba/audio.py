"""Synthesized music bed + SFX for "Egri truba". The voice is only scaled by one constant: no compression, EQ or cuts.
usage: python3 audio.py voice.wav mix.wav"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1202 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 118
S = lambda sig, f, g: place(sfx, sig, F(f), g)
PROG = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    if 306 <= fr < 331 or 757 <= fr < 857: continue
    sneaky = 598 <= fr < 757; root, ch = PROG[(b // 4) % 4]; tr = -3 if sneaky else 0
    place(music, pluck(midi(root + tr + (0, 7, 12, 7)[b % 4]), 0.4, 0.45), t, 0.36)
    if not sneaky: place(music, drum("kick" if b % 2 == 0 else "snare"), t, 0.4 if b % 2 == 0 else 0.17)
    for k, st in ((0.5, 0), (0.75, 1)) if not sneaky else ((0.5, 2),): place(music, pluck(midi(ch[(b + st) % 3] + 12 + tr), 0.18, 0.55), t + k * beat, 0.13)
    if fr >= 1056: place(music, pluck(midi(ch[b % 3] + 24), 0.3, 0.35), t, 0.10)
    if sneaky and b % 2: place(music, tick(b), t, 0.10)
pad(F(306), F(332), [midi(45), midi(52), midi(56)], 0.20, 600)
pad(F(757), F(858), [midi(33), midi(40), midi(41)], 0.20, 500)
for f in (764, 784, 804, 820, 834, 846): place(music, heart(), F(f), 0.34)
CUTS = [52, 106, 141, 193, 226, 259, 306, 331, 391, 415, 494, 542, 598, 669, 734, 775, 857, 900, 983, 1056, 1119, 1166]
for f in CUTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.42)
# hook: steam and rubber ducks burst out
S(pop(), 0, 0.9); S(splash(0.8), 0, 0.55); S(squeak(0.25, 700, 1200), 4, 0.35); S(squeak(0.22, 850, 1350), 14, 0.25); S(sizzle(0.8), 6, 0.3); S(scrape(0.4), 30, 0.12)
for f in (61, 66, 71, 76, 81): S(dink(1500 + 60 * (f % 3), 0.18), f, 0.14)
# straight rod ripped off and thrown past the camera
S(creak(0.25, 190), 106, 0.4); S(clank(), 111, 0.8); S(thunk(80, 0.35), 111, 0.9); S(whoosh(0.3), 117, 0.5); S(slide(0.35, 420, 900), 128, 0.22); S(whoosh(0.55), 129, 0.9); S(clank(), 150, 0.22)
# bending
for k, f in enumerate((152, 160, 168)): S(creak(0.32, 120 + 25 * k), f, 0.42)
S(slide(0.8, 260, 620), 155, 0.14); S(thunk(75, 0.4), 181, 1.0); S(ting(), 182, 0.6)
S(slide(0.6, 1000, 380), 198, 0.2); S(clank(), 218, 0.9); S(thunk(70, 0.4), 218, 1.0); S(scrape(0.25), 220, 0.12)
S(pop(), 226, 0.8); S(ting(), 229, 0.35)
S(laugh(1.4, 250), 260, 0.32); S(laugh(1.2, 340), 266, 0.22); S(laugh(1.3, 200), 288, 0.3); S(laugh(0.8, 320), 302, 0.18)
S(slide(0.35, 600, 220), 311, 0.22); S(clank(), 320, 0.7); S(clank(), 325, 0.3)
S(slide(0.35, 1300, 700), 364, 0.14); S(ting(), 374, 0.8); S(dink(1800, 0.3), 380, 0.3)
S(slide(0.25, 900, 300), 391, 0.18); S(thunk(48, 0.7), 398, 1.4); S(clank(), 398, 1.0); S(rumble(0.9), 398, 0.4)
S(pop(), 444, 0.8)
for k, f in enumerate((454, 466, 478)): S(thunk(90 - 8 * k, 0.35), f, 0.9); S(creak(0.25, 130 + 20 * k), f, 0.35)
S(squeak(0.4, 420, 760), 480, 0.25)
for k, f in enumerate(range(499, 518, 4)): S(dink(1500 + 130 * (k % 3), 0.25), f, 0.28)
S(whoosh(0.3), 511, 0.6); S(crash(0.9), 518, 0.8); S(thunk(60, 0.5), 518, 1.1)
for k in range(9): S(dink(1300 + 90 * ((k * 5) % 7), 0.22), 521 + 2.2 * k, 0.2)
# shower: soft bed of water, clearly under the voice
S(squeak(0.3, 520, 760), 557, 0.25); S(squeak(0.3, 600, 880), 568, 0.25)
w = water((1056 - 580) / 30); n = len(w); w *= np.minimum(1, np.arange(n) / SR / 0.15) * np.minimum(1, (n - np.arange(n)) / SR / 0.4); S(w, 580, 0.38); S(splash(0.5), 580, 0.4)
for f in (606, 628, 648): S(whoosh(0.8), f, 0.4); S(slide(0.7, 300, 560), f, 0.10)
for f in (671, 692, 712): S(jetpass(1.0), f, 0.45)
S(creak(0.4, 110), 736, 0.25); S(whoosh(0.5), 745, 0.7); S(thunk(120, 0.25), 760, 0.6)
S(whoosh(0.7), 784, 0.5); S(splash(0.35), 811, 0.9); S(thunk(130, 0.2), 811, 1.0); S(squeak(0.4, 900, 520), 827, 0.28); S(squeak(0.3, 700, 480), 842, 0.2)
# curved rod slams in
S(whoosh(0.35), 858, 0.8); S(clank(), 866, 1.0); S(thunk(62, 0.5), 866, 1.3); S(scrape(0.3), 868, 0.14); S(ting(), 874, 0.5)
S(slide(0.4, 380, 900), 935, 0.25); S(pop(), 940, 0.8); S(ting(), 948, 0.4)
S(cheer(1.2), 985, 0.22)
for f in (992, 1006, 1019, 1031, 1044): S(pop(), f, 0.35)
S(squeak(0.22, 800, 1200), 1039, 0.2)
S(jetpass(2.0), 1056, 0.5); S(brass([midi(60), midi(64), midi(67)], 0.5), 1056, 0.18)
for i, f in enumerate(range(1126, 1148, 3)): S(pop(), f, 0.7); S(dink(523 * 2 ** ((0, 2, 4, 5, 7, 9, 11, 12)[i] / 12), 0.3), f, 0.22)
S(scrape(0.3), 1168, 0.16); S(cheer(1.1), 1169, 0.28); S(ting(), 1178, 0.4); S(brass([midi(48), midi(60), midi(64), midi(67)], 0.7), DUR * 30 - 22, 0.3)
voice = load_voice(); ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.55 + np.tanh(sfx * 0.55) * (0.45 + 0.55 * duck) * 0.42
kr = np.ones(int(0.08 * SR)) / int(0.08 * SR); vr = np.sqrt(np.convolve(voice ** 2, kr, "same")); br = np.sqrt(np.convolve(bed ** 2, kr, "same")) + 1e-6
hold = np.where(vr > vr.max() * 0.12, np.minimum(1, 0.45 * vr / br), 1); bed = bed * np.convolve(hold, kr, "same")  # the bed always stays about 7 dB under spoken words
fade = int(0.08 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed; g = 0.86 / np.abs(mix).max(); mix *= g   # one constant gain for everything
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print("gain", round(20 * np.log10(g), 2), "dB; voice over bed", round(db(voice) - db(bed), 1), "dB")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
np.save(sys.argv[2] + ".bed.npy", bed * g)
