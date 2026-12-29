"""Synthesized music bed + SFX for the chips short, mixed under the untouched voice-over."""
import numpy as np, subprocess, sys, wave

VOICE, OUT = sys.argv[1], sys.argv[2]  # python3 audio.py voice.wav mix_raw.wav

SR = 48000
DUR = 1155 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VOICE, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 122
PROG = [(43, [62, 67, 71]), (48, [64, 67, 72]), (40, [59, 64, 67]), (50, [62, 66, 69])]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; root, ch = PROG[(b // 4) % 4]
    if 544 <= fr < 574: continue                      # record-scratch stop on "Lekin"
    dark = 401 <= fr < 544 or 690 <= fr < 817 or 953 <= fr < 1096; tr = -3 if dark else 0; k = 0.55 if dark else 1
    if dark: ch = [ch[0], ch[0] + 3, ch[0] + 7]
    place(music, pluck(midi(root + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * k)
    for q, m in ((0.25, 0), (0.5, 1), (0.75, 2)): place(music, pluck(midi(ch[(b + m) % 3] + 12 + tr), 0.14, 0.6), t + q * beat, 0.10)
def hiss(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 3500) * np.minimum(1, t / 0.03) * np.exp(-t * 5) * 0.7).astype(np.float32)
def crackle(d=0.3, m=14):
    s = np.zeros(int((d + 0.15) * SR), np.float32)
    for _ in range(m): i = int(rng.uniform(0, d) * SR); c = crunch() * rng.uniform(0.4, 1); s[i:i + len(c)] += c[: len(s) - i]
    return s
def scratch():
    n = int(0.38 * SR); t = np.arange(n) / SR; f = 500 + 1500 * np.abs(np.sin(2 * np.pi * 4.2 * t)); return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + hp_fast(noise(0.38), 1500)[:n] * 0.5) * np.exp(-t * 4)).astype(np.float32)
def thunder(): return (rumble(1.4) * 1.6 + np.pad(snap(), (0, int(1.4 * SR) - len(snap()))) * 0.7).astype(np.float32)
CUTS = [44, 136, 194, 242, 279, 323, 368, 401, 481, 623, 682, 736, 782, 817, 901, 953, 1010, 1051, 1096]
for f in CUTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
# hook
place(sfx, creak(0.26, 220), 0, 0.6); place(sfx, slide(0.23, 300, 900), 0, 0.35); place(sfx, snap(), F(7), 1.3); place(sfx, thunk(60, 0.5), F(7), 1.3); place(sfx, crackle(1.0, 40), F(8), 0.6); place(sfx, laugh(0.9, 200), F(14), 0.35)
# half
place(sfx, creak(0.3, 160), F(58), 0.5); place(sfx, thunk(120, 0.25), F(69), 0.9); place(sfx, wobble(1.6, 220, 420), F(70), 0.16); place(sfx, lp_fast(noise(1.6), 2200) * np.sin(np.pi * np.linspace(0, 1, int(1.6 * SR))), F(70), 0.16); place(sfx, crackle(1.5, 36), F(70), 0.35); place(sfx, ting(), F(121), 0.35)
for i in range(4): a = 136 + i * 14.5; place(sfx, hiss(0.35), F(a + 1), 0.5); place(sfx, slide(0.2, 260, 620), F(a + 1), 0.22); place(sfx, thunk(160, 0.15), F(a + 9), 0.5)
# park, inside, sky
place(sfx, crackle(0.3, 14), F(196), 0.5); place(sfx, hiss(0.4), F(205), 0.45)
for i in range(3): place(sfx, dink(1500 - 200 * i, 0.25), F(219 + i * 6), 0.25)
place(sfx, slide(0.3, 380, 220), F(228), 0.3); place(sfx, crackle(0.5, 14), F(244), 0.35); place(sfx, slide(0.4, 330, 700), F(252), 0.25)
place(sfx, slide(1.2, 260, 900), F(281), 0.22)
for i in range(13): place(sfx, dink(1800 + 260 * (i * 7 % 5), 0.25), F(281 + i * 3.1), 0.16)
# laugh, letters
for t, f0 in ((324, 300), (328, 380), (333, 240), (346, 340), (350, 270)): place(sfx, laugh(1.0, f0), F(t), 0.22)
for i in range(26): place(sfx, thunk(230 + (i * 37) % 120, 0.09), F(369 + i * 1.2), 0.32)
place(sfx, rumble(1.0), F(372), 0.35)
# puppets, lair
for i in range(12): place(sfx, pop() if i % 2 else dink(420, 0.15), F(404 + i * 6.2), 0.22)
place(sfx, creak(0.7, 110), F(410), 0.35); place(sfx, creak(0.7, 130), F(450), 0.35)
for f in (486, 505, 518, 533): place(sfx, thunder(), F(f), 0.45 if f != 505 else 0.6)
place(sfx, laugh(1.3, 150), F(503), 0.4); place(sfx, sting(), F(482), 0.3)
# lab
place(sfx, scratch(), F(541), 0.8); place(sfx, ting(), F(568), 0.25); place(sfx, bell(0.35), F(608), 0.4); place(sfx, thunk(70, 0.45), F(609), 1.2)
place(sfx, squeak(0.25, 700, 900), F(626), 0.12); place(sfx, hiss(1.2), F(630), 0.45); place(sfx, slide(1.1, 260, 760), F(632), 0.16)
for i in range(16): place(sfx, pop(), F(632 + i * 2.1), 0.28)
place(sfx, ting(), F(666), 0.55)
# oxygen, spoil, taste
place(sfx, sting(), F(691), 0.3); place(sfx, rumble(1.4), F(692), 0.35)
for i in range(7): place(sfx, slide(0.2, 320 - 20 * i, 170), F(693 + i * 3), 0.22)
for i in range(22): place(sfx, tick(i), F(737 + i * 2), 0.14)
place(sfx, slide(1.0, 620, 170), F(744), 0.24); place(sfx, squeak(0.8, 1500, 1650), F(762), 0.03)
place(sfx, crunch(), F(788), 0.6); place(sfx, crunch(), F(791), 0.5); place(sfx, slide(0.5, 420, 130), F(796), 0.35); place(sfx, wobble(0.6, 260, 200), F(799), 0.3)
# truck, airbag
engine = lambda d: (lp_fast((np.mod(np.arange(int(d * SR)) / SR * 62, 1) < 0.35).astype(np.float32) - 0.35, 320) * 0.5 * np.minimum(1, np.linspace(0, d, int(d * SR)) / 0.2) * np.minimum(1, np.linspace(d, 0, int(d * SR)) / 0.2)).astype(np.float32)
place(sfx, engine(2.75), F(818), 0.45); place(sfx, bell(0.01), F(818), 0)
for f in (834, 860, 884): place(sfx, squeak(0.18, 400, 650), F(f), 0.14); place(sfx, thunk(80, 0.3), F(f + 11), 0.9); place(sfx, slide(0.15, 500, 750), F(f + 13), 0.12)
place(sfx, engine(0.35), F(901), 0.4); place(sfx, squeak(0.25, 1300, 1000), F(904), 0.18); place(sfx, snap(), F(911), 0.9); place(sfx, thunk(65, 0.5), F(911), 1.2); place(sfx, hiss(0.4), F(912), 0.4); place(sfx, slide(0.3, 300, 640), F(922), 0.22); place(sfx, ting(), F(932), 0.35)
# no gap, bumps, crush
for i in range(3): place(sfx, hiss(0.6), F(971 + i * 6), 0.55); place(sfx, slide(0.4, 700, 200), F(971 + i * 6), 0.18)
place(sfx, engine(1.35), F(1010), 0.45)
for f in (1016, 1029, 1041): place(sfx, squeak(0.2, 350, 700), F(f), 0.15); place(sfx, thunk(62, 0.4), F(f + 10), 1.2)
for f in (1052, 1064, 1078): place(sfx, thunk(52, 0.5), F(f), 1.4); place(sfx, crackle(0.35, 26), F(f), 0.75)
# powder
place(sfx, crackle(0.25, 10), F(1097), 0.4); s0 = hp_fast(lp_fast(noise(0.95), 5000), 1500); place(sfx, s0 * np.sin(np.pi * np.linspace(0, 1, len(s0))), F(1106), 0.22); place(sfx, hiss(0.5), F(1130), 0.35); place(sfx, thunk(90, 0.4), F(1131), 0.9)
place(sfx, slide(0.4, 420, 200), F(1140), 0.25); place(sfx, brass([midi(43), midi(55), midi(59), midi(62)], 0.5), DUR - 0.5, 0.25)
voice = load_voice() * 0.86  # one constant gain, no compression or limiting on the voice
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.6 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = (music * duck * 1.15 + np.tanh(sfx * 0.55) * (0.2 + 0.7 * duck)) * 0.55
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
# only the bed steps back where the sum would clip
room = np.clip((0.87 - np.abs(voice)) / np.maximum(np.abs(bed), 1e-6), 0, 1); m = int(0.004 * SR)
pad_ = np.pad(room, m, constant_values=1); roll = np.lib.stride_tricks.sliding_window_view(pad_, 2 * m + 1).min(1)
roll = np.minimum(roll, np.convolve(np.pad(roll, m, mode="edge"), np.ones(2 * m + 1) / (2 * m + 1), "valid"))
mix = voice + bed * roll
print("peak", np.abs(mix).max(), "voice/bed dB", 20 * np.log10(np.sqrt((voice ** 2).mean()) / np.sqrt(((bed * roll) ** 2).mean())))
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
